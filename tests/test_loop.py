import json
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from src.loop import run


def response(finish_reason, content=None, tool_calls=None):
    message = SimpleNamespace(content=content, tool_calls=tool_calls)
    choice = SimpleNamespace(finish_reason=finish_reason, message=message)
    return SimpleNamespace(choices=[choice])


class RunTests(unittest.TestCase):
    @patch("src.loop.chat")
    def test_stop_returns_final_message(self, chat):
        chat.return_value = response("stop", content="The answer is 42.")

        result = run("What is the answer?")

        self.assertEqual(result, "The answer is 42.")
        chat.assert_called_once()

    @patch("src.loop.chat")
    def test_tool_call_result_is_sent_before_final_stop(self, chat):
        tool_call = SimpleNamespace(
            id="call-1",
            function=SimpleNamespace(
                name="calculate",
                arguments=json.dumps({"a": 2, "b": 3, "op": "+"}),
            ),
        )
        chat.side_effect = [
            response("tool_calls", tool_calls=[tool_call]),
            response("stop", content="2 + 3 = 5."),
        ]

        result = run("What is 2 + 3?")

        self.assertEqual(result, "2 + 3 = 5.")
        self.assertEqual(chat.call_count, 2)
        messages_after_tool = chat.call_args_list[1].args[0]
        self.assertEqual(
            messages_after_tool[-1],
            {"role": "tool", "tool_call_id": "call-1", "content": "5"},
        )

    @patch("src.loop.chat")
    def test_length_finish_reason_raises_error(self, chat):
        chat.return_value = response("length")

        with self.assertRaisesRegex(
            RuntimeError, "Unexpected finish_reason: 'length'"
        ):
            run("Give me a long answer.")


if __name__ == "__main__":
    unittest.main()
