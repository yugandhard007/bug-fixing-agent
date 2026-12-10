"""The repair loop: reproduce -> localise -> inspect -> patch -> verify.

The model only gets narrow tools (list, read, search, edit, run tests,
finish). There is no free-form shell, test files are read-only, and a fix is
accepted only when the test command really passes, never on the model's word.
"""

from __future__ import annotations

import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path

from .llm import LLM
from .localize import failing_tests, summary_line, suspects, tail
from .workspace import Workspace, WorkspaceError

SYSTEM_PROMPT = """You are a careful software engineer fixing a bug in a Python project.
The project's test suite is failing. Your job is to change the source code so that the tests pass.

How to work:
1. Read the failing test and the suspect source files before editing anything.
2. Work out the root cause. Say it in one or two sentences before you edit.
3. Make the smallest change that fixes the root cause. Do not special-case test inputs.
4. Run the tests after editing. If they still fail, read the new output and keep going.
5. When the tests pass, call `finish` with a short summary of the cause and the fix.

Rules:
- Existing test files are read-only. Never try to change them. You may add NEW test files with create_file.
- edit_file replaces one exact snippet. Copy the old text exactly from read_file output, without the line-number prefix.
- Keep the public behaviour that the other tests rely on.
"""

TOOLS: list[dict] = [
    {"name": "list_files", "description": "List project files under a directory. Test files are marked [read-only].",
     "parameters": {"type": "object", "properties": {"path": {"type": "string", "description": "Directory, default '.'"}}}},
    {"name": "read_file", "description": "Read a file with line numbers. Optionally a line range.",
     "parameters": {"type": "object", "properties": {
         "path": {"type": "string"},
         "start_line": {"type": "integer"},
         "end_line": {"type": "integer"}}, "required": ["path"]}},
    {"name": "search_code", "description": "Regex search over project files; returns file:line: text.",
     "parameters": {"type": "object", "properties": {
         "pattern": {"type": "string"},
         "glob": {"type": "string", "description": "File-name glob, default *.py"}}, "required": ["pattern"]}},
    {"name": "edit_file", "description": "Replace one exact, unique snippet of a source file with new text.",
     "parameters": {"type": "object", "properties": {
         "path": {"type": "string"},
         "old": {"type": "string", "description": "Exact text to replace (must occur once)"},
         "new": {"type": "string", "description": "Replacement text"}}, "required": ["path", "old", "new"]}},
    {"name": "create_file", "description": "Create a NEW file, e.g. tests/test_repro_<topic>.py. Cannot overwrite existing files.",
     "parameters": {"type": "object", "properties": {
         "path": {"type": "string"},
         "content": {"type": "string"}}, "required": ["path", "content"]}},
    {"name": "run_tests", "description": "Run the project's test command and return the result.",
     "parameters": {"type": "object", "properties": {}}},
    {"name": "finish", "description": "Call when the tests pass. Give the root cause and the fix.",
     "parameters": {"type": "object", "properties": {"summary": {"type": "string"}}, "required": ["summary"]}},
]


@dataclass
class Step:
    step: int
    tool: str
    args: dict
    result: str
    ok: bool


@dataclass
class FixResult:
    status: str                       # fixed | not_fixed | already_passing | budget_exhausted
    mode: str = ""                    # fix_failing_tests | reproduce_then_fix
    steps: int = 0
    llm_calls: int = 0
    input_tokens: int = 0
    output_tokens: int = 0
    seconds: float = 0.0
    edits: int = 0
    summary: str = ""
    diff: str = ""
    changed_files: list[str] = field(default_factory=list)
    repro_tests: list[str] = field(default_factory=list)
    trajectory: list[Step] = field(default_factory=list)

    @property
    def fixed(self) -> bool:
        return self.status == "fixed"

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2)


class BugFixAgent:
    def __init__(self, llm: LLM, max_steps: int = 25, localize: bool = True, verbose: bool = False):
        self.llm = llm
        self.max_steps = max_steps
        self.localize = localize
        self.verbose = verbose

    def _log(self, msg: str) -> None:
        if self.verbose:
            print(msg, flush=True)

    def _brief(self, ws: Workspace, output: str, issue: str | None = None, repro: bool = False) -> str:
        parts = [
            ("The test suite currently PASSES, but a user has reported a bug. First reproduce it: add a new "
             "test file under tests/ with create_file that fails on the current code. Then fix the code so "
             "every test passes. Your new test is checked against the original code and must fail there."
             if repro else "The test command is failing."),
            f"Test command: `{ws.test_cmd}`",
            f"Result: {summary_line(output) or 'see output'}",
        ]
        if issue:
            parts.append(f"Bug report from a user: {issue}")
        failing = failing_tests(output)
        if failing:
            parts.append("Failing tests:\n" + "\n".join(f"- {t}" for t in failing[:15]))
        if self.localize:
            ranked = suspects(output, ws.files(), ws.is_test_path,
                              read=lambda rel: ws._read_text(ws.resolve(rel)))
            if ranked:
                parts.append("Suspect source files, most likely first (from tracebacks and the failing tests' imports):\n"
                             + "\n".join(f"- {f}" + (f" (traceback lines {', '.join(map(str, ls))})" if ls else "")
                                          for f, ls in ranked))
        parts.append("Project files:\n" + ws.list_files())
        parts.append("Test output:\n```\n" + tail(output) + "\n```")
        return "\n\n".join(parts)

    def _execute(self, ws: Workspace, name: str, args: dict) -> tuple[str, bool]:
        if "__invalid_json__" in args:
            return "Error: tool arguments were not valid JSON.", False
        try:
            if name == "list_files":
                return ws.list_files(args.get("path", ".")), True
            if name == "read_file":
                return ws.read_file(args["path"], args.get("start_line", 1), args.get("end_line")), True
            if name == "search_code":
                return ws.search_code(args["pattern"], args.get("glob", "*.py")), True
            if name == "edit_file":
                return ws.edit_file(args["path"], args["old"], args["new"]), True
            if name == "create_file":
                return ws.create_file(args["path"], args["content"]), True
            if name == "run_tests":
                run = ws.run_tests()
                head = "PASSED" if run.passed else "FAILED"
                return f"{head} (exit {run.exit_code})\n{tail(run.output)}", True
            return f"Error: unknown tool '{name}'", False
        except WorkspaceError as exc:
            return f"Error: {exc}", False
        except KeyError as exc:
            return f"Error: missing argument {exc}", False

    def fix(self, ws: Workspace, issue: str | None = None, reproduce: bool = True) -> FixResult:
        """Fix failing tests; or, if the tests pass and an issue is given, reproduce it first, then fix."""
        t0 = time.time()
        res = FixResult(status="not_fixed")
        first = ws.run_tests()
        repro = first.passed and bool(issue) and reproduce
        if first.passed and not repro:
            res.status = "already_passing"
            res.seconds = time.time() - t0
            return res
        res.mode = "reproduce_then_fix" if repro else "fix_failing_tests"

        history: list[dict] = [{"role": "user", "content": self._brief(ws, first.output, issue, repro)}]
        while res.steps < self.max_steps:
            reply = self.llm.chat(SYSTEM_PROMPT, history, TOOLS)
            res.llm_calls += 1
            res.input_tokens += reply.input_tokens
            res.output_tokens += reply.output_tokens
            history.append({"role": "assistant", "text": reply.text, "tool_calls": reply.tool_calls})
            if reply.text:
                self._log(f"[model] {reply.text.strip()[:300]}")

            if not reply.tool_calls:
                history.append({"role": "user", "content":
                                "Use the tools to continue. Call `finish` only once the tests pass."})
                res.steps += 1
                continue

            results = []
            for call in reply.tool_calls:
                res.steps += 1
                if call.name == "finish":
                    check = ws.run_tests()
                    problem = None if check.passed else "Rejected: the tests still fail.\n" + tail(check.output, 3000)
                    if problem is None and repro:
                        problem = self._check_repro(ws, res)
                    if problem is None:
                        res.status = "fixed"
                        res.summary = str(call.args.get("summary", ""))
                        res.trajectory.append(Step(res.steps, "finish", call.args, "verified: tests pass", True))
                        return self._close(ws, res, t0)
                    out = problem
                    results.append((call.id, out))
                    res.trajectory.append(Step(res.steps, "finish", call.args, out[:500], False))
                    continue
                out, ok = self._execute(ws, call.name, call.args)
                self._log(f"[{res.steps:02d}] {call.name}({_short(call.args)}) -> {out.splitlines()[0][:120] if out else ''}")
                results.append((call.id, out))
                res.trajectory.append(Step(res.steps, call.name, call.args, out[:2000], ok))
            history.append({"role": "tool", "results": results})

        res.status = "budget_exhausted"
        return self._close(ws, res, t0)

    @staticmethod
    def _check_repro(ws: Workspace, res: FixResult) -> str | None:
        """A reproducing test must exist, and must fail on the original code."""
        new_tests = ws.created_tests()
        if not new_tests:
            return "Rejected: add a new test file under tests/ that reproduces the reported bug before finishing."
        before = ws.run_on_original(new_tests)
        if not before.passed and before.exit_code != 1:
            # pytest exit code 1 = tests ran and failed; 2+ = collection/import error, which proves nothing
            return ("Rejected: on the ORIGINAL code your new test errors out instead of failing an assertion "
                    "(for example it imports something that does not exist yet). It must fail by assertion.\n"
                    + tail(before.output, 1500))
        if before.passed:
            return ("Rejected: your new test also passes on the ORIGINAL code, so it does not reproduce the bug. "
                    "Make it assert the behaviour the user expects.")
        res.repro_tests = new_tests
        return None

    @staticmethod
    def _close(ws: Workspace, res: FixResult, t0: float) -> FixResult:
        res.seconds = round(time.time() - t0, 2)
        res.edits = ws.edits
        res.diff = ws.diff()
        res.changed_files = ws.changed_files()
        return res


def _short(args: dict) -> str:
    text = ", ".join(f"{k}={str(v)[:40]!r}" for k, v in args.items())
    return text[:120]


def save_trajectory(res: FixResult, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(res.to_json(), encoding="utf-8")
