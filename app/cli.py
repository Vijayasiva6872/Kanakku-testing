"""Admin commands:
    flask --app run init-db        create the tables from database/schema.sql
    flask --app run create-admin   create an admin user (asks for the password)
"""
import os

import click
from werkzeug.security import generate_password_hash

from app import db

SCHEMA = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database", "schema.sql")


def register(app):
    @app.cli.command("init-db")
    def init_db():
        with open(SCHEMA, encoding="utf-8") as f:
            lines = [ln for ln in f if not ln.strip().startswith("--")]
        for stmt in "".join(lines).split(";"):
            if stmt.strip():
                db.execute(stmt)
        click.echo("Database tables are ready.")

    @app.cli.command("create-admin")
    @click.option("--username", prompt=True)
    @click.password_option()
    def create_admin(username, password):
        username = username.strip()
        if len(username) < 3 or len(password) < 8:
            raise click.ClickException("Username needs 3+ characters and password 8+ characters.")
        if db.query_one("SELECT id FROM admins WHERE username=%s", (username,)):
            raise click.ClickException(f"Admin '{username}' already exists.")
        db.execute("INSERT INTO admins (username, password_hash) VALUES (%s, %s)",
                   (username, generate_password_hash(password)))
        click.echo(f"Admin '{username}' created.")
