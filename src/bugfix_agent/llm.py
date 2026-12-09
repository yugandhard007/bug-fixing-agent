"""Provider-neutral chat + tool-calling interface.

The agent speaks one small message format. Adapters translate it to the
OpenAI Chat Completions and Anthropic Messages APIs, so the same loop and the
same benchmark run against either provider. `ScriptedLLM` replays a fixed list
of turns and is what the unit tests use (no network, no key).

History format
--------------
{"role": "user", "content": str}
{"role": "assistant", "text": str, "tool_calls": [ToolCall, ...]}
{"role": "tool", "results": [(call_id, content), ...]}
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from typing import Any, Protocol

DEFAULT_MODELS = {
    "openai": os.environ.get("BUGFIX_OPENAI_MODEL", "gpt-6.2-sol"),
    "anthropic": os.environ.get("BUGFIX_ANTHROPIC_MODEL", "claude-sonnet-5-5"),
}


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict[str, Any]


@dataclass
class LLMResponse:
    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)
    input_tokens: int = 0
    output_tokens: int = 0


class LLM(Protocol):
    model: str

    def chat(self, system: str, history: list[dict], tools: list[dict]) -> LLMResponse: ...


# --------------------------------------------------------------------- OpenAI
class OpenAIChat:
    def __init__(self, model: str | None = None, client: Any = None, temperature: float = 0.0):
        if client is None:
            from openai import OpenAI

            client = OpenAI()
        self.client = client
        self.model = model or DEFAULT_MODELS["openai"]
        self.temperature = temperature

    @staticmethod
    def _messages(system: str, history: list[dict]) -> list[dict]:
        msgs: list[dict] = [{"role": "system", "content": system}]
        for m in history:
            if m["role"] == "user":
                msgs.append({"role": "user", "content": m["content"]})
            elif m["role"] == "assistant":
                out: dict[str, Any] = {"role": "assistant", "content": m.get("text") or None}
                if m.get("tool_calls"):
                    out["tool_calls"] = [
                        {"id": c.id, "type": "function",
                         "function": {"name": c.name, "arguments": json.dumps(c.args)}}
                        for c in m["tool_calls"]
                    ]
                msgs.append(out)
            elif m["role"] == "tool":
                for call_id, content in m["results"]:
                    msgs.append({"role": "tool", "tool_call_id": call_id, "content": content})
        return msgs

    def chat(self, system: str, history: list[dict], tools: list[dict]) -> LLMResponse:
        resp = self.client.chat.completions.create(
            model=self.model,
            messages=self._messages(system, history),
            tools=[{"type": "function", "function": {
                "name": t["name"], "description": t["description"], "parameters": t["parameters"]}}
                for t in tools],
            temperature=self.temperature,
        )
        msg = resp.choices[0].message
        calls = []
        for c in msg.tool_calls or []:
            try:
                args = json.loads(c.function.arguments or "{}")
            except json.JSONDecodeError:
                args = {"__invalid_json__": c.function.arguments}
            calls.append(ToolCall(c.id, c.function.name, args))
        usage = getattr(resp, "usage", None)
        return LLMResponse(msg.content or "", calls,
                           getattr(usage, "prompt_tokens", 0) or 0,
                           getattr(usage, "completion_tokens", 0) or 0)


# ------------------------------------------------------------------ Anthropic
class AnthropicChat:
    def __init__(self, model: str | None = None, client: Any = None, max_tokens: int = 4096):
        if client is None:
            import anthropic

            client = anthropic.Anthropic()
        self.client = client
        self.model = model or DEFAULT_MODELS["anthropic"]
        self.max_tokens = max_tokens

    @staticmethod
    def _messages(history: list[dict]) -> list[dict]:
        msgs: list[dict] = []
        for m in history:
            if m["role"] == "user":
                msgs.append({"role": "user", "content": m["content"]})
            elif m["role"] == "assistant":
                blocks: list[dict] = []
                if m.get("text"):
                    blocks.append({"type": "text", "text": m["text"]})
                for c in m.get("tool_calls") or []:
                    blocks.append({"type": "tool_use", "id": c.id, "name": c.name, "input": c.args})
                msgs.append({"role": "assistant", "content": blocks or [{"type": "text", "text": "(no output)"}]})
            elif m["role"] == "tool":
                msgs.append({"role": "user", "content": [
                    {"type": "tool_result", "tool_use_id": cid, "content": content}
                    for cid, content in m["results"]]})
        return msgs

    def chat(self, system: str, history: list[dict], tools: list[dict]) -> LLMResponse:
        resp = self.client.messages.create(
            model=self.model,
            system=system,
            max_tokens=self.max_tokens,
            messages=self._messages(history),
            tools=[{"name": t["name"], "description": t["description"], "input_schema": t["parameters"]}
                   for t in tools],
        )
        text, calls = [], []
        for block in resp.content:
            if block.type == "text":
                text.append(block.text)
            elif block.type == "tool_use":
                calls.append(ToolCall(block.id, block.name, dict(block.input)))
        return LLMResponse("\n".join(text), calls, resp.usage.input_tokens, resp.usage.output_tokens)


# ------------------------------------------------------------------- Scripted
class ScriptedLLM:
    """Replays pre-written turns. Each turn is a list of (tool_name, args) pairs."""

    def __init__(self, turns: list[list[tuple[str, dict]]], model: str = "scripted"):
        self.turns = list(turns)
        self.model = model
        self.calls = 0

    def chat(self, system: str, history: list[dict], tools: list[dict]) -> LLMResponse:
        self.calls += 1
        if not self.turns:
            return LLMResponse(text="I have nothing more to try.")
        turn = self.turns.pop(0)
        return LLMResponse(
            tool_calls=[ToolCall(f"call_{self.calls}_{i}", name, args) for i, (name, args) in enumerate(turn)],
            input_tokens=100, output_tokens=20,
        )


def make_llm(provider: str, model: str | None = None) -> LLM:
    provider = provider.lower()
    if provider == "openai":
        return OpenAIChat(model)
    if provider == "anthropic":
        return AnthropicChat(model)
    raise ValueError(f"unknown provider '{provider}' (use openai or anthropic)")
