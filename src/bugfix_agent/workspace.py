"""Sandboxed workspace: a throw-away copy of the target project.

The agent never touches the original directory. It works on a copy, and the
result is a unified diff that can be reviewed and applied afterwards.
"""

from __future__ import annotations

import difflib
import fnmatch
import os
import re
import shutil
import subprocess
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

IGNORED_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "venv", "node_modules", ".mypy_cache"}
DEFAULT_PROTECTED = ("tests/*", "test_*.py", "*_test.py", "conftest.py", "*/tests/*", "*/test_*.py", "*/conftest.py")
MAX_READ_BYTES = 200_000
MAX_CREATE_BYTES = 100_000


class WorkspaceError(Exception):
    """Raised for any refused or invalid tool action. The message goes back to the model."""


@dataclass
class TestRun:
    passed: bool
    exit_code: int
    output: str
    timed_out: bool = False


@dataclass
class Workspace:
    source: Path
    test_cmd: str
    protected: tuple[str, ...] = DEFAULT_PROTECTED
    test_timeout: int = 60
    root: Path = field(init=False)
    edits: int = field(default=0, init=False)

    def __post_init__(self) -> None:
        self.source = Path(self.source).resolve()
        if not self.source.is_dir():
            raise FileNotFoundError(f"project directory not found: {self.source}")
        self._tmp = tempfile.mkdtemp(prefix="bugfix-")
        # Resolve symlinks (macOS: /var -> /private/var) so the containment check in resolve() compares like with like.
        self.root = (Path(self._tmp) / "project").resolve()
        shutil.copytree(self.source, self.root, ignore=shutil.ignore_patterns(*IGNORED_DIRS))
        self._original = {p: self._read_text(self.root / p) for p in self.files()}

    # ------------------------------------------------------------------ paths
    def resolve(self, rel: str) -> Path:
        """Resolve a model-supplied path, refusing anything outside the workspace."""
        rel = (rel or ".").strip()
        target = (self.root / rel).resolve()
        if target != self.root and self.root not in target.parents:
            raise WorkspaceError(f"path '{rel}' is outside the project")
        return target

    def rel(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()

    def is_protected(self, rel: str) -> bool:
        """Existing test files are read-only. Tests the agent creates itself are not."""
        return rel in self._original and any(fnmatch.fnmatch(rel, pat) for pat in self.protected)

    def is_test_path(self, rel: str) -> bool:
        return any(fnmatch.fnmatch(rel, pat) for pat in self.protected)

    def created_files(self) -> list[str]:
        return [p for p in self.files() if p not in self._original]

    def created_tests(self) -> list[str]:
        return [p for p in self.created_files() if self.is_test_path(p)]

    def files(self) -> list[str]:
        out = []
        for dirpath, dirnames, filenames in os.walk(self.root):
            dirnames[:] = sorted(d for d in dirnames if d not in IGNORED_DIRS)
            for name in sorted(filenames):
                out.append(self.rel(Path(dirpath) / name))
        return out

    @staticmethod
    def _read_text(path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            return ""

    # ------------------------------------------------------------------ tools
    def list_files(self, path: str = ".") -> str:
        base = self.resolve(path)
        if not base.exists():
            raise WorkspaceError(f"'{path}' does not exist")
        prefix = "" if base == self.root else self.rel(base) + "/"
        hits = [f for f in self.files() if f.startswith(prefix)]
        lines = [f + ("  [read-only]" if self.is_protected(f) else "") for f in hits]
        return "\n".join(lines) or "(empty)"

    def read_file(self, path: str, start_line: int = 1, end_line: int | None = None) -> str:
        target = self.resolve(path)
        if not target.is_file():
            raise WorkspaceError(f"'{path}' is not a file")
        if target.stat().st_size > MAX_READ_BYTES:
            raise WorkspaceError(f"'{path}' is too large to read")
        lines = self._read_text(target).splitlines()
        start = max(1, int(start_line or 1))
        end = min(len(lines), int(end_line) if end_line else len(lines))
        width = len(str(end))
        body = "\n".join(f"{i:>{width}} | {lines[i - 1]}" for i in range(start, end + 1))
        return f"{path} (lines {start}-{end} of {len(lines)})\n{body}"

    def search_code(self, pattern: str, glob: str = "*.py", max_hits: int = 50) -> str:
        try:
            rx = re.compile(pattern)
        except re.error as exc:
            raise WorkspaceError(f"invalid regex: {exc}") from exc
        hits = []
        for rel in self.files():
            if not fnmatch.fnmatch(Path(rel).name, glob):
                continue
            for n, line in enumerate(self._read_text(self.root / rel).splitlines(), 1):
                if rx.search(line):
                    hits.append(f"{rel}:{n}: {line.strip()}")
                    if len(hits) >= max_hits:
                        return "\n".join(hits) + f"\n... (stopped at {max_hits} hits)"
        return "\n".join(hits) or "no matches"

    def edit_file(self, path: str, old: str, new: str) -> str:
        """Replace one exact, unique snippet. Small targeted edits keep diffs reviewable."""
        target = self.resolve(path)
        rel = self.rel(target)
        if self.is_protected(rel):
            raise WorkspaceError(f"'{rel}' is a test file and is read-only: fix the code, not the tests")
        if not target.is_file():
            raise WorkspaceError(f"'{path}' is not a file")
        text = self._read_text(target)
        count = text.count(old) if old else 0
        if count == 0:
            raise WorkspaceError("old text not found; read the file again and copy the exact lines")
        if count > 1:
            raise WorkspaceError(f"old text appears {count} times; include more surrounding lines")
        target.write_text(text.replace(old, new, 1), encoding="utf-8")
        self.edits += 1
        return f"edited {rel} (edit #{self.edits})"

    def create_file(self, path: str, content: str) -> str:
        """Create a new file (for example a reproducing test). Existing files cannot be overwritten."""
        target = self.resolve(path)
        rel = self.rel(target)
        if target.exists():
            raise WorkspaceError(f"'{rel}' already exists; use edit_file to change it")
        if len(content.encode("utf-8")) > MAX_CREATE_BYTES:
            raise WorkspaceError("file too large")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        self.edits += 1
        return f"created {rel}"

    def run_on_original(self, files: list[str]) -> TestRun:
        """Run the test command on a fresh copy of the ORIGINAL project plus the given new files.

        Used to check that a reproducing test really fails before the fix.
        """
        with tempfile.TemporaryDirectory(prefix="bugfix-orig-") as tmp:
            root = Path(tmp).resolve() / "project"
            shutil.copytree(self.source, root, ignore=shutil.ignore_patterns(*IGNORED_DIRS))
            for rel in files:
                (root / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(self.root / rel, root / rel)
            return self._run(root)

    def run_tests(self) -> TestRun:
        return self._run(self.root)

    def _run(self, cwd: Path) -> TestRun:
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1"}
        try:
            proc = subprocess.run(
                self.test_cmd, shell=True, cwd=cwd, env=env,
                capture_output=True, text=True, timeout=self.test_timeout,
            )
        except subprocess.TimeoutExpired as exc:
            out = (exc.stdout or "") if isinstance(exc.stdout, str) else ""
            return TestRun(False, -1, out + f"\n[timed out after {self.test_timeout}s]", timed_out=True)
        output = (proc.stdout or "") + (proc.stderr or "")
        return TestRun(proc.returncode == 0, proc.returncode, output)

    # ----------------------------------------------------------------- result
    def changed_files(self) -> list[str]:
        return [p for p in self.files() if self._read_text(self.root / p) != self._original.get(p)]

    def diff(self) -> str:
        chunks = []
        for rel in self.changed_files():
            before = self._original.get(rel, "").splitlines(keepends=True)
            after = self._read_text(self.root / rel).splitlines(keepends=True)
            chunks.extend(difflib.unified_diff(before, after, f"a/{rel}", f"b/{rel}"))
        return "".join(chunks)

    def apply_to_source(self) -> list[str]:
        changed = self.changed_files()
        for rel in changed:
            (self.source / rel).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(self.root / rel, self.source / rel)
        return changed

    def cleanup(self) -> None:
        shutil.rmtree(self._tmp, ignore_errors=True)
