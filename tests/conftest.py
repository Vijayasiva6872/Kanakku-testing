"""Shared test setup. Tests replace the database functions with fakes,
so they run in Jenkins without a real MySQL server."""
import pytest
from werkzeug.security import generate_password_hash

from app import create_app, db
from app.config import TestConfig

ADMIN = {"id": 1, "username": "admin", "password_hash": generate_password_hash("Secret123!")}


@pytest.fixture
def fake_db(monkeypatch):
    calls = {"execute": []}

    def query_one(sql, params=None):
        if "FROM admins" in sql:
            return ADMIN if params and params[0] == "admin" else None
        if "COUNT(*) AS n" in sql:
            return {"n": 0}
        if "total_employees" in sql:
            return {"total_employees": 0, "total_departments": 4, "avg_salary": 0, "new_joiners": 0}
        return None

    def execute(sql, params=None):
        calls["execute"].append((sql, params))
        return 42

    monkeypatch.setattr(db, "query_one", query_one)
    monkeypatch.setattr(db, "query_all", lambda sql, params=None: [])
    monkeypatch.setattr(db, "execute", execute)
    monkeypatch.setattr(db, "ping", lambda: True)
    return calls


@pytest.fixture
def client(fake_db):
    return create_app(TestConfig).test_client()


@pytest.fixture
def logged_in(client):
    client.post("/login", data={"username": "admin", "password": "Secret123!"})
    return client
