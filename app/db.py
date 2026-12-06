"""MySQL helper. One connection per web request, closed automatically at the end."""
import pymysql
from flask import current_app, g


def get_db():
    if "db" not in g:
        cfg = current_app.config
        g.db = pymysql.connect(
            host=cfg["DB_HOST"],
            port=cfg["DB_PORT"],
            user=cfg["DB_USER"],
            password=cfg["DB_PASSWORD"],
            database=cfg["DB_NAME"],
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,  # rows come back as dicts
            connect_timeout=5,
            autocommit=False,
        )
    return g.db


def close_db(_error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def query_all(sql, params=None):
    """Run a SELECT and return a list of rows. Always pass values in params (%s), never with f-strings."""
    with get_db().cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchall()


def query_one(sql, params=None):
    with get_db().cursor() as cur:
        cur.execute(sql, params or ())
        return cur.fetchone()


def execute(sql, params=None):
    """Run INSERT/UPDATE/DELETE, commit, and return the new row id (for INSERT)."""
    conn = get_db()
    try:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            last_id = cur.lastrowid
        conn.commit()
        return last_id
    except Exception:
        conn.rollback()
        raise


def ping():
    """Used by /health: True if MySQL answers."""
    try:
        query_one("SELECT 1 AS ok")
        return True
    except Exception:
        return False


def init_app(app):
    app.teardown_appcontext(close_db)
