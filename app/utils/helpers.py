from datetime import datetime


def format_date(value):
    if not value:
        return "—"
    if isinstance(value, str):
        return value
    return value.strftime("%Y-%m-%d")


def days_until(deadline):
    if not deadline:
        return None
    if isinstance(deadline, str):
        deadline = datetime.strptime(deadline, "%Y-%m-%d").date()
    today = datetime.now().date()
    return (deadline - today).days
