"""Tool definitions and their local implementations."""

from dataclasses import dataclass
from math import sqrt
from typing import Any, Callable


@dataclass
class Tool:
    """A callable tool and the JSON Schema used to describe it to the model."""

    name: str
    description: str
    parameters: dict[str, Any]
    fn: Callable[..., str]


def calculate(a: float, b: float, op: str) -> str:
    """Calculate a basic arithmetic operation and return the result as text."""
    operations: dict[str, Callable[[float, float], float]] = {
        "+": lambda left, right: left + right,
        "-": lambda left, right: left - right,
        "*": lambda left, right: left * right,
        "/": lambda left, right: left / right,
    }

    if op not in operations:
        raise ValueError(f"Unsupported operation: {op}")
    if op == "/" and b == 0:
        return "Error: division by zero"

    return str(operations[op](a, b))


def advanced_calculate(a: float, op: str, b: float | None = None) -> str:
    """Calculate multiplication or a square root and return the result as text."""
    if op == "sqrt":
        return str(sqrt(a))
    if op == "times":
        if b is None:
            raise ValueError("The 'times' operation requires a second number.")
        return str(a * b)
    raise ValueError(f"Unsupported operation: {op}")


TOOLS: list[Tool] = [
    Tool(
        name="calculate",
        description="Perform basic arithmetic on two numbers.",
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "The first number."},
                "b": {"type": "number", "description": "The second number."},
                "op": {
                    "type": "string",
                    "enum": ["+", "-", "*", "/"],
                    "description": "The arithmetic operation.",
                },
            },
            "required": ["a", "b", "op"],
            "additionalProperties": False,
        },
        fn=calculate,
    ),
    Tool(
        name="advanced_calculate",
        description=(
            "Perform multiplication ('times') or calculate the square root ('sqrt') "
            "of a number."
        ),
        parameters={
            "type": "object",
            "properties": {
                "a": {"type": "number", "description": "The number to use."},
                "b": {
                    "type": "number",
                    "description": "The second number; required for 'times'.",
                },
                "op": {
                    "type": "string",
                    "enum": ["sqrt", "times"],
                    "description": "Use 'sqrt' for square root or 'times' for multiplication.",
                },
            },
            "required": ["a", "op"],
            "additionalProperties": False,
        },
        fn=advanced_calculate,
    ),
]

TOOL_REGISTRY: dict[str, Callable[..., str]] = {
    tool.name: tool.fn for tool in TOOLS
}
