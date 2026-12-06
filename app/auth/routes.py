"""Admin login and logout."""
import logging

from flask import Blueprint, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from app import db

auth_bp = Blueprint("auth", __name__)
log = logging.getLogger(__name__)


@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if "admin_id" in session:
        return redirect(url_for("main.dashboard"))

    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        admin = db.query_one("SELECT id, username, password_hash FROM admins WHERE username=%s", (username,))

        if admin and check_password_hash(admin["password_hash"], password):
            session.clear()              # new session on login (prevents session fixation)
            session.permanent = True     # uses PERMANENT_SESSION_LIFETIME (30 min)
            session["admin_id"] = admin["id"]
            session["username"] = admin["username"]
            log.info("Admin %s logged in", admin["username"])
            flash(f"Welcome, {admin['username']}!", "success")
            next_url = request.args.get("next", "")
            # only allow redirects inside this site
            if next_url.startswith("/") and not next_url.startswith("//"):
                return redirect(next_url)
            return redirect(url_for("main.dashboard"))

        log.warning("Failed login for username %r", username)
        flash("Invalid username or password.", "danger")

    return render_template("auth/login.html")


@auth_bp.route("/logout", methods=["POST"])
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("auth.login"))
