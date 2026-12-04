# tool-calling-lab

A minimal Python example of a tool-calling orchestration loop using Groq's raw
chat completions client.

## Setup and run with uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/) and run
these commands from the project directory:

```bash
uv sync
cp .env.example .env
uv run python main.py "What is 23 times 19?"
```

Set `GROQ_API_KEY` in `.env`. Optionally change `GROQ_MODEL` to select a
different Groq-supported model; it defaults to `openai/gpt-oss-20b`. Add
`--debug` to inspect the exchange:

```bash
uv run python main.py "What is 23 times 19?" --debug
```

When starting a project from a new empty directory instead of cloning this
repository, initialize it with uv first:

```bash
uv init
uv sync
uv run python main.py "What is 23 times 19?"
```

With debug output enabled, observe the assistant's `tool_call` id, its
arguments (encoded as a JSON string), and the response's `finish_reason`.
The loop sends each tool result back with the matching id, then continues until
the model returns `finish_reason: "stop"` and its final answer.

The registered tools include `calculate` for basic arithmetic and
`advanced_calculate` for multiplication (`times`) and square roots (`sqrt`).

## Testing finish reasons

To experiment with the response `finish_reason`, adjust `max_tokens` in
`client.chat.completions.create(...)` in `src/llm.py` (it is currently set to
`116`). Run with `--debug` to inspect the returned reason. A low token limit can
produce `finish_reason: "length"`; the loop accepts `"stop"` and `"tool_calls"`
and raises an error for other finish reasons. A very low limit may also prevent
the model from completing a tool call.

Run the unit tests for the loop without making API requests:

```bash
uv run python -m unittest discover -s tests -v
```
