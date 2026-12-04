"""Thin wrapper around Groq's chat completions API."""

import os
from typing import Any

from groq import Groq

from src.tools import Tool

DEFAULT_MODEL = "openai/gpt-oss-20b"
MODEL_ENV_VAR = "GROQ_MODEL"


def chat(
    messages: list[dict[str, Any]],
    tools: list[Tool]
) -> Any:
    """Send a chat completion request and return Groq's raw response."""
    model = os.getenv(MODEL_ENV_VAR, DEFAULT_MODEL)
    client = Groq()
    api_tools = [
        {
            "type": "function",
            "function": {
                "name": tool.name,
                "description": tool.description,
                "parameters": tool.parameters,
            },
        }
        for tool in tools
    ]
    return client.chat.completions.create(
        model=model,
        messages=messages,
        tools=api_tools,
        temperature=0,
        tool_choice="auto"
    )
