from functools import wraps

from flask import flash, redirect, request, session, url_for


def login_required(view):
    """Put @login_required on any page that only a logged-in admin may see."""
    @wraps(view)
    def wrapped(*args, **kwargs):
        if "admin_id" not in session:
            flash("Please log in first.", "warning")
            return redirect(url_for("auth.login", next=request.path))
        return view(*args, **kwargs)
    return wrapped
