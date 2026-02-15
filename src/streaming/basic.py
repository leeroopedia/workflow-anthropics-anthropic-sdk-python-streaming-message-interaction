"""
Basic synchronous streaming using the Anthropic SDK.

Demonstrates the simplest streaming patterns: text_stream for quick text
output, and the stream context manager for more control.
"""

import logging
import sys
from typing import Optional

from anthropic import Anthropic
from anthropic.types import Message

logger = logging.getLogger(__name__)


def stream_text_simple(
    client: Anthropic,
    prompt: str,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 1024,
    system: Optional[str] = None,
) -> str:
    """Stream a response and print text as it arrives using text_stream.

    This is the simplest streaming pattern. It uses the text_stream
    convenience iterator which yields only text deltas, hiding all
    other event types.

    Args:
        client: Anthropic client instance.
        prompt: User message to send.
        model: Model identifier.
        max_tokens: Maximum tokens to generate.
        system: Optional system prompt.

    Returns:
        The complete response text.
    """
    logger.info("Starting simple text stream (model=%s, max_tokens=%d)", model, max_tokens)

    kwargs: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    with client.messages.stream(**kwargs) as stream:
        collected_text = []
        for text in stream.text_stream:
            print(text, end="", flush=True)
            collected_text.append(text)
        print()  # Final newline

    full_text = "".join(collected_text)
    logger.info("Stream completed, received %d characters", len(full_text))
    return full_text


def stream_text(
    client: Anthropic,
    prompt: str,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 1024,
    system: Optional[str] = None,
    show_usage: bool = True,
) -> Message:
    """Stream a response with text output and return the final message.

    Uses the full event iterator but only processes text events for display.
    Returns the complete Message object with usage statistics.

    Args:
        client: Anthropic client instance.
        prompt: User message to send.
        model: Model identifier.
        max_tokens: Maximum tokens to generate.
        system: Optional system prompt.
        show_usage: Whether to print token usage after completion.

    Returns:
        The fully accumulated Message object.
    """
    logger.info("Starting text stream (model=%s, max_tokens=%d)", model, max_tokens)

    kwargs: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    with client.messages.stream(**kwargs) as stream:
        for event in stream:
            if event.type == "text":
                print(event.text, end="", flush=True)
        print()  # Final newline

        final_message = stream.get_final_message()

    if show_usage:
        usage = final_message.usage
        print(
            f"\n--- Usage: {usage.input_tokens} input tokens, "
            f"{usage.output_tokens} output tokens ---"
        )

    logger.info(
        "Stream completed (stop_reason=%s, output_tokens=%d)",
        final_message.stop_reason,
        final_message.usage.output_tokens,
    )
    return final_message
