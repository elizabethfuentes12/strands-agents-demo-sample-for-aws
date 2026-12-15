"""Tools for demo 01: calculator, current time, and an offline AWS service catalog lookup."""
import ast
import math
import operator
from datetime import datetime, timezone
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from strands import tool

_OPS = {
    ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv, ast.Mod: operator.mod, ast.Pow: operator.pow,
    ast.USub: operator.neg, ast.UAdd: operator.pos,
}
_NAMES = {"pi": math.pi, "e": math.e}
_FUNCS = {f: getattr(math, f) for f in ("sqrt", "sin", "cos", "tan", "log", "log10", "exp", "floor", "ceil")}
_FUNCS.update(abs=abs, round=lambda x, n=0: round(x, max(-100, min(100, int(n)))))


def _eval(node):
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return node.value
    if isinstance(node, ast.BinOp) and type(node.op) in _OPS:
        left, right = _eval(node.left), _eval(node.right)
        if isinstance(node.op, ast.Pow) and (abs(right) > 100 or abs(left) > 1e100):
            raise ValueError("power too large")
        result = _OPS[type(node.op)](left, right)
        if isinstance(result, int) and result.bit_length() > 4000:
            raise ValueError("result too large")
        return result
    if isinstance(node, ast.UnaryOp) and type(node.op) in _OPS:
        return _OPS[type(node.op)](_eval(node.operand))
    if isinstance(node, ast.Name) and node.id in _NAMES:
        return _NAMES[node.id]
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in _FUNCS and not node.keywords:
        return _FUNCS[node.func.id](*[_eval(a) for a in node.args])
    raise ValueError("unsupported expression")


@tool
def calculator(expression: str) -> str:
    """Evaluate an arithmetic expression, e.g. "23 * 47" or "pi * 42 ** 2".

    Args:
        expression: Arithmetic using + - * / // % **, pi, e, and sqrt/sin/cos/tan/log/log10/exp/floor/ceil/abs/round.
    """
    try:
        return str(_eval(ast.parse(expression.replace("^", "**"), mode="eval").body))
    except (SyntaxError, ValueError, TypeError, ZeroDivisionError, OverflowError, RecursionError, MemoryError) as exc:
        return f"Error: cannot evaluate {expression[:80]!r} ({exc})."


@tool
def current_time(timezone_name: str = "UTC") -> str:
    """Return the current date and time in ISO 8601 format.

    Args:
        timezone_name: IANA time zone, e.g. "UTC" or "Europe/Madrid".
    """
    try:
        tz = timezone.utc if timezone_name.upper() == "UTC" else ZoneInfo(timezone_name)
    except (ZoneInfoNotFoundError, ValueError):
        return f"Error: unknown time zone {timezone_name!r}."
    return datetime.now(tz).isoformat()

# Small, static catalog so the demo works without network calls.
_CATALOG = {
    "bedrock": "Amazon Bedrock: fully managed foundation models via a single API.",
    "agentcore": "Amazon Bedrock AgentCore: secure serverless runtime for AI agents with per-session microVM isolation.",
    "lambda": "AWS Lambda: run code without provisioning servers, pay per millisecond.",
    "s3": "Amazon S3: object storage with 11 nines of durability.",
    "dynamodb": "Amazon DynamoDB: serverless NoSQL database with single-digit millisecond latency.",
    "appsync": "AWS AppSync Events: serverless WebSocket APIs for real-time pub/sub.",
    "amplify": "AWS Amplify: build and host full-stack web and mobile apps.",
}


@tool
def aws_service_lookup(service_name: str) -> str:
    """Look up a short description of an AWS service by name.

    Args:
        service_name: Name of the AWS service, e.g. "bedrock" or "lambda".
    """
    key = service_name.lower().strip().replace("amazon ", "").replace("aws ", "")
    for name, description in _CATALOG.items():
        if name in key:
            return description
    return f"Service '{service_name}' is not in the demo catalog. Known: {', '.join(_CATALOG)}."
