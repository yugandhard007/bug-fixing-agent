"""Benchmark integrity: every task is broken as shipped and solvable by its reference fix."""
import pytest

from bugfix_agent.bench import SUITES, TEST_CMD, load_tasks, run_task, score
from bugfix_agent.workspace import Workspace

CORE = load_tasks(SUITES["core"][0])
HARD = load_tasks(SUITES["hard"][0])
ALL = CORE + HARD


def test_task_counts_and_metadata():
    assert len(CORE) == 20 and len(HARD) == 12
    for t in ALL:
        assert t["difficulty"] in {"easy", "medium", "hard"}
        assert t["issue"] and t["reference_fix"]
        if t.get("mode") == "issue_only":
            assert t.get("reference_repro"), t["id"]


@pytest.mark.parametrize("meta", ALL, ids=[t["id"] for t in ALL])
def test_buggy_version_is_broken(meta):
    ws = Workspace(meta["dir"] / "repo", TEST_CMD)
    try:
        visible, hidden, _ = score(ws, meta)
        if meta.get("mode") == "issue_only":
            assert visible, "issue-only tasks start with a passing suite"
        else:
            assert not visible
        assert not hidden
    finally:
        ws.cleanup()


@pytest.mark.parametrize("meta", ALL, ids=[t["id"] for t in ALL])
def test_reference_fix_solves_task(meta):
    r = run_task(meta, "oracle", None, max_steps=10, localize=True, with_issue=False, verbose=False)
    assert r.solved, r
    if meta.get("mode") == "issue_only":
        assert r.repro_tests, "reference repro test must be accepted"
