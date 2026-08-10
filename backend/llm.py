"""LLM client.

Two backends behind one streaming interface:
- MockLLM streams a grounded answer token by token with no API key. It
  lets the real-time streaming and the full request path be demonstrated
  offline. It is not a language model; it stitches an answer from the
  retrieved context so you can see streaming and citations work.
- AnthropicLLM streams real tokens from the Claude API when
  ANTHROPIC_API_KEY is set.

The app picks the backend automatically based on whether a key exists,
so the same code runs in both modes.
"""

from __future__ import annotations

import os
from typing import AsyncIterator

SYSTEM_PROMPT = (
    "You answer using only the provided sources. Cite the source id in "
    "brackets. If the sources do not contain the answer, say so plainly."
)


class MockLLM:
    """Streams a deterministic, grounded answer for offline demos."""

    async def stream(self, query: str, context: str) -> AsyncIterator[str]:
        import asyncio

        top_source = "unknown"
        for line in context.splitlines():
            if line.startswith("[source:"):
                top_source = line.split("[source:")[1].strip(" ]")
                break

        answer = (
            f"Based on the retrieved sources, here is what applies to your "
            f"question: \"{query}\". The most relevant source is [{top_source}]. "
            f"This is a mock answer that proves streaming and retrieval work "
            f"end to end. Set ANTHROPIC_API_KEY to stream real model output."
        )
        for word in answer.split(" "):
            yield word + " "
            await asyncio.sleep(0.02)  # simulate token pacing


class AnthropicLLM:
    """Streams real tokens from the Claude API."""

    def __init__(self, model: str = "claude-sonnet-4-6"):
        self.model = model
        self.api_key = os.environ["ANTHROPIC_API_KEY"]

    async def stream(self, query: str, context: str) -> AsyncIterator[str]:
        import httpx

        payload = {
            "model": self.model,
            "max_tokens": 1024,
            "system": SYSTEM_PROMPT,
            "stream": True,
            "messages": [
                {
                    "role": "user",
                    "content": f"SOURCES:\n{context}\n\nQUESTION: {query}",
                }
            ],
        }
        headers = {
            "x-api-key": self.api_key,
            "anthropic-version": "2023-06-01",
            "content-type": "application/json",
        }
        async with httpx.AsyncClient(timeout=60) as client:
            async with client.stream(
                "POST", "https://api.anthropic.com/v1/messages", json=payload, headers=headers
            ) as resp:
                async for line in resp.aiter_lines():
                    if not line.startswith("data: "):
                        continue
                    import json

                    try:
                        event = json.loads(line[len("data: "):])
                    except json.JSONDecodeError:
                        continue
                    if event.get("type") == "content_block_delta":
                        text = event.get("delta", {}).get("text", "")
                        if text:
                            yield text


def get_llm():
    """Return the real client if a key is set, otherwise the mock."""
    if os.environ.get("ANTHROPIC_API_KEY"):
        return AnthropicLLM()
    return MockLLM()
