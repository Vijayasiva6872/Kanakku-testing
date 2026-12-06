"""Dashboard and the /health check used by Docker and Jenkins."""
from flask import Blueprint, jsonify, redirect, render_template, url_for

from app import db
from app.auth.decorators import login_required

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return redirect(url_for("main.dashboard"))


@main_bp.route("/dashboard")
@login_required
def dashboard():
    stats = db.query_one(
        """SELECT (SELECT COUNT(*) FROM employees)   AS total_employees,
                  (SELECT COUNT(*) FROM departments) AS total_departments,
                  (SELECT COALESCE(AVG(salary),0) FROM employees) AS avg_salary,
                  (SELECT COUNT(*) FROM employees
                     WHERE joining_date >= DATE_SUB(CURDATE(), INTERVAL 30 DAY)) AS new_joiners"""
    )
    by_department = db.query_all(
        """SELECT d.name, COUNT(e.id) AS total
           FROM departments d LEFT JOIN employees e ON e.department_id = d.id
           GROUP BY d.id, d.name ORDER BY total DESC, d.name"""
    )
    recent = db.query_all(
        """SELECT e.id, e.employee_code, e.name, e.designation, d.name AS department, e.joining_date
           FROM employees e JOIN departments d ON d.id = e.department_id
           ORDER BY e.created_at DESC, e.id DESC LIMIT 5"""
    )
    return render_template("main/dashboard.html", stats=stats, by_department=by_department, recent=recent)


@main_bp.route("/health")
def health():
    if db.ping():
        return jsonify(status="ok", database="up"), 200
    return jsonify(status="error", database="down"), 503
