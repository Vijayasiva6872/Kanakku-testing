from datetime import date, timedelta

from app import db
from app.validators import validate_department, validate_employee

GOOD_EMPLOYEE = {
    "employee_code": "emp001", "name": "Asha Kumar", "email": "Asha@Example.com",
    "phone": "+91 98765 43210", "department_id": "1", "designation": "Developer",
    "salary": "55000", "joining_date": "2024-01-15",
}


def test_health_ok(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.get_json()["database"] == "up"


def test_health_db_down(client, monkeypatch):
    monkeypatch.setattr(db, "ping", lambda: False)
    assert client.get("/health").status_code == 503


def test_pages_need_login(client):
    for url in ["/dashboard", "/employees/", "/employees/add", "/departments/"]:
        resp = client.get(url)
        assert resp.status_code == 302 and "/login" in resp.headers["Location"]


def test_login_wrong_password(client):
    resp = client.post("/login", data={"username": "admin", "password": "wrong"})
    assert b"Invalid username or password" in resp.data


def test_login_and_logout(logged_in):
    assert logged_in.get("/dashboard").status_code == 200
    logged_in.post("/logout")
    assert logged_in.get("/dashboard").status_code == 302


def test_login_blocks_external_redirect(client):
    resp = client.post("/login?next=//evil.com", data={"username": "admin", "password": "Secret123!"})
    assert resp.headers["Location"].endswith("/dashboard")


def test_employee_and_department_pages(logged_in):
    for url in ["/employees/", "/employees/?q=asha&department=1", "/employees/add", "/departments/", "/departments/add"]:
        assert logged_in.get(url).status_code == 200, url


def test_add_employee_saves(logged_in, fake_db):
    resp = logged_in.post("/employees/add", data=GOOD_EMPLOYEE)
    assert resp.status_code == 302
    sql, params = fake_db["execute"][-1]
    assert sql.strip().startswith("INSERT INTO employees")
    assert params[0] == "EMP001" and params[2] == "asha@example.com"


def test_add_employee_invalid_not_saved(logged_in, fake_db):
    resp = logged_in.post("/employees/add", data={**GOOD_EMPLOYEE, "email": "bad"})
    assert resp.status_code == 200 and b"valid email" in resp.data
    assert fake_db["execute"] == []


def test_validate_employee_rules():
    _, errors = validate_employee(GOOD_EMPLOYEE)
    assert errors == {}
    future = (date.today() + timedelta(days=5)).isoformat()
    _, errors = validate_employee({**GOOD_EMPLOYEE, "salary": "-1", "phone": "abc", "joining_date": future})
    assert {"salary", "phone", "joining_date"} <= errors.keys()


def test_validate_department():
    assert validate_department({"name": "IT"})[1] == {}
    assert "name" in validate_department({"name": "x"})[1]


def test_unknown_page_404(logged_in):
    assert logged_in.get("/nope").status_code == 404
