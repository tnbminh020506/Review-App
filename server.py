import argparse
import hashlib
import json
import logging
import os
import re
import secrets
import sqlite3
import time
import unicodedata
from contextlib import contextmanager
from http.cookies import CookieError, SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from catalog import QUIZ_SIZE, load_subjects


ROOT = Path(__file__).resolve().parent
SESSION_SECONDS = 7 * 24 * 3600
STATIC = {
    '/': ('index.html', 'text/html'),
    '/style.css': ('style.css', 'text/css'),
    '/app.js': ('app.js', 'text/javascript'),
}
USERS_SCHEMA = '''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY, username TEXT NOT NULL, username_key TEXT UNIQUE
);
'''
SCHEMA = f'''
PRAGMA journal_mode = WAL;
{USERS_SCHEMA}
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    expires_at INTEGER NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    id TEXT PRIMARY KEY, user_id INTEGER NOT NULL REFERENCES users(id),
    subject_id TEXT NOT NULL, chapter_id TEXT, mode TEXT NOT NULL,
    created_at INTEGER NOT NULL, updated_at INTEGER NOT NULL, submitted_at INTEGER,
    total INTEGER NOT NULL, answered INTEGER NOT NULL DEFAULT 0,
    score INTEGER, gradable INTEGER NOT NULL, answer_label TEXT, answer_version TEXT,
    revision INTEGER NOT NULL DEFAULT 0,
    question_snapshot TEXT NOT NULL, answers TEXT NOT NULL DEFAULT '{{}}'
);
CREATE INDEX IF NOT EXISTS attempt_history ON attempts(user_id, subject_id, updated_at);
'''


class ApiError(Exception):
    def __init__(self, status, message):
        self.status = status
        self.message = message


def token_hash(value):
    return hashlib.sha256(value.encode()).hexdigest()


class ReviewServer(ThreadingHTTPServer):
    def __init__(self, host, port, database, subject_dir):
        self.database = database
        self.subjects = load_subjects(subject_dir)
        self.public_origin = os.environ.get('REVIEW_PUBLIC_ORIGIN', '').rstrip('/')
        if self.public_origin and not re.fullmatch(r'https://[A-Za-z0-9.:-]+', self.public_origin):
            raise ValueError('REVIEW_PUBLIC_ORIGIN phải là địa chỉ HTTPS của ứng dụng.')
        self.database.parent.mkdir(parents=True, exist_ok=True)
        with self.db() as db:
            # Keep the original IDs and foreign-key targets when upgrading an email-based database.
            db.execute('PRAGMA foreign_keys = OFF')
            db.execute('PRAGMA legacy_alter_table = ON')
            db.execute('BEGIN IMMEDIATE')
            columns = {column['name'] for column in db.execute('PRAGMA table_info(users)')}
            if 'email' in columns:
                db.execute('ALTER TABLE users RENAME TO legacy_users')
                db.execute(USERS_SCHEMA)
                # Old display names cannot grant access to accounts previously verified by email.
                db.execute('INSERT INTO users (id, username) SELECT id, username FROM legacy_users')
            db.commit()
            db.executescript(SCHEMA)
        super().__init__((host, port), RequestHandler)

    @contextmanager
    def db(self, write=False):
        connection = sqlite3.connect(self.database)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute('PRAGMA foreign_keys = ON')
            if write:
                connection.execute('BEGIN IMMEDIATE')
            with connection:
                yield connection
        finally:
            connection.close()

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
        with self.db(write=True) as db:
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


def attempt_detail(row):
    questions = json.loads(row['question_snapshot'])
    if row['submitted_at'] is not None:
        for item in questions:
            if 'referenceMedia' in item:
                item['question']['referenceMedia'] = item['referenceMedia']
    response = {**summarize(row), 'questions': [item['question'] for item in questions],
                'answers': json.loads(row['answers'])}
    if row['submitted_at'] is not None:
        response['correctAnswers'] = {
            item['question']['id']: item['correct'] for item in questions if item['correct'] is not None
        }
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


class RequestHandler(BaseHTTPRequestHandler):
    server_version = 'ReviewApp'
    sys_version = ''

    def do_GET(self):
        self.dispatch('GET')

    def do_POST(self):
        self.dispatch('POST')

    def dispatch(self, method):
        try:
            parsed = urlsplit(self.path)
            if method == 'GET' and parsed.path in STATIC:
                name, content_type = STATIC[parsed.path]
                self.respond(200, (ROOT / 'static' / name).read_bytes(), content_type)
                return
            media = re.fullmatch(r'/api/subjects/([A-Za-z0-9_-]{1,40})/media/([0-9a-f]{64}\.webp)', parsed.path)
            if method == 'GET' and media:
                if not self.user():
                    raise ApiError(401, 'Đăng nhập để tiếp tục.')
                directory = self.subject(media[1]).directory / 'media'
                image = (directory / media[2]).resolve()
                if image.parent != directory.resolve() or not image.is_file():
                    raise ApiError(404, 'Không tìm thấy hình.')
                self.respond(200, image.read_bytes(), 'image/webp')
                return
            if not parsed.path.startswith('/api/'):
                raise ApiError(404, 'Không tìm thấy trang.')
            body = self.read_body() if method == 'POST' else {}
            response, cookie = self.route(method, parsed.path, parse_qs(parsed.query), body)
            self.respond_json(200, response, cookie)
        except ApiError as error:
            self.respond_json(error.status, {'error': error.message})
        except (BrokenPipeError, ConnectionResetError):
            pass
        except Exception:
            logging.exception('Request failed')
            self.respond_json(500, {'error': 'Máy chủ gặp lỗi. Hãy thử lại.'})

    def read_body(self):
        host = self.headers.get('Host', '')
        expected = self.server.public_origin or f'http://{host}'
        origin = self.headers.get('Origin')
        if origin and origin != expected:
            raise ApiError(403, 'Nguồn yêu cầu không hợp lệ.')
        if not self.server.public_origin and not re.fullmatch(r'(localhost|127\.0\.0\.1)(:\d+)?', host):
            raise ApiError(403, 'Máy chủ chạy cục bộ chỉ nhận yêu cầu từ localhost.')
        if self.headers.get_content_type() != 'application/json':
            raise ApiError(415, 'Yêu cầu cần dùng JSON.')
        length = self.headers.get('Content-Length', '')
        if not length.isdecimal() or int(length) > 128_000:
            raise ApiError(400, 'Dữ liệu yêu cầu quá lớn hoặc không hợp lệ.')
        try:
            body = json.loads(self.rfile.read(int(length)))
        except (ValueError, UnicodeError) as error:
            raise ApiError(400, 'JSON không hợp lệ.') from error
        if not isinstance(body, dict):
            raise ApiError(400, 'JSON cần là một đối tượng.')
        return body

    def respond_json(self, status, payload, cookie=None):
        self.respond(status, json.dumps(payload, ensure_ascii=False).encode('utf-8'),
                     'application/json', cookie)

    def respond(self, status, data, content_type, cookie=None):
        self.send_response(status)
        if content_type.startswith('text/') or content_type == 'application/json':
            content_type += '; charset=utf-8'
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy', "default-src 'self'; frame-ancestors 'none'; base-uri 'none'")
        if cookie is not None:
            self.send_header('Set-Cookie', cookie)
        self.end_headers()
        self.wfile.write(data)

    def session_token(self):
        try:
            cookie = SimpleCookie(self.headers.get('Cookie', ''))
        except CookieError:
            return None
        return cookie['review_session'].value if 'review_session' in cookie else None

    def session_cookie(self, token='', age=0):
        secure = '; Secure' if self.server.public_origin else ''
        return f'review_session={token}; Path=/; Max-Age={age}; HttpOnly; SameSite=Strict{secure}'

    def user(self):
        token = self.session_token()
        if token:
            with self.server.db() as db:
                return db.execute(
                    '''SELECT users.id, users.username FROM users
                       JOIN sessions ON sessions.user_id = users.id
                       WHERE sessions.token_hash = ? AND expires_at > ?''',
                    (token_hash(token), int(time.time())),
                ).fetchone()
        return None

    def subject(self, subject_id):
        subject = self.server.subjects.get(subject_id) if isinstance(subject_id, str) else None
        if subject is None:
            raise ApiError(404, 'Không tìm thấy môn học.')
        return subject

    def route(self, method, path, query, body):
        if method == 'POST' and path == '/api/auth/login':
            user, token = self.server.login(body)
            return {'user': user}, self.session_cookie(token, SESSION_SECONDS)
        user = self.user()
        if method == 'GET' and path == '/api/session':
            public_user = {'username': user['username']} if user else None
            return {'user': public_user}, None
        if not user:
            raise ApiError(401, 'Đăng nhập để tiếp tục.')
        if method == 'POST' and path == '/api/auth/logout':
            with self.server.db(write=True) as db:
                db.execute('DELETE FROM sessions WHERE token_hash = ?', (token_hash(self.session_token()),))
            return {}, self.session_cookie()
        if method == 'GET' and path == '/api/catalog':
            return {'subjects': [s.overview() for s in self.server.subjects.values()]}, None
        if method == 'GET' and path in ('/api/essays', '/api/attempts'):
            subject = self.subject(query.get('subject', [None])[0])
            if path == '/api/essays':
                return {
                    'questions': subject.essays,
                    'supportingMaterial': subject.supporting_material,
                }, None
            with self.server.db() as db:
                attempts = db.execute(
                    '''SELECT id, subject_id, chapter_id, mode, updated_at, submitted_at,
                              total, answered, score, gradable, answer_label, answer_version, revision
                       FROM attempts WHERE user_id = ? AND subject_id = ?
                       ORDER BY updated_at DESC, rowid DESC''', (user['id'], subject.id),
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

        items = [subject.snapshot(q) for q in subject.select(mode, chapter_id)]
        if not items:
            raise ApiError(409, 'Chương này chưa có câu hỏi trắc nghiệm.')
        now = int(time.time())
        with self.server.db(write=True) as db:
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
        with self.server.db(write=bool(action)) as db:
            row = db.execute('SELECT * FROM attempts WHERE id = ? AND user_id = ?',
                             (attempt_id, user_id)).fetchone()
            if not row:
                raise ApiError(404, 'Không tìm thấy bài làm.')
            if not action:
                return attempt_detail(row)
            if row['submitted_at'] is not None:
                if action == 'submit':
                    return attempt_detail(row)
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
        return attempt_detail(row) if submitted else summarize(row)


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
