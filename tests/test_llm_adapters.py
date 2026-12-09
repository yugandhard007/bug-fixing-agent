"""Check message translation for both providers with fake clients (no network)."""
import json
from types import SimpleNamespace as NS

from bugfix_agent.agent import TOOLS
from bugfix_agent.llm import AnthropicChat, OpenAIChat, ToolCall

HISTORY = [
    {"role": "user", "content": "tests fail"},
    {"role": "assistant", "text": "reading", "tool_calls": [ToolCall("c1", "read_file", {"path": "a.py"})]},
    {"role": "tool", "results": [("c1", "1 | x = 1")]},
]


class FakeOpenAI:
    def __init__(self):
        self.kwargs = None
        self.chat = NS(completions=NS(create=self.create))

    def create(self, **kw):
        self.kwargs = kw
        call = NS(id="c2", function=NS(name="run_tests", arguments="{}"))
        return NS(choices=[NS(message=NS(content=None, tool_calls=[call]))],
                  usage=NS(prompt_tokens=11, completion_tokens=3))


class FakeAnthropic:
    def __init__(self):
        self.kwargs = None
        self.messages = NS(create=self.create)

    def create(self, **kw):
        self.kwargs = kw
        return NS(content=[NS(type="text", text="running"),
                           NS(type="tool_use", id="t1", name="run_tests", input={})],
                  usage=NS(input_tokens=7, output_tokens=2))


def test_openai_roundtrip():
    fake = FakeOpenAI()
    res = OpenAIChat("m", client=fake).chat("sys", HISTORY, TOOLS)
    msgs = fake.kwargs["messages"]
    assert [m["role"] for m in msgs] == ["system", "user", "assistant", "tool"]
    assert json.loads(msgs[2]["tool_calls"][0]["function"]["arguments"]) == {"path": "a.py"}
    assert msgs[3]["tool_call_id"] == "c1"
    assert fake.kwargs["tools"][0]["type"] == "function"
    assert res.tool_calls[0].name == "run_tests" and res.input_tokens == 11


def test_anthropic_roundtrip():
    fake = FakeAnthropic()
    res = AnthropicChat("m", client=fake).chat("sys", HISTORY, TOOLS)
    msgs = fake.kwargs["messages"]
    assert fake.kwargs["system"] == "sys"
    assert [m["role"] for m in msgs] == ["user", "assistant", "user"]
    assert msgs[1]["content"][1] == {"type": "tool_use", "id": "c1", "name": "read_file", "input": {"path": "a.py"}}
    assert msgs[2]["content"][0]["tool_use_id"] == "c1"
    assert "input_schema" in fake.kwargs["tools"][0]
    assert res.text == "running" and res.tool_calls[0].id == "t1" and res.output_tokens == 2


def test_invalid_json_arguments_are_reported():
    fake = FakeOpenAI()
    fake.create = lambda **kw: NS(choices=[NS(message=NS(content="", tool_calls=[
        NS(id="x", function=NS(name="read_file", arguments="{bad"))]))], usage=None)
    fake.chat = NS(completions=NS(create=fake.create))
    res = OpenAIChat("m", client=fake).chat("s", [], TOOLS)
    assert "__invalid_json__" in res.tool_calls[0].args
