"""A fake Anthropic client so tests never call the real API (no key, no cost)."""

from __future__ import annotations

from types import SimpleNamespace


def tool_response(sql: str, reasoning: str = "test") -> SimpleNamespace:
    block = SimpleNamespace(type="tool_use", name="submit_sql", input={"sql": sql, "reasoning": reasoning})
    return SimpleNamespace(content=[block])


def text_response(text: str) -> SimpleNamespace:
    return SimpleNamespace(content=[SimpleNamespace(type="text", text=text)])


class FakeClient:
    """Returns queued responses in order and records every request."""

    def __init__(self, *responses: SimpleNamespace) -> None:
        self.responses = list(responses)
        self.requests: list[dict] = []
        self.messages = self

    def create(self, **kwargs) -> SimpleNamespace:
        self.requests.append(kwargs)
        return self.responses.pop(0)
