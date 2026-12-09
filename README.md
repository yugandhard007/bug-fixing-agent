# bug-fixing-agent

An LLM agent that fixes failing tests in a Python project on its own: it reproduces the failure, narrows down the suspect files, reads the code, makes a small patch, and re-runs the tests until they pass. A fix is accepted only when the test command really passes, never on the model's word.

It comes with a 20-task benchmark of seeded bugs, scored against hidden tests, so a change to the prompt, the tools or the model shows up as a number instead of an impression.

`examples/invoice_app` is a ready-made broken project to try it on: invoice totals lose their cents, and the cause sits in a different module from the failing test.

## Why test-driven instead of crash-driven

A common first version of a "self-healing code" agent runs a function, and when it raises, asks the model to rewrite it until it stops raising. Two problems:

1. **It rewards hiding errors.** The easiest way to stop a crash is to wrap it in `try/except` and return an error string. The crash disappears and the bug ships.
2. **It cannot see silent bugs.** A function that returns `None` instead of `0`, or the wrong total, never crashes, so it is never fixed. Most bugs in the benchmark below are of this kind.

This agent's goal is the project's tests instead: the expected behaviour is written down, the agent may not change it, and hidden tests check that the fix generalises.

## How it works

```mermaid
flowchart LR
    A[Project dir] -->|copy| B[Sandboxed workspace]
    B --> C[Run tests]
    C -->|pass| Z[Nothing to fix]
    C -->|fail| D[Localise: traceback frames +<br/>imports of failing tests]
    D --> E[Brief: failing tests, suspects,<br/>file tree, test output]
    E --> F{LLM with tools}
    F -->|list / read / search| B
    F -->|edit_file| G[Guardrails: inside project,<br/>tests read-only, exact unique match]
    G --> B
    F -->|run_tests| C2[Run tests] --> F
    F -->|finish| H{Tests pass?}
    H -->|no: rejected, output fed back| F
    H -->|yes| I[Unified diff + trajectory JSON]
    F -.->|step budget spent| J[budget_exhausted]
```

| Piece | File | What it does |
|---|---|---|
| Workspace | `src/bugfix_agent/workspace.py` | Copies the project to a temp dir, exposes the tools, refuses paths outside the project and edits to test files, produces the diff |
| Localiser | `src/bugfix_agent/localize.py` | Ranks suspect source files from traceback frames and from what the failing tests import (one hop through the package) |
| Agent loop | `src/bugfix_agent/agent.py` | Brief → tool calls → verify on `finish`; step budget; full trajectory with token counts |
| LLM adapters | `src/bugfix_agent/llm.py` | One message format, adapters for OpenAI Chat Completions and Anthropic Messages, plus a scripted model for tests |
| Benchmark | `src/bugfix_agent/bench.py`, `benchmark/tasks/` | Runs the agent on every task and scores visible tests, hidden tests and test-file integrity |
| Demo UI | `src/bugfix_agent/ui.py` | Gradio page: paste a module and its tests, get the fix as a coloured diff with the agent's steps |

### Design decisions

- **No shell tool.** The model can list, read, search, edit and run the configured test command, nothing else. That removes a whole class of risk (deleting files, network calls, installing packages) at the cost of some flexibility.
- **Edits are exact snippet replacements** that must match once. Whole-file rewrites let models silently drop code; snippet edits keep diffs small and reviewable, and a mismatch comes back as an error the model can recover from.
- **Tests are read-only.** The cheapest way to make a failing test pass is to change the test. The workspace refuses it, and the benchmark also checks the final diff.
- **`finish` is verified.** When the model says it is done, the harness runs the tests itself. If they fail, the output goes back to the model and the loop continues.
- **Localisation before reading.** pytest often hides the library frame when an assertion fails inside the test, so the traceback alone can miss the buggy file. Adding the failing tests' imports (and their imports) puts the right file first in 18 of 20 benchmark tasks and in the top 3 in all 20, before the model has read any code.
- **Works on a copy.** The original project is untouched unless you pass `--apply`.

## Benchmark

20 small projects, each with one seeded bug, visible failing tests, and hidden tests the agent never sees.

| Difficulty | Tasks | Categories |
|---|---|---|
| easy | 10 | off-by-one, boundary, logic, regex, recursion, string handling |
| medium | 8 | mutable default argument, binary-search bounds, LRU recency, retry swallowing the last error, float money, CSV quoting, Roman numerals, a cross-module discount bug |
| hard | 2 | config deep-merge aliasing shared defaults, non-atomic bank transfer across two modules |

A task is **solved** only if the visible tests pass, the hidden tests pass, and no test file changed. Hidden tests catch fixes that special-case the visible inputs (for example hard-coding `IV` instead of handling subtractive numerals).

Harness checks (run in CI, no API key):
- every task fails as shipped, on both visible and hidden tests;
- replaying each task's reference fix through the same agent loop solves 20/20 (`bugfix-bench --provider oracle`);
- localisation puts the buggy file first in 18/20 tasks and in the top 3 in 20/20.

### Results

| Model | Setting | Solved | Median steps | Mean tokens / task |
|---|---|---|---|---|
| _pending first run_ | tests only, localisation on | | | |
| _pending_ | tests only, localisation off | | | |
| _pending_ | tests + one-line bug report | | | |

Each run writes a per-task table and full JSON (diffs, steps, tokens, timings) to `benchmark/results/`.

## Quick start

```bash
git clone https://github.com/yugandhard007/bug-fixing-agent && cd bug-fixing-agent
python -m venv .venv && source .venv/bin/activate
pip install -e ".[all]"

export OPENAI_API_KEY=...          # or ANTHROPIC_API_KEY with --provider anthropic

# fix a project (prints the diff; add --apply to write it back)
bugfix examples/invoice_app
bugfix path/to/project --test-cmd "python -m pytest -q tests/unit" --trace traces/run.json

# benchmark
bugfix-bench --provider openai                 # all 20 tasks
bugfix-bench --provider anthropic --only 15 19 # selected tasks
bugfix-bench --provider openai --no-localize   # ablation
bugfix-bench --provider oracle                 # harness check, no key needed

python -m pytest -q                            # unit tests (66)

# browser demo: paste a module + tests, see the diff
pip install -e ".[ui]" && bugfix-ui
```

Model ids default to `gpt-6.2-sol` and `claude-sonnet-5-5`; override with `--model` or `BUGFIX_OPENAI_MODEL` / `BUGFIX_ANTHROPIC_MODEL`.

## Limits and next steps

- The benchmark bugs are single-root-cause and small. Next: tasks with two interacting bugs, and a slice of real bugs from open-source history.
- Only Python and pytest are wired in; the loop itself is language-agnostic as long as there is a test command.
- Run it as a CI job that opens a pull request with the diff and the model's root-cause summary when the main branch goes red.
- Add a cost column from token counts and per-model prices.

## License

MIT
