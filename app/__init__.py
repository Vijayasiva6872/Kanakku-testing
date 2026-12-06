"""Application factory: builds and returns the Flask app."""
import logging
import os

from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect

from app import db
from app.config import Config

csrf = CSRFProtect()


def create_app(config_object=Config):
    app = Flask(__name__)
    app.config.from_object(config_object)

    if not app.config.get("SECRET_KEY"):
        raise RuntimeError("SECRET_KEY is not set. Put it in .env or pass it as an environment variable.")

    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"),
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    csrf.init_app(app)   # protects every POST form from CSRF attacks
    db.init_app(app)     # closes the MySQL connection after each request

    from app.auth.routes import auth_bp
    from app.departments.routes import departments_bp
    from app.employees.routes import employees_bp
    from app.main.routes import main_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(employees_bp, url_prefix="/employees")
    app.register_blueprint(departments_bp, url_prefix="/departments")

    from app import cli
    cli.register(app)

    @app.after_request
    def security_headers(resp):
        resp.headers.setdefault("X-Content-Type-Options", "nosniff")
        resp.headers.setdefault("X-Frame-Options", "DENY")
        resp.headers.setdefault("Referrer-Policy", "same-origin")
        return resp

    @app.errorhandler(404)
    def not_found(_e):
        return render_template("errors/404.html"), 404

    @app.errorhandler(500)
    def server_error(_e):
        return render_template("errors/500.html"), 500

    return app
