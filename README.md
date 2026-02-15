# Streaming Message Interaction with Claude

> Stream Claude's responses in real-time using Server-Sent Events (SSE) via the Anthropic Python SDK.

## Overview

### What is this?

This project demonstrates how to receive Claude's responses incrementally as they are generated, rather than waiting for the complete response. Instead of a single blocking API call that returns the full text at once, streaming delivers tokens as they're produced, enabling real-time display and processing.

### Why use this?

Without streaming, users must wait for the entire response to be generated before seeing anything. For long responses, this creates a noticeable delay with no feedback. Streaming solves this by delivering content token-by-token, providing immediate visual feedback and enabling applications to process partial results as they arrive.

### When to use this?

Use streaming when building any application where perceived latency matters:

**Example use cases:**
- Interactive chatbots and conversational UIs
- CLI tools that display responses as they're typed
- IDE integrations and code assistants
- Web applications with real-time response rendering
- Applications that need to process partial results (e.g., streaming JSON for tool use)

---

## Quick Start

### Prerequisites

- Python 3.10+
- An [Anthropic API key](https://console.anthropic.com/)

### Installation

```bash
git clone https://github.com/leeroopedia/workflow-anthropics-anthropic-sdk-python-streaming-message-interaction.git
cd workflow-anthropics-anthropic-sdk-python-streaming-message-interaction
pip install -r requirements.txt
```

### Set your API key

```bash
export ANTHROPIC_API_KEY="your-api-key-here"
```

### Basic Usage

```bash
# Simple text streaming (prints tokens as they arrive)
python scripts/stream_basic.py "Explain how streaming APIs work"

# Full event-based streaming (shows all event types)
python scripts/stream_events.py "Tell me a story about a robot"

# Async streaming
python scripts/stream_async.py "What is server-sent events?"

# Interactive multi-turn conversation
python examples/multi_turn_stream.py
```

---

## Project Structure

```
workflow-anthropics-anthropic-sdk-python-streaming-message-interaction/
├── README.md
├── requirements.txt
├── .gitignore
├── config/
│   └── default.yaml              # Default model and streaming settings
├── src/
│   ├── __init__.py
│   ├── client/
│   │   ├── __init__.py
│   │   └── factory.py            # Sync and async client initialization
│   ├── streaming/
│   │   ├── __init__.py
│   │   ├── basic.py              # Simple text streaming (text_stream)
│   │   ├── events.py             # Full event-based streaming
│   │   └── async_stream.py       # Async streaming patterns
│   └── utils/
│       ├── __init__.py
│       └── display.py            # Message summary formatting
├── scripts/
│   ├── stream_basic.py           # Entry point: basic text streaming
│   ├── stream_events.py          # Entry point: event-based streaming
│   └── stream_async.py           # Entry point: async streaming
└── examples/
    └── multi_turn_stream.py      # Multi-turn conversation with streaming
```

**Why this structure?** The workflow is an API client/inference pattern, so the code is organized by concern: `client/` handles connection setup, `streaming/` contains the core streaming logic split by complexity level (basic text vs. full events vs. async), and `scripts/` provides CLI entry points. This separation makes it straightforward to import individual components into your own application.

---

## Configuration

Configuration defaults are in `config/default.yaml`. All settings can be overridden via CLI flags.

### Key Parameters

| Parameter | CLI Flag | Description | Default |
|-----------|----------|-------------|---------|
| `model` | `--model` | Claude model identifier | `claude-sonnet-4-20250514` |
| `max_tokens` | `--max-tokens` | Maximum tokens to generate | `1024` |
| `system` | `--system` | System prompt | (none) |
| `api_key` | `--api-key` | API key (or set `ANTHROPIC_API_KEY` env var) | env var |

---

## Detailed Usage

### Step-by-Step Workflow

The streaming workflow follows five steps:

#### 1. Client Initialization

Create an Anthropic client (sync or async). The client reads `ANTHROPIC_API_KEY` from the environment by default.

```python
from src.client import create_client, create_async_client

client = create_client()           # Synchronous
async_client = create_async_client()  # Asynchronous
```

#### 2. Stream Context Manager Setup

Open a streaming connection using `client.messages.stream()` as a context manager. This accepts the same parameters as `messages.create()` but returns a stream instead of a complete message.

```python
with client.messages.stream(
    model="claude-sonnet-4-20250514",
    max_tokens=1024,
    messages=[{"role": "user", "content": "Hello!"}],
) as stream:
    # Process events inside the context...
```

The context manager ensures the HTTP connection is properly closed when done.

#### 3. Event Iteration

Iterate over the stream to receive events as they arrive. Each event is a typed object indicating what content was delivered.

```python
# Simple: text_stream yields only text deltas
for text in stream.text_stream:
    print(text, end="", flush=True)

# Full: iterate all event types
for event in stream:
    if event.type == "text":
        print(event.text, end="", flush=True)
```

#### 4. Real-time Content Processing

Handle different event types based on your application needs:

| Event Type | Description | Key Attributes |
|------------|-------------|----------------|
| `text` | Text delta | `.text` (delta), `.snapshot` (accumulated) |
| `thinking` | Thinking delta (extended thinking) | `.thinking` (delta), `.snapshot` (accumulated) |
| `input_json` | Tool input JSON delta | `.partial_json` (delta), `.snapshot` (parsed object) |
| `content_block_start` | New content block begins | `.content_block` |
| `content_block_stop` | Content block complete | `.content_block` |
| `message_start` | Message begins | (message metadata) |
| `message_delta` | Message-level update | `.delta.stop_reason` |
| `message_stop` | Stream complete | `.message` (final accumulated message) |

#### 5. Final Message Retrieval

After consuming the stream, retrieve the complete accumulated message:

```python
final_message = stream.get_final_message()
print(f"Total tokens: {final_message.usage.output_tokens}")

# Or just get concatenated text:
final_text = stream.get_final_text()
```

### Advanced Options

```bash
# Use a specific model
python scripts/stream_basic.py --model claude-sonnet-4-20250514 "Hello"

# Set a system prompt
python scripts/stream_basic.py --system "Respond in haiku form" "Describe the ocean"

# Use simplified text_stream mode (no usage stats)
python scripts/stream_basic.py --simple "Tell me a fact"

# Show detailed message summary
python scripts/stream_basic.py --summary "Explain recursion"

# Async with full event details
python scripts/stream_async.py --events "What is SSE?"
```

### Using as a Library

Import the streaming functions directly in your own code:

```python
from src.client import create_client
from src.streaming import stream_text, stream_with_events

client = create_client()

# Returns the final Message object
message = stream_text(client, "Your prompt here", show_usage=False)
```

---

## Async Usage

For async applications (web servers, GUI frameworks):

```python
import asyncio
from src.client import create_async_client
from src.streaming import async_stream_text

async def main():
    client = create_async_client()
    message = await async_stream_text(client, "Hello from async!")

asyncio.run(main())
```

---

## References

- [Anthropic Python SDK](https://github.com/anthropics/anthropic-sdk-python)
- [Anthropic API Documentation](https://docs.anthropic.com)
- [Streaming Messages API](https://docs.anthropic.com/en/api/messages-streaming)

---

## License

MIT
