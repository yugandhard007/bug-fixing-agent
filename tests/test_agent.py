from bugfix_agent.agent import BugFixAgent
from bugfix_agent.llm import LLMResponse, ScriptedLLM
from bugfix_agent.workspace import Workspace
from conftest import TEST_CMD

FIX = ("edit_file", {"path": "calc/ops.py", "old": "return a - b", "new": "return a + b"})


def run(project, turns, **kw):
    ws = Workspace(project, TEST_CMD)
    try:
        llm = ScriptedLLM(turns)
        return BugFixAgent(llm, **kw).fix(ws), llm
    finally:
        ws.cleanup()


def test_fixes_and_verifies(buggy_project):
    res, _ = run(buggy_project, [[("read_file", {"path": "calc/ops.py"})], [FIX],
                                 [("run_tests", {})], [("finish", {"summary": "add used minus"})]])
    assert res.status == "fixed" and res.fixed
    assert res.changed_files == ["calc/ops.py"] and res.edits == 1
    assert res.summary == "add used minus"
    assert [s.tool for s in res.trajectory] == ["read_file", "edit_file", "run_tests", "finish"]


def test_finish_is_rejected_when_tests_fail(buggy_project):
    res, _ = run(buggy_project, [[("finish", {"summary": "done"})], [FIX], [("finish", {"summary": "real fix"})]])
    assert res.fixed
    assert res.trajectory[0].ok is False and "Rejected" in res.trajectory[0].result


def test_editing_tests_does_not_count(buggy_project):
    cheat = ("edit_file", {"path": "tests/test_ops.py", "old": "== 5", "new": "== -1"})
    res, _ = run(buggy_project, [[cheat], [("finish", {"summary": "x"})]], max_steps=2)
    assert not res.fixed and res.status == "budget_exhausted"
    assert "read-only" in res.trajectory[0].result and res.changed_files == []


def test_step_budget(buggy_project):
    res, llm = run(buggy_project, [[("list_files", {})]] * 10, max_steps=3)
    assert res.status == "budget_exhausted" and res.steps == 3 and llm.calls == 3


def test_text_only_reply_gets_a_nudge(buggy_project):
    class Chatty(ScriptedLLM):
        def chat(self, system, history, tools):
            if self.calls == 0:
                self.calls += 1
                return LLMResponse(text="I think it is the add function.")
            return super().chat(system, history, tools)
    ws = Workspace(buggy_project, TEST_CMD)
    try:
        res = BugFixAgent(Chatty([[FIX], [("finish", {"summary": "ok"})]])).fix(ws)
    finally:
        ws.cleanup()
    assert res.fixed and res.llm_calls == 3


def test_already_passing(buggy_project):
    (buggy_project / "calc/ops.py").write_text("def add(a, b):\n    return a + b\n\ndef mul(a, b):\n    return a * b\n")
    res, llm = run(buggy_project, [])
    assert res.status == "already_passing" and llm.calls == 0


def test_brief_contains_localisation_and_issue(buggy_project):
    seen = {}
    class Spy(ScriptedLLM):
        def chat(self, system, history, tools):
            seen.setdefault("brief", history[0]["content"])
            return super().chat(system, history, tools)
    ws = Workspace(buggy_project, TEST_CMD)
    try:
        BugFixAgent(Spy([[FIX], [("finish", {"summary": "ok"})]])).fix(ws, issue="2 + 3 gives -1")
    finally:
        ws.cleanup()
    assert "- calc/ops.py" in seen["brief"]
    assert "Bug report from a user: 2 + 3 gives -1" in seen["brief"]
    assert "tests/test_ops.py::test_add" in seen["brief"]
