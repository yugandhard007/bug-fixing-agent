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


def _passing(project):
    (project / "calc/ops.py").write_text("def add(a, b):\n    if a == 7:\n        return 0\n    return a + b\n\ndef mul(a, b):\n    return a * b\n")
    return project


REPRO = ("create_file", {"path": "tests/test_repro.py",
                         "content": "from calc.ops import add\n\ndef test_seven():\n    assert add(7, 1) == 8\n"})
REPRO_FIX = ("edit_file", {"path": "calc/ops.py", "old": "    if a == 7:\n        return 0\n", "new": ""})


def test_reproduce_then_fix(buggy_project):
    p = _passing(buggy_project)
    res, _ = run(p, [[REPRO], [REPRO_FIX], [("finish", {"summary": "removed special case"})]])
    assert res.status == "already_passing"  # no issue given -> nothing to do
    ws = Workspace(p, TEST_CMD)
    try:
        res = BugFixAgent(ScriptedLLM([[REPRO], [REPRO_FIX], [("finish", {"summary": "ok"})]])).fix(ws, issue="add(7, 1) returns 0")
    finally:
        ws.cleanup()
    assert res.fixed and res.mode == "reproduce_then_fix" and res.repro_tests == ["tests/test_repro.py"]


def test_repro_rejected_without_new_test_or_if_it_passes_on_original(buggy_project):
    p = _passing(buggy_project)
    useless = ("create_file", {"path": "tests/test_repro.py",
                               "content": "from calc.ops import add\n\ndef test_ok():\n    assert add(1, 1) == 2\n"})
    importerr = ("create_file", {"path": "tests/test_repro2.py",
                                 "content": "from calc.ops import twice\n\ndef test_x():\n    assert twice(2) == 4\n"})
    add_twice = ("edit_file", {"path": "calc/ops.py", "old": "def mul(a, b):", "new": "def twice(x):\n    return 2 * x\n\n\ndef mul(a, b):"})
    ws = Workspace(p, TEST_CMD)
    try:
        res = BugFixAgent(ScriptedLLM([[REPRO_FIX], [("finish", {"summary": "a"})], [useless], [("finish", {"summary": "b"})]]),
                          max_steps=4).fix(ws, issue="add(7, 1) returns 0")
    finally:
        ws.cleanup()
    assert not res.fixed
    rejections = [s.result for s in res.trajectory if s.tool == "finish"]
    assert "add a new test file" in rejections[0] and "also passes on the ORIGINAL" in rejections[1]
    ws = Workspace(p, TEST_CMD)
    try:
        res = BugFixAgent(ScriptedLLM([[importerr, add_twice], [("finish", {"summary": "c"})]]), max_steps=3).fix(ws, issue="x")
    finally:
        ws.cleanup()
    assert "errors out instead of failing" in res.trajectory[-1].result
