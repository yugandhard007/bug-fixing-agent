"""Command line entry point: `bugfix PROJECT_DIR [options]`."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agent import BugFixAgent, save_trajectory
from .llm import make_llm
from .workspace import Workspace


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bugfix", description="Fix failing tests in a Python project with an LLM agent.")
    p.add_argument("project", type=Path, help="project directory")
    p.add_argument("--test-cmd", default="python -m pytest -q -x --tb=short", help="command that must pass")
    p.add_argument("--provider", default="openai", choices=["openai", "anthropic"])
    p.add_argument("--model", default=None, help="model id (default per provider, see llm.py)")
    p.add_argument("--issue", default=None, help="optional bug report text to give the agent")
    p.add_argument("--max-steps", type=int, default=25)
    p.add_argument("--no-localize", action="store_true", help="do not pre-rank suspect files")
    p.add_argument("--apply", action="store_true", help="write the fix back to PROJECT_DIR (default: print diff only)")
    p.add_argument("--trace", type=Path, default=None, help="save the full trajectory as JSON")
    p.add_argument("-q", "--quiet", action="store_true")
    a = p.parse_args(argv)

    try:
        llm = make_llm(a.provider, a.model)
    except Exception as exc:  # missing SDK or API key
        key = "OPENAI_API_KEY" if a.provider == "openai" else "ANTHROPIC_API_KEY"
        print(f"could not start the {a.provider} client: {exc}\nInstall the extra (pip install -e '.[{a.provider}]') and set {key}.",
              file=sys.stderr)
        return 2
    ws = Workspace(a.project, a.test_cmd)
    try:
        agent = BugFixAgent(llm, a.max_steps, not a.no_localize, verbose=not a.quiet)
        res = agent.fix(ws, a.issue)
        print(f"\nstatus: {res.status} | steps {res.steps} | llm calls {res.llm_calls} | "
              f"tokens {res.input_tokens}+{res.output_tokens} | {res.seconds}s")
        if res.summary:
            print(f"summary: {res.summary}")
        if res.diff:
            print("\n" + res.diff)
        if a.trace:
            save_trajectory(res, a.trace)
        if a.apply and res.fixed:
            print("applied to:", ", ".join(ws.apply_to_source()))
        return 0 if res.status in ("fixed", "already_passing") else 1
    finally:
        ws.cleanup()


if __name__ == "__main__":
    sys.exit(main())
