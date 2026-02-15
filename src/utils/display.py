"""
Display helpers for formatting streaming output.

Provides utilities for printing message summaries, usage statistics,
and formatted content blocks.
"""

from anthropic.types import Message


def print_message_summary(message: Message) -> None:
    """Print a summary of a completed message.

    Displays the message ID, model, stop reason, content block types,
    and token usage.

    Args:
        message: A fully accumulated Message object.
    """
    print("\n" + "=" * 60)
    print("MESSAGE SUMMARY")
    print("=" * 60)
    print(f"  ID:          {message.id}")
    print(f"  Model:       {message.model}")
    print(f"  Stop Reason: {message.stop_reason}")
    print(f"  Role:        {message.role}")

    print(f"\n  Content Blocks ({len(message.content)}):")
    for i, block in enumerate(message.content):
        block_type = block.type
        if block_type == "text":
            text_preview = block.text[:80] + "..." if len(block.text) > 80 else block.text
            print(f"    [{i}] text: {text_preview!r}")
        elif block_type == "thinking":
            thinking_preview = block.thinking[:80] + "..." if len(block.thinking) > 80 else block.thinking
            print(f"    [{i}] thinking: {thinking_preview!r}")
        elif block_type == "tool_use":
            print(f"    [{i}] tool_use: name={block.name}, id={block.id}")
        else:
            print(f"    [{i}] {block_type}")

    usage = message.usage
    print(f"\n  Usage:")
    print(f"    Input tokens:  {usage.input_tokens}")
    print(f"    Output tokens: {usage.output_tokens}")
    if hasattr(usage, "cache_creation_input_tokens") and usage.cache_creation_input_tokens:
        print(f"    Cache creation: {usage.cache_creation_input_tokens}")
    if hasattr(usage, "cache_read_input_tokens") and usage.cache_read_input_tokens:
        print(f"    Cache read:     {usage.cache_read_input_tokens}")
    print("=" * 60)
