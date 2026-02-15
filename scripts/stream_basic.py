#!/usr/bin/env python3
"""
Basic text streaming with the Anthropic Python SDK.

Streams Claude's response to a prompt, printing text as it arrives.
Uses the simple text_stream iterator for minimal-complexity streaming.

Usage:
    python scripts/stream_basic.py "Your prompt here"
    python scripts/stream_basic.py --model claude-sonnet-4-20250514 "Explain quantum computing"
    python scripts/stream_basic.py --system "You are a poet" "Write about the sea"
    python scripts/stream_basic.py --help
"""

import argparse
import logging
import sys
from pathlib import Path

# Allow imports from project root
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.client import create_client
from src.streaming.basic import stream_text, stream_text_simple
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
        "--simple",
        action="store_true",
        help="Use the simplified text_stream mode (no final message summary)",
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

    if args.simple:
        logger.info("Using simple text_stream mode")
        stream_text_simple(
            client=client,
            prompt=args.prompt,
            model=args.model,
            max_tokens=args.max_tokens,
            system=args.system,
        )
    else:
        message = stream_text(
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
