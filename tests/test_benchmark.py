"""Benchmark integrity: every task is broken as shipped and solvable by its reference fix."""
import pytest

from bugfix_agent.bench import DEFAULT_TASKS, TEST_CMD, load_tasks, run_task, score
from bugfix_agent.workspace import Workspace

TASKS = load_tasks(DEFAULT_TASKS)


def test_task_count_and_metadata():
    assert len(TASKS) == 20
    for t in TASKS:
        assert t["difficulty"] in {"easy", "medium", "hard"}
        assert t["issue"] and t["reference_fix"]


@pytest.mark.parametrize("meta", TASKS, ids=[t["id"] for t in TASKS])
def test_buggy_version_fails(meta):
    ws = Workspace(meta["dir"] / "repo", TEST_CMD)
    try:
        visible, hidden, _ = score(ws, meta)
        assert not visible and not hidden
    finally:
        ws.cleanup()


@pytest.mark.parametrize("meta", TASKS, ids=[t["id"] for t in TASKS])
def test_reference_fix_solves_task(meta):
    r = run_task(meta, "oracle", None, max_steps=10, localize=True, with_issue=False, verbose=False)
    assert r.solved, r
