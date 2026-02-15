#!/usr/bin/env python3
"""
Full event-based streaming with the Anthropic Python SDK.

Streams Claude's response while displaying all event types, including
content block boundaries, text deltas, and message-level events.
Useful for debugging, understanding the streaming protocol, or building
rich interactive UIs.

Usage:
    python scripts/stream_events.py "Your prompt here"
    python scripts/stream_events.py --model claude-sonnet-4-20250514 "Tell me a story"
    python scripts/stream_events.py --summary "Explain streaming APIs"
    python scripts/stream_events.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import create_client
from src.streaming.events import stream_with_events
from src.utils.display import print_message_summary

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        "prompt",
        help="The message to send to Claude",
    )
    parser.add_argument(
        "--model",
        default="claude-sonnet-4-20250514",
        help="Model identifier (default: claude-sonnet-4-20250514)",
    )
    parser.add_argument(
        "--max-tokens",
        type=int,
        default=1024,
        help="Maximum tokens to generate (default: 1024)",
    )
    parser.add_argument(
        "--system",
        default=None,
        help="Optional system prompt",
    )
    parser.add_argument(
        "--no-usage",
        action="store_true",
        help="Hide token usage statistics",
    )
    parser.add_argument(
        "--summary",
        action="store_true",
        help="Show detailed message summary after streaming",
    )
    parser.add_argument(
        "--api-key",
        default=None,
        help="Anthropic API key (default: reads ANTHROPIC_API_KEY env var)",
    )
    args = parser.parse_args()

    client = create_client(api_key=args.api_key)

    message = stream_with_events(
        client=client,
        prompt=args.prompt,
        model=args.model,
        max_tokens=args.max_tokens,
        system=args.system,
        show_usage=not args.no_usage,
    )

    if args.summary:
        print_message_summary(message)


if __name__ == "__main__":
    main()
