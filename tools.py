"""Built-in tools for the offline brain."""
import datetime
import re


def get_time() -> str:
    return "It's " + datetime.datetime.now().strftime("%I:%M %p")


def get_date() -> str:
    return "Today is " + datetime.datetime.now().strftime("%A, %d %B %Y")


def calculate(expr: str) -> str | None:
    """Safely evaluate a pure arithmetic expression."""
    expr = expr.strip().replace("^", "**").replace("x", "*")
    if not re.fullmatch(r"[0-9+\-*/().%\s*]+", expr):
        return None
    try:
        result = eval(expr, {"__builtins__": {}}, {})
        return f"{result:,g}"
    except Exception:
        return None
