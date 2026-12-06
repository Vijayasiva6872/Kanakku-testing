"""Input checks for forms. Each function returns (clean_data, errors)."""
import re
from datetime import date, datetime
from decimal import Decimal, InvalidOperation

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")
PHONE_RE = re.compile(r"^\+?[0-9][0-9\s-]{6,18}$")
NAME_RE = re.compile(r"^[A-Za-z][A-Za-z .'-]{1,99}$")
CODE_RE = re.compile(r"^[A-Za-z0-9-]{2,20}$")


def validate_employee(form):
    data = {
        "employee_code": form.get("employee_code", "").strip().upper(),
        "name": " ".join(form.get("name", "").split()),
        "email": form.get("email", "").strip().lower(),
        "phone": form.get("phone", "").strip(),
        "department_id": form.get("department_id", "").strip(),
        "designation": " ".join(form.get("designation", "").split()),
        "salary": form.get("salary", "").strip(),
        "joining_date": form.get("joining_date", "").strip(),
    }
    errors = {}

    if not CODE_RE.match(data["employee_code"]):
        errors["employee_code"] = "Use 2-20 letters, numbers or '-' (example: EMP001)."
    if not NAME_RE.match(data["name"]):
        errors["name"] = "Enter a valid name (letters, spaces, . ' -)."
    if len(data["email"]) > 150 or not EMAIL_RE.match(data["email"]):
        errors["email"] = "Enter a valid email address."
    if not PHONE_RE.match(data["phone"]):
        errors["phone"] = "Enter a valid phone number (7-15 digits, may start with +)."
    if not data["department_id"].isdigit():
        errors["department_id"] = "Choose a department."
    else:
        data["department_id"] = int(data["department_id"])
    if not (2 <= len(data["designation"]) <= 100):
        errors["designation"] = "Designation must be 2-100 characters."

    try:
        salary = Decimal(data["salary"])
        if salary < 0 or salary > Decimal("9999999999.99"):
            raise InvalidOperation
        data["salary"] = salary.quantize(Decimal("0.01"))
    except (InvalidOperation, ValueError):
        errors["salary"] = "Enter a salary between 0 and 9,999,999,999.99."

    try:
        joined = datetime.strptime(data["joining_date"], "%Y-%m-%d").date()
        if joined > date.today():
            errors["joining_date"] = "Joining date cannot be in the future."
        data["joining_date"] = joined
    except ValueError:
        errors["joining_date"] = "Enter a valid date."

    return data, errors


def validate_department(form):
    data = {
        "name": " ".join(form.get("name", "").split()),
        "description": form.get("description", "").strip() or None,
    }
    errors = {}
    if not (2 <= len(data["name"]) <= 100):
        errors["name"] = "Department name must be 2-100 characters."
    if data["description"] and len(data["description"]) > 255:
        errors["description"] = "Description must be 255 characters or less."
    return data, errors
