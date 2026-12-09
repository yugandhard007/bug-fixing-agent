"""Cheap fault localisation from test output.

Before the model reads any code, we parse the failing test run and rank the
non-test source files that appear in tracebacks. This gives the model a short
list of suspects instead of the whole tree, which cuts steps and tokens.
"""

from __future__ import annotations

import re
from collections import Counter

# pytest long and short traceback styles, plus plain Python tracebacks
_FRAME_PATTERNS = (
    re.compile(r'File "(?P<path>[^"]+\.py)", line (?P<line>\d+)'),
    re.compile(r"^(?P<path>[\w./\\-]+\.py):(?P<line>\d+):", re.MULTILINE),
)
_FAILED = re.compile(r"^(?:FAILED|ERROR) (?P<test>\S+)", re.MULTILINE)
_SUMMARY = re.compile(r"^=*\s*(?P<summary>\d+ (?:passed|failed|error)[^=\n]*? in [\d.]+s)\s*=*\s*$", re.MULTILINE)
_IMPORT = re.compile(r"^\s*(?:from\s+(?P<from>[\w.]+)\s+import|import\s+(?P<imp>[\w.]+))", re.MULTILINE)


def failing_tests(output: str) -> list[str]:
    return list(dict.fromkeys(m.group("test") for m in _FAILED.finditer(output)))


def summary_line(output: str) -> str:
    found = _SUMMARY.findall(output)
    return found[-1].strip() if found else ""


def _module_file(module: str, known: set[str], package: str = "") -> str | None:
    if module.startswith("."):
        depth = len(module) - len(module.lstrip("."))
        base = package.split("/")[: max(0, len(package.split("/")) - depth + 1)] if package else []
        module = ".".join(base + [module.lstrip(".")]) if module.lstrip(".") else ".".join(base)
    path = module.replace(".", "/")
    for cand in (path + ".py", path + "/__init__.py"):
        if cand in known:
            return cand
    return None


def imported_files(path: str, read, known: set[str]) -> list[str]:
    """Project files imported by `path` (absolute and relative imports)."""
    package = "/".join(path.split("/")[:-1])
    out = []
    for m in _IMPORT.finditer(read(path)):
        target = _module_file(m.group("from") or m.group("imp"), known, package)
        if target and target != path:
            out.append(target)
    return out


def suspects(output: str, project_files: list[str], is_test, top: int = 5,
             read=None) -> list[tuple[str, list[int]]]:
    """Return up to `top` (file, lines) pairs of likely-buggy source files.

    Two signals:
      * source files that appear in traceback frames (frames nearer the error
        weigh more);
      * source files imported by the failing test files, plus what those
        import (one hop, lower weight). pytest often hides library frames when
        the assertion fails inside the test, so this signal matters.
    """
    known = {f: f for f in project_files if f.endswith(".py")}
    weights: Counter[str] = Counter()
    lines: dict[str, set[int]] = {}
    frames = []
    for pat in _FRAME_PATTERNS:
        for m in pat.finditer(output):
            frames.append((m.start(), m.group("path").replace("\\", "/"), int(m.group("line"))))
    frames.sort()
    for idx, (_, path, line) in enumerate(frames):
        match = next((f for f in known if path == f or path.endswith("/" + f)), None)
        if match is None or is_test(match):
            continue
        weights[match] += 1 + idx / max(1, len(frames))
        lines.setdefault(match, set()).add(line)
    if read is not None:
        known_set = set(known)
        test_files = {t.split("::")[0] for t in failing_tests(output)}
        for tf in test_files:
            if tf not in known_set:
                continue
            for direct in imported_files(tf, read, known_set):
                if is_test(direct):
                    continue
                weights[direct] += 1.0
                for hop in imported_files(direct, read, known_set):
                    if not is_test(hop) and not hop.endswith("__init__.py"):
                        weights[hop] += 0.5
    ranked = [f for f, _ in weights.most_common(top)]
    return [(f, sorted(lines.get(f, ()))) for f in ranked]


def tail(text: str, max_chars: int = 6000) -> str:
    if len(text) <= max_chars:
        return text
    return "[... earlier output truncated ...]\n" + text[-max_chars:]
