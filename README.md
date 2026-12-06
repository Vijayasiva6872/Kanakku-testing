# Employee Management System (Flask + MySQL)

A two-tier web app: **Flask** (Python) shows the pages, **MySQL 8.0** stores the data.
Admin login, dashboard, employees (add / list / search / details / edit / delete), departments, logout.

## Folder structure (what each file does)

```
employee-management-system/
├── app/
│   ├── __init__.py          create_app(): builds the app, turns on CSRF protection, registers all parts
│   ├── config.py            settings read from environment variables (DB host, user, password, SECRET_KEY)
│   ├── db.py                MySQL helper: query_all, query_one, execute, ping (safe %s parameters only)
│   ├── validators.py        checks form input (email, phone, salary, date, etc.)
│   ├── cli.py               commands: flask init-db, flask create-admin
│   ├── auth/
│   │   ├── routes.py        /login and /logout (hashed passwords, 30-minute sessions)
│   │   └── decorators.py    @login_required: sends visitors to the login page
│   ├── main/routes.py       /dashboard (counts, per-department totals, recent employees) and /health
│   ├── employees/routes.py  employee list + search + filter + pages, add, details, edit, delete
│   ├── departments/routes.py department list, add, edit, delete (blocked if it still has employees)
│   ├── templates/           HTML pages (Bootstrap 5): base, login, dashboard, employees, departments, errors
│   └── static/css/style.css small style tweaks
├── database/schema.sql      MySQL tables: admins, departments, employees (+ 4 starter departments)
├── tests/                   pytest tests (use a fake database, so they run in Jenkins without MySQL)
├── run.py                   start on your own computer (reads .env)
├── wsgi.py                  start point for Gunicorn inside Docker
├── Dockerfile               builds the app image (Python 3.12, Gunicorn, non-root user, health check)
├── docker-compose.yml       local testing only: app + MySQL 8.0 together
├── requirements.txt         Python packages
├── .env.example             sample settings (copy to .env; .env is never committed)
├── .gitignore / .dockerignore  keep secrets and junk out of GitHub and the image
└── pytest.ini
```

## Database tables

| Table | Columns |
|---|---|
| admins | id, username (unique), password_hash, created_at |
| departments | id, name (unique), description, created_at |
| employees | id, employee_code (Employee ID, unique), name, email (unique), phone, department_id → departments.id, designation, salary DECIMAL(12,2), joining_date, created_at, updated_at |

## Run on your computer (option A: Python + your own MySQL)

```bash
python3 -m venv venv
source venv/bin/activate              # Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env                  # then edit .env: DB_* values and a long random SECRET_KEY
flask --app run init-db               # creates the tables
flask --app run create-admin          # asks for username and password (password is stored hashed)
python run.py                         # open http://127.0.0.1:5000
```
Make a random SECRET_KEY with: `python3 -c "import secrets; print(secrets.token_hex(32))"`

## Run on your computer (option B: Docker, no MySQL install needed)

```bash
cp .env.example .env                  # fill in values (DB_HOST is set to "db" automatically)
docker compose up --build -d
docker compose exec web flask --app wsgi create-admin
# open http://localhost:5000
```

## Run tests
```bash
pytest -q
```

## Production (AWS)
On the App EC2 the container gets its settings from an env file kept only on the server
(DB_HOST = your RDS endpoint):
```bash
docker build -t ems-app .
docker run -d --name ems-app --restart unless-stopped -p 80:5000 --env-file /home/ubuntu/ems.env ems-app
curl http://localhost/health        # {"database":"up","status":"ok"}
```
Set `SESSION_COOKIE_SECURE=true` once the site uses HTTPS.

## Security built in
- Passwords hashed (Werkzeug scrypt); no passwords anywhere in the code
- CSRF token on every form; delete and logout are POST only
- All SQL uses parameters (%s), so no SQL injection
- Session cookie is HttpOnly + SameSite, expires after 30 minutes
- Login redirect only to pages inside the site
- Container runs as a non-root user
