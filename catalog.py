import json
import re
from pathlib import Path
from random import SystemRandom


MULTIPLE_CHOICE_TYPES = {'single_choice', 'multiple_choice', 'true_false'}
DIFFICULTIES = {'easy', 'medium', 'hard'}
QUESTION_KINDS = {'theory', 'exercise'}
QUIZ_SIZE = 20
RECENT_QUIZ_LIMIT = 3
random = SystemRandom()


def read_json(path):
    with path.open(encoding='utf-8') as stream:
        return json.load(stream)


def fingerprint(question):
    def normalized(text):
        return ' '.join(text.casefold().split()).rstrip('.?')

    def pictures(item):
        return tuple(picture['src'] for picture in item.get('media', []))

    return (
        normalized(question['prompt']),
        tuple(sorted((normalized(option['text']), pictures(option)) for option in question['options'])),
        json.dumps(question.get('tables', []), sort_keys=True, ensure_ascii=False),
        pictures(question),
    )


class Subject:
    def __init__(self, manifest):
        config = read_json(manifest)
        self.id = config['id']
        self.title = config['title']
        self.directory = manifest.parent
        bank = read_json(manifest.parent / config['bank'])
        self.chapters = bank['chapters']
        self.chapter_ids = {chapter['id'] for chapter in self.chapters}
        if bank.get('subjectId') != self.id or len(self.chapter_ids) != len(self.chapters):
            raise ValueError(f'{manifest}: môn học hoặc mã chương không hợp lệ.')

        questions = [q for exam in bank.get('exams', []) for q in exam['questions']]
        questions.extend(bank.get('questions', []))
        self.questions = {q['id']: q for q in questions}
        if len(self.questions) != len(questions):
            raise ValueError(f'{manifest}: mã câu hỏi bị trùng.')
        for q in questions:
            if q['subjectId'] != self.id or q['chapterId'] not in self.chapter_ids:
                raise ValueError(f'{manifest}: môn hoặc chương không hợp lệ cho {q["id"]}.')
            if not q.get('isComplete', True):
                continue
            if 'questionKind' in q and (
                    q['questionKind'] not in QUESTION_KINDS or q.get('difficulty') not in DIFFICULTIES):
                raise ValueError(f'{manifest}: nhãn câu hỏi không hợp lệ cho {q["id"]}.')
            options = q['options']
            if (q['type'] not in MULTIPLE_CHOICE_TYPES or len(options) < 2
                    or len({o['id'] for o in options}) != len(options)):
                raise ValueError(f'{manifest}: cấu trúc trắc nghiệm không hợp lệ cho {q["id"]}.')

        key = read_json(manifest.parent / config['answers']) if config.get('answers') else {}
        self.answer_label = key.get('label')
        self.answer_version = key.get('version')
        self.answers = key.get('answers', {})
        self.excluded = key.get('excluded', {})
        if key and key['subjectId'] != self.id:
            raise ValueError(f'{manifest}: tệp đáp án thuộc môn khác.')
        for question_id, answer in self.answers.items():
            q = self.questions.get(question_id)
            if (not q or not q.get('isComplete', True) or not answer
                    or len(set(answer)) != len(answer)
                    or set(answer) - {o['id'] for o in q['options']}
                    or (q['type'] != 'multiple_choice' and len(answer) != 1)):
                raise ValueError(f'{manifest}: đáp án không hợp lệ cho {question_id}.')

        explanation_path = self.directory / 'explanations.json'
        self.explanations = read_json(explanation_path) if explanation_path.is_file() else {}
        if (not isinstance(self.explanations, dict)
                or self.explanations.keys() - self.questions.keys()
                or any(not isinstance(entry, dict) or not isinstance(entry.get('text'), str)
                       or not entry['text'].strip() for entry in self.explanations.values())):
            raise ValueError(f'{explanation_path}: mã câu hoặc nội dung giải thích không hợp lệ.')

        essays = read_json(manifest.parent / config['essays'])
        self.essays = essays['questions']
        self.supporting_material = essays.get('supportingMaterial', [])
        if essays.get('subjectId') != self.id or any(
            not q.get('id') or not q.get('prompt')
            or (q.get('chapterId') and q['chapterId'] not in self.chapter_ids)
            for q in self.essays
        ) or len({q['id'] for q in self.essays}) != len(self.essays):
            raise ValueError(f'{manifest}: tệp tự luận không hợp lệ.')

        self.complete = [q for q in questions if q.get('isComplete', True)]
        practice_ids = bank.get('practiceQuestionIds')
        self.curated = practice_ids is not None
        self.practice = self.complete
        if self.curated:
            if (not isinstance(practice_ids, list)
                    or any(not isinstance(qid, str) or qid not in self.answers for qid in practice_ids)
                    or len(set(practice_ids)) != len(practice_ids)):
                raise ValueError(f'{manifest}: danh sách câu luyện không hợp lệ.')
            self.practice = [self.questions[qid] for qid in practice_ids]
        self.quiz_groups = {}
        for q in self.practice:
            if q['id'] in self.answers:
                self.quiz_groups.setdefault(fingerprint(q), []).append(q)

    def overview(self):
        return {
            'id': self.id,
            'title': self.title,
            'questionCount': len(self.practice),
            'gradedCount': sum(q['id'] in self.answers for q in self.practice),
            'quizPoolCount': len(self.quiz_groups),
            'essayCount': len(self.essays),
            'answerLabel': self.answer_label,
            'chapters': [
                {
                    **chapter,
                    'questionCount': sum(q['chapterId'] == chapter['id'] for q in self.practice),
                }
                for chapter in self.chapters
            ],
        }

    def select(self, mode, chapter_id, recent=()):
        if mode == 'random':
            groups = list(self.quiz_groups.values())
            if recent:
                # Rank unseen groups first, then prefer the least recently used.
                last_seen = {}
                for age, ids in enumerate(reversed(recent), start=1):
                    last_seen.update(dict.fromkeys(ids, age))
                random.shuffle(groups)
                groups.sort(key=lambda group: max(last_seen.get(q['id'], 0) for q in group))
                groups = groups[:QUIZ_SIZE]
            else:
                groups = random.sample(groups, QUIZ_SIZE)
            questions = [random.choice(group) for group in groups]
            random.shuffle(questions)
            return questions
        return [q for q in self.practice if q['chapterId'] == chapter_id]

    def snapshot(self, question):
        question_id = question['id']
        public_fields = (
            'id', 'chapterId', 'prompt', 'type', 'options', 'tables', 'source', 'note', 'media',
            'difficulty', 'questionKind',
        )
        public = {field: question[field] for field in public_fields if field in question}
        public['gradable'] = question_id in self.answers
        snapshot = {'question': public, 'correct': self.answers.get(question_id)}
        if question_id in self.excluded:
            destination = snapshot if question_id in self.explanations else public
            destination['gradingNote'] = self.excluded[question_id]
        if question_id in self.explanations:
            snapshot['explanation'] = self.explanations[question_id]
        if 'referenceMedia' in question:
            hide_reference = public['gradable'] and not question.get('referenceDuringAttempt')
            destination = snapshot if hide_reference else public
            destination['referenceMedia'] = question['referenceMedia']
        return snapshot


def load_subjects(directory: Path):
    subjects = {}
    for manifest in sorted(directory.glob('*/subject.json')):
        subject = Subject(manifest)
        if not re.fullmatch(r'[A-Za-z0-9_-]{1,40}', subject.id) or subject.id in subjects:
            raise ValueError(f'{manifest}: mã môn trùng hoặc không hợp lệ.')
        subjects[subject.id] = subject
    if not subjects:
        raise ValueError('Cần ít nhất một môn học trong thư mục subjects.')
    return subjects
