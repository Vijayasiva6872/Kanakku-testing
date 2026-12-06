"""Employee pages: list + search, add, details, edit, delete."""
import logging
import math

import pymysql
from flask import Blueprint, abort, current_app, flash, redirect, render_template, request, url_for

from app import db
from app.auth.decorators import login_required
from app.validators import validate_employee

employees_bp = Blueprint("employees", __name__)
log = logging.getLogger(__name__)

SELECT_EMPLOYEE = """
    SELECT e.*, d.name AS department
    FROM employees e JOIN departments d ON d.id = e.department_id
"""


def _departments():
    return db.query_all("SELECT id, name FROM departments ORDER BY name")


def _get_or_404(emp_id):
    emp = db.query_one(SELECT_EMPLOYEE + " WHERE e.id=%s", (emp_id,))
    if emp is None:
        abort(404)
    return emp


def _duplicate_message(err):
    text = str(err)
    if "email" in text:
        return "An employee with this email already exists."
    if "employee_code" in text:
        return "This Employee ID is already used."
    return "This record conflicts with an existing one."


@employees_bp.route("/")
@login_required
def list_employees():
    q = request.args.get("q", "").strip()
    dept = request.args.get("department", "").strip()
    page = max(request.args.get("page", 1, type=int), 1)
    per_page = current_app.config["EMPLOYEES_PER_PAGE"]

    where, params = [], []
    if q:
        like = f"%{q}%"
        where.append("(e.name LIKE %s OR e.email LIKE %s OR e.employee_code LIKE %s "
                     "OR e.designation LIKE %s OR e.phone LIKE %s)")
        params += [like] * 5
    if dept.isdigit():
        where.append("e.department_id = %s")
        params.append(int(dept))
    where_sql = (" WHERE " + " AND ".join(where)) if where else ""

    total = db.query_one("SELECT COUNT(*) AS n FROM employees e" + where_sql, params)["n"]
    pages = max(math.ceil(total / per_page), 1)
    page = min(page, pages)
    employees = db.query_all(
        SELECT_EMPLOYEE + where_sql + " ORDER BY e.name LIMIT %s OFFSET %s",
        params + [per_page, (page - 1) * per_page],
    )
    return render_template("employees/list.html", employees=employees, departments=_departments(),
                           q=q, dept=dept, page=page, pages=pages, total=total)


@employees_bp.route("/add", methods=["GET", "POST"])
@login_required
def add_employee():
    form, errors = {}, {}
    if request.method == "POST":
        form, errors = validate_employee(request.form)
        if not errors:
            try:
                new_id = db.execute(
                    """INSERT INTO employees (employee_code, name, email, phone, department_id,
                                              designation, salary, joining_date)
                       VALUES (%s, %s, %s, %s, %s, %s, %s, %s)""",
                    (form["employee_code"], form["name"], form["email"], form["phone"],
                     form["department_id"], form["designation"], form["salary"], form["joining_date"]),
                )
                flash(f"Employee {form['name']} added.", "success")
                return redirect(url_for("employees.detail", emp_id=new_id))
            except pymysql.err.IntegrityError as err:
                flash(_duplicate_message(err), "danger")
        else:
            flash("Please fix the errors below.", "danger")
    return render_template("employees/form.html", form=form, errors=errors,
                           departments=_departments(), mode="add")


@employees_bp.route("/<int:emp_id>")
@login_required
def detail(emp_id):
    return render_template("employees/detail.html", emp=_get_or_404(emp_id))


@employees_bp.route("/<int:emp_id>/edit", methods=["GET", "POST"])
@login_required
def edit_employee(emp_id):
    emp = _get_or_404(emp_id)
    form, errors = emp, {}
    if request.method == "POST":
        form, errors = validate_employee(request.form)
        if not errors:
            try:
                db.execute(
                    """UPDATE employees SET employee_code=%s, name=%s, email=%s, phone=%s,
                              department_id=%s, designation=%s, salary=%s, joining_date=%s
                       WHERE id=%s""",
                    (form["employee_code"], form["name"], form["email"], form["phone"],
                     form["department_id"], form["designation"], form["salary"],
                     form["joining_date"], emp_id),
                )
                flash("Employee updated.", "success")
                return redirect(url_for("employees.detail", emp_id=emp_id))
            except pymysql.err.IntegrityError as err:
                flash(_duplicate_message(err), "danger")
        else:
            flash("Please fix the errors below.", "danger")
    return render_template("employees/form.html", form=form, errors=errors,
                           departments=_departments(), mode="edit", emp_id=emp_id)


@employees_bp.route("/<int:emp_id>/delete", methods=["POST"])
@login_required
def delete_employee(emp_id):
    emp = _get_or_404(emp_id)
    db.execute("DELETE FROM employees WHERE id=%s", (emp_id,))
    log.info("Deleted employee %s (%s)", emp["employee_code"], emp["name"])
    flash(f"Employee {emp['name']} deleted.", "info")
    return redirect(url_for("employees.list_employees"))
