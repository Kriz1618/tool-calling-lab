"""Command-line entry point for the tool-calling lab."""

import argparse

from dotenv import load_dotenv

from src.loop import run


def main() -> None:
    """Parse command-line options and run the tool-calling example."""
    load_dotenv()

    parser = argparse.ArgumentParser(description="Run the Groq tool-calling lab.")
    parser.add_argument(
        "user_input",
        nargs="?",
        help="The question or instruction to send to the model.",
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print request messages and raw model responses.",
    )
    args = parser.parse_args()

    user_input = args.user_input
    if user_input is None:
        user_input = input("What would you like to ask? ")

    print(run(user_input, debug=args.debug))


if __name__ == "__main__":
    main()
