#!/usr/bin/env python3
"""
Multi-turn streaming conversation example.

Demonstrates maintaining conversation history across multiple streamed
exchanges with Claude. Each response is streamed in real-time, and the
accumulated messages are fed back for the next turn.

Usage:
    python examples/multi_turn_stream.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from anthropic import Anthropic
from anthropic.types import MessageParam

from src.client import create_client


def main() -> None:
    client = create_client()
    model = "claude-sonnet-4-20250514"
    max_tokens = 1024
    messages: list[MessageParam] = []

    print("Multi-turn streaming conversation with Claude")
    print("Type 'quit' or 'exit' to end the conversation.\n")

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGoodbye!")
            break

        if not user_input:
            continue
        if user_input.lower() in ("quit", "exit"):
            print("Goodbye!")
            break

        # Append the user message to history
        messages.append({"role": "user", "content": user_input})

        # Stream the assistant response
        print("Claude: ", end="", flush=True)
        with client.messages.stream(
            model=model,
            max_tokens=max_tokens,
            messages=messages,
        ) as stream:
            for event in stream:
                if event.type == "text":
                    print(event.text, end="", flush=True)
            print()  # Newline after response

            final_message = stream.get_final_message()

        # Append the assistant response to history for multi-turn
        messages.append({"role": "assistant", "content": final_message.content})

        usage = final_message.usage
        print(
            f"  [{usage.input_tokens} in / {usage.output_tokens} out tokens]\n"
        )


if __name__ == "__main__":
    main()
