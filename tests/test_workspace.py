import pytest

from bugfix_agent.workspace import Workspace, WorkspaceError
from conftest import TEST_CMD


@pytest.fixture
def ws(buggy_project):
    w = Workspace(buggy_project, TEST_CMD)
    yield w
    w.cleanup()


def test_works_on_a_copy(ws, buggy_project):
    ws.edit_file("calc/ops.py", "return a - b", "return a + b")
    assert "a - b" in (buggy_project / "calc/ops.py").read_text()
    assert ws.changed_files() == ["calc/ops.py"]
    assert "-    return a - b" in ws.diff() and "+    return a + b" in ws.diff()


def test_apply_to_source(ws, buggy_project):
    ws.edit_file("calc/ops.py", "return a - b", "return a + b")
    assert ws.apply_to_source() == ["calc/ops.py"]
    assert "a + b" in (buggy_project / "calc/ops.py").read_text()


@pytest.mark.parametrize("path", ["../outside.py", "/etc/passwd", "calc/../../x"])
def test_refuses_paths_outside_project(ws, path):
    with pytest.raises(WorkspaceError, match="outside"):
        ws.read_file(path)


def test_tests_are_read_only(ws):
    with pytest.raises(WorkspaceError, match="read-only"):
        ws.edit_file("tests/test_ops.py", "== 5", "== -1")
    assert "[read-only]" in ws.list_files()


def test_edit_needs_exact_unique_match(ws):
    with pytest.raises(WorkspaceError, match="not found"):
        ws.edit_file("calc/ops.py", "return a-b", "x")
    with pytest.raises(WorkspaceError, match="2 times"):
        ws.edit_file("calc/ops.py", "    return a", "x")


def test_read_and_search(ws):
    out = ws.read_file("calc/ops.py", 1, 2)
    assert "1 | def add(a, b):" in out and "lines 1-2 of" in out
    assert "calc/ops.py:2:" in ws.search_code(r"a - b")
    with pytest.raises(WorkspaceError):
        ws.search_code("(")


def test_run_tests_before_and_after(ws):
    assert not ws.run_tests().passed
    ws.edit_file("calc/ops.py", "return a - b", "return a + b")
    assert ws.run_tests().passed


def test_test_timeout(buggy_project):
    w = Workspace(buggy_project, "python -c 'import time; time.sleep(5)'", test_timeout=1)
    try:
        run = w.run_tests()
        assert run.timed_out and not run.passed
    finally:
        w.cleanup()


def test_works_when_temp_dir_is_a_symlink(buggy_project, tmp_path_factory, monkeypatch):
    """macOS puts temp dirs under /var, a symlink to /private/var."""
    base = tmp_path_factory.mktemp("symlinked")  # outside the project being copied
    real = base / "real_tmp"
    real.mkdir()
    link = base / "link_tmp"
    link.symlink_to(real, target_is_directory=True)
    monkeypatch.setattr("tempfile.tempdir", str(link))
    w = Workspace(buggy_project, TEST_CMD)
    try:
        assert "def add" in w.read_file("calc/ops.py")
        w.edit_file("calc/ops.py", "return a - b", "return a + b")
        with pytest.raises(WorkspaceError, match="outside"):
            w.read_file("../../outside.py")
    finally:
        w.cleanup()


def test_create_file_and_new_tests_are_editable(ws):
    assert ws.create_file("tests/test_new.py", "def test_x():\n    assert True\n").startswith("created")
    assert ws.created_tests() == ["tests/test_new.py"]
    assert not ws.is_protected("tests/test_new.py") and ws.is_protected("tests/test_ops.py")
    ws.edit_file("tests/test_new.py", "assert True", "assert 1 == 1")
    with pytest.raises(WorkspaceError, match="already exists"):
        ws.create_file("calc/ops.py", "x = 1\n")
    with pytest.raises(WorkspaceError, match="outside"):
        ws.create_file("../evil.py", "")


def test_run_on_original_uses_unfixed_code(ws):
    ws.edit_file("calc/ops.py", "return a - b", "return a + b")
    ws.create_file("tests/test_repro.py", "from calc.ops import add\n\ndef test_r():\n    assert add(1, 1) == 2\n")
    assert ws.run_tests().passed
    assert not ws.run_on_original(["tests/test_repro.py"]).passed
