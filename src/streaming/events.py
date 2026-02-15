"""
Full event-based streaming with detailed event processing.

Demonstrates iterating over all stream event types, including text,
thinking, input_json, content block boundaries, and message-level events.
"""

import logging
import sys
from typing import Optional

from anthropic import Anthropic
from anthropic.types import Message

logger = logging.getLogger(__name__)


def stream_with_events(
    client: Anthropic,
    prompt: str,
    model: str = "claude-sonnet-4-20250514",
    max_tokens: int = 1024,
    system: Optional[str] = None,
    show_usage: bool = True,
) -> Message:
    """Stream a response and display all event types.

    Processes every event type from the stream, printing detailed
    information about text deltas, content block boundaries, and
    message-level events. Useful for understanding the full event
    flow or building rich UIs.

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
    logger.info("Starting event stream (model=%s, max_tokens=%d)", model, max_tokens)

    kwargs: dict = {
        "model": model,
        "max_tokens": max_tokens,
        "messages": [{"role": "user", "content": prompt}],
    }
    if system:
        kwargs["system"] = system

    with client.messages.stream(**kwargs) as stream:
        for event in stream:
            _handle_event(event)

        final_message = stream.get_final_message()

    if show_usage:
        usage = final_message.usage
        print(
            f"\n--- Usage: {usage.input_tokens} input tokens, "
            f"{usage.output_tokens} output tokens ---"
        )

    logger.info(
        "Event stream completed (stop_reason=%s, output_tokens=%d)",
        final_message.stop_reason,
        final_message.usage.output_tokens,
    )
    return final_message


def _handle_event(event: object) -> None:
    """Dispatch and display a single stream event.

    Args:
        event: A parsed stream event from the MessageStream iterator.
    """
    event_type = getattr(event, "type", None)

    if event_type == "message_start":
        print("[message_start] Streaming response...\n")

    elif event_type == "content_block_start":
        content_block = getattr(event, "content_block", None)
        block_type = getattr(content_block, "type", "unknown")
        print(f"\n[content_block_start] type={block_type}")

    elif event_type == "text":
        print(event.text, end="", flush=True)

    elif event_type == "thinking":
        print(f"[thinking] {event.thinking}", end="", flush=True)

    elif event_type == "input_json":
        print(f"[input_json] delta={event.partial_json}", end="", flush=True)

    elif event_type == "content_block_stop":
        content_block = getattr(event, "content_block", None)
        block_type = getattr(content_block, "type", "unknown")
        print(f"\n[content_block_stop] type={block_type}")

    elif event_type == "message_delta":
        delta = getattr(event, "delta", None)
        stop_reason = getattr(delta, "stop_reason", None)
        if stop_reason:
            print(f"\n[message_delta] stop_reason={stop_reason}")

    elif event_type == "message_stop":
        print("[message_stop] Stream complete.")

    elif event_type == "content_block_delta":
        # Raw delta events are also yielded alongside high-level events;
        # we skip them here since we handle text/thinking/input_json above.
        pass

    else:
        logger.debug("Unhandled event type: %s", event_type)
