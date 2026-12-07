import sqlite3
from contextlib import contextmanager


USERS_SCHEMA = '''
CREATE TABLE IF NOT EXISTS users (
    id {user_id}, username TEXT NOT NULL, username_key TEXT UNIQUE
);
'''
SCHEMA = '''
CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id),
    expires_at BIGINT NOT NULL
);
CREATE TABLE IF NOT EXISTS attempts (
    id TEXT PRIMARY KEY, user_id BIGINT NOT NULL REFERENCES users(id),
    subject_id TEXT NOT NULL, chapter_id TEXT, mode TEXT NOT NULL,
    created_at BIGINT NOT NULL, updated_at BIGINT NOT NULL, submitted_at BIGINT,
    total INTEGER NOT NULL, answered INTEGER NOT NULL DEFAULT 0,
    score INTEGER, gradable INTEGER NOT NULL, answer_label TEXT, answer_version TEXT,
    revision INTEGER NOT NULL DEFAULT 0,
    question_snapshot TEXT NOT NULL, answers TEXT NOT NULL DEFAULT '{{}}'{attempt_order_column}
);
CREATE INDEX IF NOT EXISTS attempt_history ON attempts(user_id, subject_id, updated_at);
'''


class SQLiteDatabase:
    attempt_order = 'rowid'
    lock_attempt = ''

    def __init__(self, path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        users = USERS_SCHEMA.format(user_id='INTEGER PRIMARY KEY')
        schema = SCHEMA.format(attempt_order_column='')
        with self.connect() as db:
            # Preserve user IDs and foreign-key targets when upgrading an email-based database.
            db.execute('PRAGMA foreign_keys = OFF')
            db.execute('PRAGMA legacy_alter_table = ON')
            db.execute('BEGIN IMMEDIATE')
            columns = {column['name'] for column in db.execute('PRAGMA table_info(users)')}
            if 'email' in columns:
                db.execute('ALTER TABLE users RENAME TO legacy_users')
                db.execute(users)
                db.execute('INSERT INTO users (id, username) SELECT id, username FROM legacy_users')
            db.commit()
            db.executescript('PRAGMA journal_mode = WAL;\n' + users + schema)

    @contextmanager
    def connect(self, write=False):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        try:
            connection.execute('PRAGMA foreign_keys = ON')
            if write:
                connection.execute('BEGIN IMMEDIATE')
            with connection:
                yield connection
        finally:
            connection.close()


class PostgresConnection:
    def __init__(self, connection):
        self.connection = connection

    def execute(self, sql, params=None):
        return self.connection.execute(sql.replace('?', '%s'), params)


class PostgresDatabase:
    attempt_order = 'creation_order'
    lock_attempt = ' FOR UPDATE'

    def __init__(self, url):
        self.url = url
        users = USERS_SCHEMA.format(user_id='BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY')
        schema = SCHEMA.format(attempt_order_column=',\n    creation_order BIGINT GENERATED ALWAYS AS IDENTITY')
        with self.connect() as db:
            # Multiple Vercel instances can initialize the database at the same time.
            db.execute('SELECT pg_advisory_xact_lock(3228012474956752657)')
            db.execute(users + schema)

    @contextmanager
    def connect(self, write=False):
        from psycopg import connect
        from psycopg.rows import dict_row

        with connect(self.url, row_factory=dict_row, connect_timeout=10, prepare_threshold=None) as connection:
            yield PostgresConnection(connection)
