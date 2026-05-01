import os

import psycopg2
from psycopg2.extras import RealDictCursor


def get_db_config():
    # Defaults aligned with your bookstore-db README (PGHOST=/tmp, PGPORT=8888, DB_NAME=$USER)
    return {
        "dbname": os.getenv("DB_NAME", os.getenv("USER", "postgres")),
        "user": os.getenv("DB_USER", os.getenv("USER", "postgres")),
        "password": os.getenv("DB_PASSWORD", ""),
        "host": os.getenv("DB_HOST", os.getenv("PGHOST", "/tmp")),
        "port": int(os.getenv("DB_PORT", os.getenv("PGPORT", "8888"))),
    }


def get_conn():
    cfg = get_db_config()
    return psycopg2.connect(**cfg, cursor_factory=RealDictCursor)


def fetch_all(sql, params=None):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchall()


def fetch_one(sql, params=None):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            return cur.fetchone()


def execute(sql, params=None, *, returning=False):
    with get_conn() as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            row = cur.fetchone() if returning else None
        conn.commit()
        return row
