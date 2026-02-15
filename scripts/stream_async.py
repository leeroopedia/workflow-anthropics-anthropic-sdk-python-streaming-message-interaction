#!/usr/bin/env python3
"""
Asynchronous streaming with the Anthropic Python SDK.

Demonstrates non-blocking streaming using AsyncAnthropic, suitable for
async applications (web servers, chatbots, GUI event loops).

Usage:
    python scripts/stream_async.py "Your prompt here"
    python scripts/stream_async.py --events "Explain how SSE works"
    python scripts/stream_async.py --model claude-sonnet-4-20250514 "Tell me a joke"
    python scripts/stream_async.py --help
"""

import argparse
import asyncio
import logging
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import create_async_client
from src.streaming.async_stream import async_stream_text, async_stream_with_events
from src.utils.display import print_message_summary

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger(__name__)


async def run(args: argparse.Namespace) -> None:
    client = create_async_client(api_key=args.api_key)

    if args.events:
        message = await async_stream_with_events(
            client=client,
            prompt=args.prompt,
            model=args.model,
            max_tokens=args.max_tokens,
            system=args.system,
            show_usage=not args.no_usage,
        )
    else:
        message = await async_stream_text(
            client=client,
            prompt=args.prompt,
            model=args.model,
            max_tokens=args.max_tokens,
            system=args.system,
            show_usage=not args.no_usage,
        )

    if args.summary:
        print_message_summary(message)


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
        "--events",
        action="store_true",
        help="Show full event details instead of text-only output",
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

    asyncio.run(run(args))


if __name__ == "__main__":
    main()
