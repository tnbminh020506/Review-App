import argparse
import hashlib
import json
import logging
import os
import re
import secrets
import time
import unicodedata
from http import HTTPStatus
from http.cookies import CookieError, SimpleCookie
from pathlib import Path
from socketserver import ThreadingMixIn
from urllib.parse import parse_qs
from wsgiref.simple_server import WSGIRequestHandler, WSGIServer

from catalog import QUIZ_SIZE, RECENT_QUIZ_LIMIT, load_subjects
from database import SQLiteDatabase


ROOT = Path(__file__).resolve().parent
SESSION_SECONDS = 7 * 24 * 3600
STATIC = {
    '/': ('index.html', 'text/html'),
    '/style.css': ('style.css', 'text/css'),
    '/app.js': ('app.js', 'text/javascript'),
}


class ApiError(Exception):
    def __init__(self, status, message):
        self.status = status
        self.message = message


def token_hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


class ReviewApp:
    def __init__(self, database, subject_dir, hosted=False):
        self.database = database
        self.subjects = load_subjects(subject_dir)
        self.hosted = hosted
        self.public_origin = os.environ.get('REVIEW_PUBLIC_ORIGIN', '').rstrip('/')
        if self.public_origin and not re.fullmatch(r'https://[A-Za-z0-9.:-]+', self.public_origin):
            raise ValueError('REVIEW_PUBLIC_ORIGIN phải là địa chỉ HTTPS của ứng dụng.')

    @property
    def secure(self):
        return self.hosted or bool(self.public_origin)

    def __call__(self, environ, start_response):
        status, headers, body = ReviewRequest(self, environ).dispatch()
        start_response(f'{status} {HTTPStatus(status).phrase}', headers)
        return [body]

    def login(self, body):
        username = body.get('username')
        if not isinstance(username, str):
            raise ApiError(400, 'Nhập username để tiếp tục.')
        username = unicodedata.normalize('NFC', username.strip())
        if not 2 <= len(username) <= 40 or not username.isprintable():
            raise ApiError(400, 'Username cần từ 2 đến 40 ký tự hiển thị.')
        username_key = unicodedata.normalize('NFC', username.casefold())
        now = int(time.time())
        token = secrets.token_urlsafe(32)
        with self.database.connect(write=True) as db:
            db.execute(
                '''INSERT INTO users (username, username_key) VALUES (?, ?)
                   ON CONFLICT(username_key) DO NOTHING''', (username, username_key),
            )
            user = db.execute(
                'SELECT id, username FROM users WHERE username_key = ?', (username_key,),
            ).fetchone()
            db.execute('DELETE FROM sessions WHERE expires_at <= ?', (now,))
            db.execute('INSERT INTO sessions VALUES (?, ?, ?)',
                       (token_hash(token), user['id'], now + SESSION_SECONDS))
        return {'username': user['username']}, token


def summarize(row):
    return {
        'id': row['id'],
        'subjectId': row['subject_id'],
        'chapterId': row['chapter_id'],
        'mode': row['mode'],
        'updatedAt': row['updated_at'],
        'submittedAt': row['submitted_at'],
        'total': row['total'],
        'answered': row['answered'],
        'score': row['score'],
        'gradable': row['gradable'],
        'answerLabel': row['answer_label'],
        'answerVersion': row['answer_version'],
        'revision': row['revision'],
    }


def attempt_detail(row, subject=None):
    questions = json.loads(row['question_snapshot'])
    if row['submitted_at'] is not None:
        for item in questions:
            question = item['question']
            if 'referenceMedia' in item:
                question['referenceMedia'] = item['referenceMedia']
            if 'gradingNote' in item:
                question['gradingNote'] = item['gradingNote']
            explanation = item.get('explanation')
            if not explanation and subject and question['id'] in subject.explanations:
                current = subject.questions[question['id']]
                same_question = all(question.get(field) == current.get(field) for field in
                                    ('prompt', 'options', 'type', 'media', 'tables', 'referenceMedia'))
                same_answer = set(item['correct'] or []) == set(subject.answers.get(question['id'], []))
                if same_question and same_answer:
                    explanation = subject.explanations[question['id']]
            if explanation:
                question['explanation'] = explanation
    elif subject:
        for item in questions:
            question = item['question']
            if question['id'] in subject.explanations:
                question.pop('gradingNote', None)
    response = {**summarize(row), 'questions': [item['question'] for item in questions],
                'answers': json.loads(row['answers'])}
    if row['submitted_at'] is not None:
        response['correctAnswers'] = {
            item['question']['id']: item['correct'] for item in questions if item['correct'] is not None
        }
        if subject and row['chapter_id']:
            notes = [
                {'id': q['id'], 'text': subject.explanations[q['id']]['text']}
                for q in subject.questions.values()
                if q['chapterId'] == row['chapter_id'] and not q.get('isComplete', True)
                and q['id'] in subject.explanations
            ]
            if notes:
                response['incompleteSourceNotes'] = notes
    return response


def validate_answers(body, snapshot):
    answers = body.get('answers')
    if not isinstance(answers, dict):
        raise ApiError(400, 'Danh sách lựa chọn không hợp lệ.')
    questions = {item['question']['id']: item['question'] for item in snapshot}
    for question_id, chosen in answers.items():
        q = questions.get(question_id)
        if (not q or not isinstance(chosen, list) or any(not isinstance(o, str) for o in chosen)
                or len(set(chosen)) != len(chosen) or set(chosen) - {o['id'] for o in q['options']}
                or (q['type'] != 'multiple_choice' and len(chosen) > 1)):
            raise ApiError(400, 'Có lựa chọn không thuộc bài làm.')
    return {qid: selected for qid, selected in answers.items() if selected}


class ReviewRequest:
    def __init__(self, app, environ):
        self.app = app
        self.environ = environ

    def dispatch(self):
        try:
            method = self.environ['REQUEST_METHOD']
            path = self.environ['PATH_INFO']
            if method not in ('GET', 'POST'):
                raise ApiError(405, 'Phương thức yêu cầu không được hỗ trợ.')
            if method == 'GET' and path in STATIC:
                name, content_type = STATIC[path]
                return self.respond(200, (ROOT / 'static' / name).read_bytes(), content_type)
            media = re.fullmatch(r'/api/subjects/([A-Za-z0-9_-]{1,40})/media/([0-9a-f]{64}\.webp)', path)
            if method == 'GET' and media:
                if not self.user():
                    raise ApiError(401, 'Đăng nhập để tiếp tục.')
                directory = self.subject(media[1]).directory / 'media'
                image = (directory / media[2]).resolve()
                if image.parent != directory.resolve() or not image.is_file():
                    raise ApiError(404, 'Không tìm thấy hình.')
                return self.respond(200, image.read_bytes(), 'image/webp')
            if not path.startswith('/api/'):
                raise ApiError(404, 'Không tìm thấy trang.')
            body = self.read_body() if method == 'POST' else {}
            query = parse_qs(self.environ.get('QUERY_STRING', ''))
            response, cookie = self.route(method, path, query, body)
            return self.respond_json(200, response, cookie)
        except ApiError as error:
            return self.respond_json(error.status, {'error': error.message})
        except Exception:
            logging.exception('Request failed')
            return self.respond_json(500, {'error': 'Máy chủ gặp lỗi. Hãy thử lại.'})

    def read_body(self):
        host = self.environ.get('HTTP_HOST', '')
        scheme = 'https' if self.app.hosted else 'http'
        expected = self.app.public_origin or f'{scheme}://{host}'
        origin = self.environ.get('HTTP_ORIGIN')
        if origin and origin != expected:
            raise ApiError(403, 'Nguồn yêu cầu không hợp lệ.')
        if not self.app.secure and not re.fullmatch(r'(localhost|127\.0\.0\.1)(:\d+)?', host):
            raise ApiError(403, 'Máy chủ chạy cục bộ chỉ nhận yêu cầu từ localhost.')
        content_type = self.environ.get('CONTENT_TYPE', '').partition(';')[0].strip().lower()
        if content_type != 'application/json':
            raise ApiError(415, 'Yêu cầu cần dùng JSON.')
        length = self.environ.get('CONTENT_LENGTH', '')
        if len(length) > 6 or not length.isdecimal() or int(length) > 128_000:
            raise ApiError(400, 'Dữ liệu yêu cầu quá lớn hoặc không hợp lệ.')
        try:
            body = json.loads(self.environ['wsgi.input'].read(int(length)))
        except (ValueError, UnicodeError) as error:
            raise ApiError(400, 'JSON không hợp lệ.') from error
        if not isinstance(body, dict):
            raise ApiError(400, 'JSON cần là một đối tượng.')
        return body

    def respond_json(self, status, payload, cookie=None):
        return self.respond(status, json.dumps(payload, ensure_ascii=False).encode('utf-8'),
                            'application/json', cookie)

    def respond(self, status, data, content_type, cookie=None):
        if content_type.startswith('text/') or content_type == 'application/json':
            content_type += '; charset=utf-8'
        headers = [
            ('Content-Type', content_type),
            ('Content-Length', str(len(data))),
            ('Cache-Control', 'no-store'),
            ('X-Content-Type-Options', 'nosniff'),
            ('Referrer-Policy', 'no-referrer'),
            ('Content-Security-Policy', "default-src 'self'; frame-ancestors 'none'; base-uri 'none'"),
        ]
        if cookie is not None:
            headers.append(('Set-Cookie', cookie))
        return status, headers, data

    def session_token(self):
        try:
            cookie = SimpleCookie(self.environ.get('HTTP_COOKIE', ''))
        except CookieError:
            return None
        return cookie['review_session'].value if 'review_session' in cookie else None

    def session_cookie(self, token='', age=0):
        secure = '; Secure' if self.app.secure else ''
        return f'review_session={token}; Path=/; Max-Age={age}; HttpOnly; SameSite=Strict{secure}'

    def user(self):
        token = self.session_token()
        if token:
            with self.app.database.connect() as db:
                return db.execute(
                    '''SELECT users.id, users.username FROM users
                       JOIN sessions ON sessions.user_id = users.id
                       WHERE sessions.token_hash = ? AND expires_at > ?''',
                    (token_hash(token), int(time.time())),
                ).fetchone()
        return None

    def subject(self, subject_id):
        subject = self.app.subjects.get(subject_id) if isinstance(subject_id, str) else None
        if subject is None:
            raise ApiError(404, 'Không tìm thấy môn học.')
        return subject

    def route(self, method, path, query, body):
        if method == 'POST' and path == '/api/auth/login':
            user, token = self.app.login(body)
            return {'user': user}, self.session_cookie(token, SESSION_SECONDS)
        user = self.user()
        if method == 'GET' and path == '/api/session':
            public_user = {'username': user['username']} if user else None
            return {'user': public_user}, None
        if not user:
            raise ApiError(401, 'Đăng nhập để tiếp tục.')
        if method == 'POST' and path == '/api/auth/logout':
            with self.app.database.connect(write=True) as db:
                db.execute('DELETE FROM sessions WHERE token_hash = ?', (token_hash(self.session_token()),))
            return {}, self.session_cookie()
        if method == 'GET' and path == '/api/catalog':
            return {'subjects': [s.overview() for s in self.app.subjects.values()]}, None
        if method == 'GET' and path in ('/api/essays', '/api/attempts'):
            subject = self.subject(query.get('subject', [None])[0])
            if path == '/api/essays':
                return {
                    'questions': subject.essays,
                    'supportingMaterial': subject.supporting_material,
                }, None
            with self.app.database.connect() as db:
                attempts = db.execute(
                    f'''SELECT id, subject_id, chapter_id, mode, updated_at, submitted_at,
                              total, answered, score, gradable, answer_label, answer_version, revision
                       FROM attempts WHERE user_id = ? AND subject_id = ?
                       ORDER BY updated_at DESC, {self.app.database.attempt_order} DESC''', (user['id'], subject.id),
                )
                return {'attempts': [summarize(row) for row in attempts]}, None
        if method == 'POST' and path == '/api/attempts':
            return self.create_attempt(user['id'], body), None
        match = re.fullmatch(r'/api/attempts/([0-9a-f]{32})(?:/(draft|submit))?', path)
        if match and ((method == 'GET' and not match[2]) or (method == 'POST' and match[2])):
            return self.access_attempt(user['id'], match[1], match[2], body), None
        raise ApiError(404, 'Không tìm thấy chức năng.')

    def create_attempt(self, user_id, body):
        subject = self.subject(body.get('subjectId'))
        chapter_id, mode = body.get('chapterId'), body.get('mode')
        if mode == 'random':
            chapter_id = None
            if len(subject.quiz_groups) < QUIZ_SIZE:
                raise ApiError(409, 'Môn này chưa có đủ 20 câu khác nhau có đáp án.')
        elif mode == 'chapter':
            if not isinstance(chapter_id, str) or chapter_id not in subject.chapter_ids:
                raise ApiError(400, 'Chọn một chương của môn học.')
        else:
            raise ApiError(400, 'Chọn chế độ luyện tập.')

        now = int(time.time())
        with self.app.database.connect(write=True) as db:
            recent = []
            if mode == 'random' and subject.curated:
                # Serialize random attempts so each tab sees the attempts already created.
                db.execute('SELECT id FROM users WHERE id = ?' + self.app.database.lock_attempt,
                           (user_id,)).fetchone()
                attempts = db.execute(
                    f'''SELECT question_snapshot FROM attempts
                       WHERE user_id = ? AND subject_id = ? AND mode = 'random'
                       ORDER BY created_at DESC, {self.app.database.attempt_order} DESC LIMIT ?''',
                    (user_id, subject.id, RECENT_QUIZ_LIMIT),
                )
                recent = [{item['question']['id'] for item in json.loads(attempt['question_snapshot'])}
                          for attempt in attempts]
            items = [subject.snapshot(q) for q in subject.select(mode, chapter_id, recent)]
            if not items:
                raise ApiError(409, 'Chương này chưa có câu hỏi trắc nghiệm.')
            row = db.execute(
                '''INSERT INTO attempts (id, user_id, subject_id, chapter_id, mode, created_at,
                          updated_at, total, gradable, answer_label, answer_version, question_snapshot)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) RETURNING *''',
                (secrets.token_hex(16), user_id, subject.id, chapter_id, mode, now, now, len(items),
                 sum(item['correct'] is not None for item in items), subject.answer_label,
                 subject.answer_version, json.dumps(items, ensure_ascii=False)),
            ).fetchone()
        return attempt_detail(row)

    def access_attempt(self, user_id, attempt_id, action, body):
        lock = self.app.database.lock_attempt if action else ''
        with self.app.database.connect(write=bool(action)) as db:
            row = db.execute('SELECT * FROM attempts WHERE id = ? AND user_id = ?' + lock,
                             (attempt_id, user_id)).fetchone()
            if not row:
                raise ApiError(404, 'Không tìm thấy bài làm.')
            subject = self.app.subjects.get(row['subject_id'])
            if not action:
                return attempt_detail(row, subject)
            if row['submitted_at'] is not None:
                if action == 'submit':
                    return attempt_detail(row, subject)
                raise ApiError(409, 'Bài này đã được nộp.')
            if body.get('revision') != row['revision']:
                raise ApiError(409, 'Bài làm đã thay đổi. Hãy mở lại bài trong mục Bài đã làm.')
            snapshot = json.loads(row['question_snapshot'])
            answers = validate_answers(body, snapshot)
            now = int(time.time())
            submitted = now if action == 'submit' else None
            score = None
            if submitted and row['gradable']:
                score = sum(
                    set(answers.get(item['question']['id'], [])) == set(item['correct'])
                    for item in snapshot if item['correct'] is not None
                )
            row = db.execute(
                '''UPDATE attempts SET answers = ?, answered = ?, updated_at = ?,
                          submitted_at = ?, score = ?, revision = revision + 1
                   WHERE id = ? RETURNING *''',
                (json.dumps(answers), len(answers), now, submitted, score, attempt_id),
            ).fetchone()
        return attempt_detail(row, subject) if submitted else summarize(row)


class ReviewServer(ThreadingMixIn, WSGIServer):
    daemon_threads = True

    def __init__(self, host, port, database, subject_dir):
        app = ReviewApp(SQLiteDatabase(database), subject_dir)
        super().__init__((host, port), WSGIRequestHandler)
        self.set_app(app)


def main():
    parser = argparse.ArgumentParser(description='Ứng dụng ôn tập HUST')
    parser.add_argument('--port', type=int, default=8765)
    parser.add_argument('--database', type=Path, default=ROOT / 'data' / 'review.sqlite3')
    args = parser.parse_args()
    with ReviewServer('127.0.0.1', args.port, args.database, ROOT / 'subjects') as server:
        print(f'Ôn tập HUST: http://127.0.0.1:{server.server_port}/', flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == '__main__':
    main()
