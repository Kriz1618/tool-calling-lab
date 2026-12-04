"""Tool-calling orchestration loop."""

import json
from typing import Any

from src.llm import chat
from src.tools import TOOL_REGISTRY, TOOLS

MAX_ITERATIONS = 5


def _response_as_dict(response: Any) -> Any:
    """Convert Groq's response model to a JSON-serializable representation."""
    if hasattr(response, "model_dump"):
        return response.model_dump()
    if hasattr(response, "to_dict"):
        return response.to_dict()
    return response


def run(user_input: str, debug: bool = False) -> str:
    """Run the model/tool loop and return the model's final text response."""
    messages: list[dict[str, Any]] = [{"role": "user", "content": user_input}]

    for _ in range(MAX_ITERATIONS):
        if debug:
            print("Request messages:")
            print(json.dumps(messages, indent=2, ensure_ascii=False))

        response = chat(messages, TOOLS)
        if debug:
            print("Response:")
            print(
                json.dumps(
                    _response_as_dict(response),
                    indent=2,
                    ensure_ascii=False,
                    default=str,
                )
            )

        choice = response.choices[0]
        if choice.finish_reason == "stop":
            return choice.message.content or ""
        if choice.finish_reason != "tool_calls":
            raise RuntimeError(
                f"Unexpected finish_reason: {choice.finish_reason!r}"
            )

        assistant_message = choice.message
        if hasattr(assistant_message, "model_dump"):
            messages.append(assistant_message.model_dump(exclude_none=True))
        else:
            messages.append(
                {
                    "role": "assistant",
                    "content": assistant_message.content,
                    "tool_calls": assistant_message.tool_calls,
                }
            )

        for tool_call in assistant_message.tool_calls or []:
            function_name = tool_call.function.name
            try:
                function = TOOL_REGISTRY[function_name]
            except KeyError as error:
                raise RuntimeError(f"Unknown tool requested: {function_name}") from error

            arguments = json.loads(tool_call.function.arguments)
            result = function(**arguments)
            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                }
            )

    raise RuntimeError(f"Tool-calling loop exceeded {MAX_ITERATIONS} iterations")
