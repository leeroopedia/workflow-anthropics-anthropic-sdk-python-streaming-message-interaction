"""
Client factory for creating Anthropic API clients.

Handles initialization of both synchronous and asynchronous clients
with configurable timeouts, retries, and API keys.
"""

import logging
from typing import Optional

from anthropic import Anthropic, AsyncAnthropic

logger = logging.getLogger(__name__)


def create_client(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    max_retries: int = 2,
    timeout: Optional[float] = None,
) -> Anthropic:
    """Create a synchronous Anthropic client.

    Args:
        api_key: API key. If None, reads from ANTHROPIC_API_KEY env var.
        base_url: Override API base URL.
        max_retries: Maximum number of retries for failed requests.
        timeout: Request timeout in seconds.

    Returns:
        Configured Anthropic client instance.

    Raises:
        anthropic.AuthenticationError: If no valid API key is found.
    """
    kwargs: dict = {"max_retries": max_retries}
    if api_key is not None:
        kwargs["api_key"] = api_key
    if base_url is not None:
        kwargs["base_url"] = base_url
    if timeout is not None:
        kwargs["timeout"] = timeout

    client = Anthropic(**kwargs)
    logger.info("Synchronous Anthropic client initialized")
    return client


def create_async_client(
    api_key: Optional[str] = None,
    base_url: Optional[str] = None,
    max_retries: int = 2,
    timeout: Optional[float] = None,
) -> AsyncAnthropic:
    """Create an asynchronous Anthropic client.

    Args:
        api_key: API key. If None, reads from ANTHROPIC_API_KEY env var.
        base_url: Override API base URL.
        max_retries: Maximum number of retries for failed requests.
        timeout: Request timeout in seconds.

    Returns:
        Configured AsyncAnthropic client instance.

    Raises:
        anthropic.AuthenticationError: If no valid API key is found.
    """
    kwargs: dict = {"max_retries": max_retries}
    if api_key is not None:
        kwargs["api_key"] = api_key
    if base_url is not None:
        kwargs["base_url"] = base_url
    if timeout is not None:
        kwargs["timeout"] = timeout

    client = AsyncAnthropic(**kwargs)
    logger.info("Asynchronous Anthropic client initialized")
    return client
