import os
from functools import lru_cache

from database import PostgresDatabase
from server import ROOT, ReviewApp


@lru_cache(maxsize=1)
def review_app(database_url):
    return ReviewApp(PostgresDatabase(database_url), ROOT / 'subjects', hosted=True)


def app(environ, start_response):
    database_url = os.environ.get('DATABASE_URL')
    if not database_url:
        body = '{"error":"Chưa cấu hình DATABASE_URL trên Vercel."}'.encode('utf-8')
        start_response('503 Service Unavailable', [
            ('Content-Type', 'application/json; charset=utf-8'),
            ('Cache-Control', 'no-store'),
        ])
        return [body]
    return review_app(database_url)(environ, start_response)
