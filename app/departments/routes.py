"""Department management: list, add, edit, delete."""
import pymysql
from flask import Blueprint, abort, flash, redirect, render_template, request, url_for

from app import db
from app.auth.decorators import login_required
from app.validators import validate_department

departments_bp = Blueprint("departments", __name__)


def _get_or_404(dept_id):
    dept = db.query_one("SELECT * FROM departments WHERE id=%s", (dept_id,))
    if dept is None:
        abort(404)
    return dept


@departments_bp.route("/")
@login_required
def list_departments():
    departments = db.query_all(
        """SELECT d.id, d.name, d.description, COUNT(e.id) AS employee_count
           FROM departments d LEFT JOIN employees e ON e.department_id = d.id
           GROUP BY d.id, d.name, d.description ORDER BY d.name"""
    )
    return render_template("departments/list.html", departments=departments)


@departments_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_department():
    form, errors = {}, {}
    if request.method == "POST":
        form, errors = validate_department(request.form)
        if not errors:
            try:
                db.execute("INSERT INTO departments (name, description) VALUES (%s, %s)",
                           (form["name"], form["description"]))
                flash(f"Department {form['name']} added.", "success")
                return redirect(url_for("departments.list_departments"))
            except pymysql.err.IntegrityError:
                errors["name"] = "A department with this name already exists."
    return render_template("departments/form.html", form=form, errors=errors, mode="add")


@departments_bp.route("/<int:dept_id>/edit", methods=["GET", "POST"])
@login_required
def edit_department(dept_id):
    form, errors = _get_or_404(dept_id), {}
    if request.method == "POST":
        form, errors = validate_department(request.form)
        if not errors:
            try:
                db.execute("UPDATE departments SET name=%s, description=%s WHERE id=%s",
                           (form["name"], form["description"], dept_id))
                flash("Department updated.", "success")
                return redirect(url_for("departments.list_departments"))
            except pymysql.err.IntegrityError:
                errors["name"] = "A department with this name already exists."
    return render_template("departments/form.html", form=form, errors=errors, mode="edit", dept_id=dept_id)


@departments_bp.route("/<int:dept_id>/delete", methods=["POST"])
@login_required
def delete_department(dept_id):
    dept = _get_or_404(dept_id)
    in_use = db.query_one("SELECT COUNT(*) AS n FROM employees WHERE department_id=%s", (dept_id,))["n"]
    if in_use:
        flash(f"Cannot delete {dept['name']}: it still has {in_use} employee(s). Move them first.", "warning")
    else:
        db.execute("DELETE FROM departments WHERE id=%s", (dept_id,))
        flash(f"Department {dept['name']} deleted.", "info")
    return redirect(url_for("departments.list_departments"))
