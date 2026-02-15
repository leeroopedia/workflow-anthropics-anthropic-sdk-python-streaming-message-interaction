"""
Asynchronous streaming patterns using AsyncAnthropic.

Demonstrates non-blocking streaming for use in async applications
such as web servers, chatbots, and GUI applications.
"""

import logging
from typing import Optional

from anthropic import AsyncAnthropic
from anthropic.types import Message

logger = logging.getLogger(__name__)


async def async_stream_text(
    client: AsyncAnthropic,
    prompt: str,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 1024,
    system: Optional[str] = None,
    show_usage: bool = True,
) -> Message:
    """Asynchronously stream a response, printing text as it arrives.

    Uses the async context manager and async text_stream iterator
    for non-blocking streaming.

    Args:
        client: AsyncAnthropic client instance.
        prompt: User message to send.
        model: Model identifier.
        max_tokens: Maximum tokens to generate.
        system: Optional system prompt.
        show_usage: Whether to print token usage after completion.

    Returns:
        The fully accumulated Message object.
    """
    logger.info("Starting async text stream (model=%s, max_tokens=%d)", model, max_tokens)

    kwargs: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    async with client.messages.stream(**kwargs) as stream:
        async for text in stream.text_stream:
            print(text, end="", flush=True)
        print()

        final_message = await stream.get_final_message()

    if show_usage:
        usage = final_message.usage
        print(
            f"\n--- Usage: {usage.input_tokens} input tokens, "
            f"{usage.output_tokens} output tokens ---"
        )

    logger.info(
        "Async stream completed (stop_reason=%s, output_tokens=%d)",
        final_message.stop_reason,
        final_message.usage.output_tokens,
    )
    return final_message


async def async_stream_with_events(
    client: AsyncAnthropic,
    prompt: str,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 1024,
    system: Optional[str] = None,
    show_usage: bool = True,
) -> Message:
    """Asynchronously stream with full event processing.

    Iterates over all event types asynchronously, printing text deltas
    and event boundaries.

    Args:
        client: AsyncAnthropic client instance.
        prompt: User message to send.
        model: Model identifier.
        max_tokens: Maximum tokens to generate.
        system: Optional system prompt.
        show_usage: Whether to print token usage after completion.

    Returns:
        The fully accumulated Message object.
    """
    logger.info("Starting async event stream (model=%s, max_tokens=%d)", model, max_tokens)

    kwargs: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    async with client.messages.stream(**kwargs) as stream:
        async for event in stream:
            event_type = getattr(event, "type", None)
            if event_type == "text":
                print(event.text, end="", flush=True)
            elif event_type == "content_block_stop":
                print()
        print()

        final_message = await stream.get_final_message()

    if show_usage:
        usage = final_message.usage
        print(
            f"\n--- Usage: {usage.input_tokens} input tokens, "
            f"{usage.output_tokens} output tokens ---"
        )

    logger.info(
        "Async event stream completed (stop_reason=%s, output_tokens=%d)",
        final_message.stop_reason,
        final_message.usage.output_tokens,
    )
    return final_message
