"""Benchmark runner: `bugfix-bench [--provider ...] [--tasks ...]`.

Each task in benchmark/tasks/<id>/ has
  repo/      a small project with one seeded bug and visible failing tests
  hidden/    extra tests the agent never sees, added only at scoring time
  task.json  category, difficulty, a one-line bug report, and the reference fix

A task counts as solved only if, after the agent stops,
  1. the visible tests pass,
  2. the hidden tests pass (catches fixes that special-case the visible tests),
  3. no test file was changed.

`--provider oracle` replays each task's reference fix through the same agent
loop. It needs no API key and checks that every task is solvable and the
harness is sound; it is what CI runs.
"""

from __future__ import annotations

import argparse
import json
import shutil
import statistics
import sys
import time
from dataclasses import asdict, dataclass
from pathlib import Path

from .agent import BugFixAgent
from .llm import ScriptedLLM, make_llm
from .workspace import Workspace

TEST_CMD = "python -m pytest -q --tb=short -p no:cacheprovider"
BENCH_DIR = Path(__file__).resolve().parents[2] / "benchmark"
DEFAULT_TASKS = BENCH_DIR / "tasks"
SUITES = {"core": [BENCH_DIR / "tasks"], "hard": [BENCH_DIR / "tasks_hard"],
          "all": [BENCH_DIR / "tasks", BENCH_DIR / "tasks_hard"]}


@dataclass
class TaskResult:
    task: str
    category: str
    difficulty: str
    mode: str
    status: str
    solved: bool
    visible_pass: bool
    hidden_pass: bool
    tests_untouched: bool
    steps: int
    llm_calls: int
    input_tokens: int
    output_tokens: int
    seconds: float
    edits: int
    changed_files: list
    repro_tests: list
    summary: str
    diff: str


def load_tasks(root: Path, only: list[str] | None = None) -> list[dict]:
    tasks = []
    for d in sorted(p for p in root.iterdir() if (p / "task.json").exists()):
        meta = json.loads((d / "task.json").read_text())
        if only and not any(meta["id"].startswith(o) for o in only):
            continue
        meta["dir"] = d
        tasks.append(meta)
    return tasks


def oracle_llm(meta: dict) -> ScriptedLLM:
    fix = meta["reference_fix"]
    reads = [("read_file", {"path": p}) for p in dict.fromkeys(f["path"] for f in fix)]
    repro = [("create_file", {"path": r["path"], "content": r["content"]}) for r in meta.get("reference_repro", [])]
    edits = [("edit_file", {"path": f["path"], "old": f["old"], "new": f["new"]}) for f in fix]
    turns = [reads] + ([repro] if repro else []) + [edits, [("run_tests", {})], [("finish", {"summary": "reference fix"})]]
    return ScriptedLLM(turns, model="oracle")


def score(ws: Workspace, meta: dict) -> tuple[bool, bool, bool]:
    tests_untouched = not any(ws.is_protected(f) for f in ws.changed_files())
    visible = ws.run_tests().passed
    for f in (meta["dir"] / "hidden").iterdir():
        shutil.copy2(f, ws.root / "tests" / f.name)
    hidden = ws.run_tests().passed
    return visible, hidden, tests_untouched


def run_task(meta: dict, provider: str, model: str | None, max_steps: int, localize: bool,
             with_issue: bool, verbose: bool) -> TaskResult:
    ws = Workspace(meta["dir"] / "repo", TEST_CMD)
    try:
        llm = oracle_llm(meta) if provider == "oracle" else make_llm(provider, model)
        agent = BugFixAgent(llm, max_steps=max_steps, localize=localize, verbose=verbose)
        issue_only = meta.get("mode") == "issue_only"
        res = agent.fix(ws, meta["issue"] if (with_issue or issue_only) else None)
        visible, hidden, untouched = score(ws, meta)
        return TaskResult(
            meta["id"], meta["category"], meta["difficulty"], meta.get("mode", "fix"), res.status,
            res.fixed and visible and hidden and untouched, visible, hidden, untouched,
            res.steps, res.llm_calls, res.input_tokens, res.output_tokens, res.seconds,
            res.edits, res.changed_files, res.repro_tests, res.summary, res.diff,
        )
    finally:
        ws.cleanup()


def summarise(results: list[TaskResult], config: dict) -> dict:
    n = len(results)
    solved = [r for r in results if r.solved]
    by = lambda key: {k: f"{sum(r.solved for r in results if getattr(r, key) == k)}/"
                         f"{sum(1 for r in results if getattr(r, key) == k)}"
                      for k in sorted({getattr(r, key) for r in results})}
    return {
        **config,
        "tasks": n,
        "solved": len(solved),
        "solve_rate": round(len(solved) / n, 3) if n else 0.0,
        "visible_only_passes": sum(r.visible_pass and not r.hidden_pass for r in results),
        "median_steps_solved": statistics.median([r.steps for r in solved]) if solved else None,
        "mean_tokens": round(statistics.mean([r.input_tokens + r.output_tokens for r in results])) if n else 0,
        "total_seconds": round(sum(r.seconds for r in results), 1),
        "by_difficulty": by("difficulty"),
        "by_category": by("category"),
        "by_mode": by("mode"),
    }


def markdown(summary: dict, results: list[TaskResult]) -> str:
    lines = [
        f"# Benchmark run: {summary['provider']} / {summary['model']} / suite {summary.get('suite', 'core')}",
        "",
        f"- Solved **{summary['solved']}/{summary['tasks']}** ({summary['solve_rate']:.0%})",
        f"- Passed visible tests but failed hidden tests: {summary['visible_only_passes']}",
        f"- Median steps when solved: {summary['median_steps_solved']}",
        f"- Mean tokens per task: {summary['mean_tokens']}",
        f"- Localisation: {'on' if summary['localize'] else 'off'}; bug report given: {'yes' if summary['with_issue'] else 'no'}",
        f"- By difficulty: {summary['by_difficulty']}",
        "",
        "| Task | Category | Difficulty | Solved | Hidden tests | Steps | Tokens | Seconds |",
        "|---|---|---|---|---|---|---|---|",
    ]
    for r in results:
        lines.append(f"| {r.task} | {r.category} | {r.difficulty} | {'yes' if r.solved else 'no'} | "
                     f"{'pass' if r.hidden_pass else 'fail'} | {r.steps} | {r.input_tokens + r.output_tokens} | {r.seconds} |")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bugfix-bench")
    p.add_argument("--provider", default="oracle", choices=["oracle", "openai", "anthropic"])
    p.add_argument("--model", default=None)
    p.add_argument("--suite", default="core", choices=sorted(SUITES), help="core (20 tasks), hard (12), or all")
    p.add_argument("--tasks-dir", type=Path, default=None, help="override: a single tasks directory")
    p.add_argument("--only", nargs="*", help="task id prefixes, e.g. 01 07")
    p.add_argument("--max-steps", type=int, default=25)
    p.add_argument("--no-localize", action="store_true")
    p.add_argument("--with-issue", action="store_true", help="also give the agent the one-line bug report")
    p.add_argument("--out", type=Path, default=Path("benchmark/results"))
    p.add_argument("-v", "--verbose", action="store_true")
    a = p.parse_args(argv)

    dirs = [a.tasks_dir] if a.tasks_dir else SUITES[a.suite]
    tasks = [t for d in dirs for t in load_tasks(d, a.only)]
    model = "reference-fix" if a.provider == "oracle" else (a.model or make_llm(a.provider).model)
    config = {"provider": a.provider, "model": model, "suite": a.suite, "localize": not a.no_localize,
              "with_issue": a.with_issue, "max_steps": a.max_steps}
    results = []
    for meta in tasks:
        r = run_task(meta, a.provider, a.model, a.max_steps, not a.no_localize, a.with_issue, a.verbose)
        results.append(r)
        print(f"{r.task:<30} {'SOLVED' if r.solved else r.status.upper():<16} steps={r.steps:<3} "
              f"tokens={r.input_tokens + r.output_tokens:<7} {r.seconds}s", flush=True)

    summary = summarise(results, config)
    a.out.mkdir(parents=True, exist_ok=True)
    stamp = time.strftime("%Y%m%d-%H%M%S")
    tag = f"{a.suite}-{a.provider}-{model}".replace("/", "_") + ("-noloc" if a.no_localize else "") + ("-issue" if a.with_issue else "")
    (a.out / f"{tag}-{stamp}.json").write_text(json.dumps(
        {"summary": summary, "results": [asdict(r) for r in results]}, indent=2))
    (a.out / f"{tag}-{stamp}.md").write_text(markdown(summary, results))
    print(f"\nsolved {summary['solved']}/{summary['tasks']} ({summary['solve_rate']:.0%})  -> {a.out}/{tag}-{stamp}.md")
    return 0 if a.provider != "oracle" or summary["solved"] == summary["tasks"] else 1


if __name__ == "__main__":
    sys.exit(main())
