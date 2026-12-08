"""Built-in tools for the offline brain."""
import ast
import datetime
import math
import operator
import re

_MAX_EXPRESSION_LENGTH = 128
_MAX_NODES = 32
_MAX_ABS_VALUE = 1_000_000_000_000
_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
}
_UNARY_OPERATORS = {ast.UAdd: operator.pos, ast.USub: operator.neg}


def get_time() -> str:
    return "It's " + datetime.datetime.now().strftime("%I:%M %p")


def get_date() -> str:
    return "Today is " + datetime.datetime.now().strftime("%A, %d %B %Y")


def _evaluate(node: ast.AST) -> int | float:
    if isinstance(node, ast.Expression):
        return _evaluate(node.body)
    if isinstance(node, ast.Constant) and type(node.value) in (int, float):
        value = node.value
    elif isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY_OPERATORS:
        value = _UNARY_OPERATORS[type(node.op)](_evaluate(node.operand))
    elif isinstance(node, ast.BinOp) and type(node.op) in _OPERATORS:
        left = _evaluate(node.left)
        right = _evaluate(node.right)
        if isinstance(node.op, ast.Pow) and abs(right) > 10:
            raise ValueError("Exponent is too large")
        value = _OPERATORS[type(node.op)](left, right)
    else:
        raise ValueError("Unsupported expression")

    if isinstance(value, complex) or not math.isfinite(value) or abs(value) > _MAX_ABS_VALUE:
        raise ValueError("Result is outside the supported range")
    return value


def calculate(expr: str) -> str | None:
    """Evaluate a bounded arithmetic expression without executing Python code."""
    if not isinstance(expr, str) or not expr.strip() or len(expr) > _MAX_EXPRESSION_LENGTH:
        return None
    normalized = expr.strip().replace("^", "**")
    normalized = re.sub(r"(?<=\d)\s*x\s*(?=\d|\()", "*", normalized, flags=re.IGNORECASE)
    if not re.fullmatch(r"[0-9+\-*/().%\s*]+", normalized):
        return None
    try:
        tree = ast.parse(normalized, mode="eval")
        if sum(1 for _ in ast.walk(tree)) > _MAX_NODES:
            return None
        result = _evaluate(tree)
        return f"{result:,g}"
    except (ArithmeticError, SyntaxError, TypeError, ValueError, OverflowError):
        return None
