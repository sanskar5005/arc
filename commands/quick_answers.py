"""Quick answers: time, date aur simple calculator (AI ke bina, turant)."""

import ast
import operator
import re
from datetime import datetime

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
    ast.USub: operator.neg,
}

WORD_OPS = [
    (r"\bplus\b", "+"),
    (r"\bminus\b", "-"),
    (r"\b(times|into|multiplied by|gunaa)\b", "*"),
    (r"\b(divided by|by)\b", "/"),
    (r"\bx\b", "*"),
]


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.UnaryOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.operand))
    raise ValueError("unsafe")


def _calculate(t: str):
    expr = t
    for pattern, symbol in WORD_OPS:
        expr = re.sub(pattern, symbol, expr)
    expr = re.sub(r"^(calculate|what is|whats|kitna hota hai|kya hota hai)\s+", "", expr)
    expr = re.sub(r"\s*(kitna hota hai|kya hota hai|kitna hua|equals?)$", "", expr).strip()
    if not re.fullmatch(r"[\d\.\s\+\-\*/%\(\)]+", expr) or not re.search(r"\d\s*[\+\-\*/%]\s*\d", expr):
        return None
    try:
        result = _eval(ast.parse(expr, mode="eval").body)
    except Exception:
        return None
    if isinstance(result, float):
        result = round(result, 4)
        if result == int(result):
            result = int(result)
    return f"{expr} = {result}"


def handle(text: str):
    """Quick answer mila to message, warna None."""
    t = text.lower().strip(" .!?,")
    now = datetime.now()

    if re.search(r"\b(time|samay|baje)\b", t) and re.search(r"\b(kya|what|current|abhi|now|tell)\b", t):
        return "It is " + now.strftime("%I:%M %p").lstrip("0") + "."

    if re.search(r"\b(date|tareekh|tarikh|aaj)\b", t) and re.search(r"\b(kya|what|today|aaj|tell)\b", t):
        if "din" in t or "day" in t:
            return "Today is " + now.strftime("%A") + "."
        return "Today is " + now.strftime("%A, %d %B %Y") + "."

    return _calculate(t)