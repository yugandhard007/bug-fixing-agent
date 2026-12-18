# bug-fixing-agent

An LLM agent that fixes failing tests in a Python project on its own: it reproduces the failure, narrows down the suspect files, reads the code, makes a small patch, and re-runs the tests until they pass. A fix is accepted only when the test command really passes, never on the model's word.

[Read the case study and watch the demo](https://yugandhard007.github.io/projects/bug-fixing-agent.html)

When the tests pass but a user reports a bug, it works the other way round: it first writes a new test that reproduces the report, proves that test fails on the original code, and only then fixes the code.

**Demo** (live run in the web UI: two seeded bugs fixed, with the diff and every agent step; recorded with Claude): [full video with captions](assets/demo.mp4)

![Demo](assets/demo.gif)

It comes with two benchmarks scored against hidden tests: a 20-task core suite and a 12-task hard suite built to break agents (misleading tracebacks, two interacting bugs, a decoy helper in a bigger project, bugs with no failing test). A change to the prompt, the tools or the model shows up as a number instead of an impression.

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
    F -->|edit_file / create_file| G[Guardrails: inside project,<br/>existing tests read-only, exact unique match]
    G --> B
    F -->|run_tests| C2[Run tests] --> F
    F -->|finish| H{Tests pass?}
    H -->|no: rejected, output fed back| F
    H -->|yes, and in reproduce mode the new<br/>test fails on the original code| I[Unified diff + trajectory JSON]
    F -.->|step budget spent| J[budget_exhausted]
```

| Piece | File | What it does |
|---|---|---|
| Workspace | `src/bugfix_agent/workspace.py` | Copies the project to a temp dir, exposes the tools, refuses paths outside the project and edits to test files, produces the diff |
| Localiser | `src/bugfix_agent/localize.py` | Ranks suspect source files from traceback frames and from what the failing tests import (one hop through the package) |
| Agent loop | `src/bugfix_agent/agent.py` | Brief → tool calls → verify on `finish`; step budget; full trajectory with token counts |
| LLM adapters | `src/bugfix_agent/llm.py` | One message format, adapters for OpenAI Chat Completions and Anthropic Messages, plus a scripted model for tests |
| Benchmark | `src/bugfix_agent/bench.py`, `benchmark/tasks/`, `benchmark/tasks_hard/` | Runs the agent on every task and scores visible tests, hidden tests and test-file integrity |
| Demo UI | `src/bugfix_agent/ui.py` | Gradio page: paste a module and its tests, get the fix as a coloured diff with the agent's steps |

### Design decisions

- **No shell tool.** The model can list, read, search, edit and run the configured test command, nothing else. That removes a whole class of risk (deleting files, network calls, installing packages) at the cost of some flexibility.
- **Edits are exact snippet replacements** that must match once. Whole-file rewrites let models silently drop code; snippet edits keep diffs small and reviewable, and a mismatch comes back as an error the model can recover from.
- **Existing tests are read-only.** The cheapest way to make a failing test pass is to change the test. The workspace refuses it, and the benchmark also checks the final diff. The agent may add new test files.
- **Reproduce first when there is no failing test.** If the suite passes and a bug report is given, the agent must add a test that reproduces it. On `finish` the harness runs that test against a fresh copy of the original code: it must fail there by assertion (an import error proves nothing), and pass after the fix.
- **`finish` is verified.** When the model says it is done, the harness runs the tests itself. If they fail, the output goes back to the model and the loop continues.
- **Localisation before reading.** pytest often hides the library frame when an assertion fails inside the test, so the traceback alone can miss the buggy file. Adding the failing tests' imports (and their imports) puts the right file first in 18 of 20 benchmark tasks and in the top 3 in all 20, before the model has read any code.
- **Works on a copy.** The original project is untouched unless you pass `--apply`.

## Benchmark

### Core suite

20 small projects, each with one seeded bug, visible failing tests, and hidden tests the agent never sees.

| Difficulty | Tasks | Categories |
|---|---|---|
| easy | 10 | off-by-one, boundary, logic, regex, recursion, string handling |
| medium | 8 | mutable default argument, binary-search bounds, LRU recency, retry swallowing the last error, float money, CSV quoting, Roman numerals, a cross-module discount bug |
| hard | 2 | config deep-merge aliasing shared defaults, non-atomic bank transfer across two modules |

A task is **solved** only if the visible tests pass, the hidden tests pass, and no test file changed. Hidden tests catch fixes that special-case the visible inputs (for example hard-coding `IV` instead of handling subtractive numerals).

Harness checks (run in CI, no API key):
- every task is broken as shipped (visible tests fail, or for issue-only tasks the hidden tests fail);
- replaying each task's reference fix through the same agent loop solves 20/20 core and 12/12 hard (`bugfix-bench --provider oracle --suite all`);
- issue-only tasks start with a passing suite, and their reference reproducing test is accepted by the same checks the agent faces;
- localisation puts the buggy file first in 18/20 tasks and in the top 3 in 20/20.

### Hard suite

12 tasks, each built around a way agents fail in practice:

| Trap | Tasks | Why it is hard |
|---|---|---|
| Misleading traceback | price parser, timezone scheduler, chunked upload | The crash or failing assertion is in one module, the root cause is upstream. Patching where it crashes passes the visible tests and fails the hidden ones |
| Two interacting bugs | template renderer, currency conversion | Fixing the obvious bug still leaves a failing test |
| Decoy in a bigger project | 12-module inventory package | A correct-looking `round_half_up` sits in a deprecated module; the real one is two imports away from the test. Swapping imports fails hidden tests |
| Issue only, no failing test | slugify accents, feed pagination with tied scores | The agent must write a reproducing test that fails on the original code, then fix |
| Spec in the docstring | config boolean parser | The visible test only checks `"0"`; hidden tests check the whole documented contract, so special-casing fails |
| State | cache invalidation across two indexes, class-level shared error list | The obvious fix (instance list) breaks nested validation |
| Performance | event de-duplication | Correct but O(n²); a timing test fails |

On the hard suite the localiser puts the right file first in only 5 of the 10 tasks that have a failing test (9/10 in the top 3), by design.


### Results

Claude models through the Anthropic API, 25-step budget. Core suite run on 9 Dec 2026, hard suite and Haiku runs on 10 Dec 2026. Per-task tables and full JSON (diffs, steps, tokens, timings) are in [`benchmark/results/`](benchmark/results/).

| Model | Suite | Setting | Solved | Passed visible, failed hidden | Median steps | Mean tokens / task |
|---|---|---|---|---|---|---|
| claude-sonnet-5-5 | core (20) | localisation on | **20/20** | 0 | 5 | 6,823 |
| claude-sonnet-5-5 | core (20) | localisation off | **20/20** | 0 | 5 | 6,658 |
| claude-sonnet-5-5 | core (20) | + one-line bug report | **20/20** | 0 | 5 | 6,894 |
| claude-haiku-5-5 | core (20) | localisation on | **20/20** | 0 | 5 | 7,478 |
| claude-sonnet-5-5 | hard (12) | localisation on | **12/12** | 0 | 6.5 | 8,724 |
| claude-sonnet-5-5 | hard (12) | localisation off | **12/12** | 0 | 6 | 9,014 |
| claude-haiku-5-5 | hard (12) | localisation on | **11/12** | 1 | 6 | 10,130 |

What the numbers say:
- **Sonnet solves all 32 tasks, including every trap.** On the misleading-traceback tasks it fixed the upstream module, not the place that crashed; on the decoy task it fixed `utils/mathx.py` instead of importing the deprecated helper; on both issue-only tasks its reproducing test failed on the original code and passed after the fix.
- **The one miss is the interesting one.** On the price-parser task Haiku added comma handling, which made every visible test pass, but kept the silent `except ValueError: return text` fallback that the docstring forbids. Only the hidden tests caught it. This is the failure the hidden tests exist for: a fix that looks done and still ships a contract violation.
- **The hard suite costs more effort.** Median steps rose from 5 to 6–6.5 and tokens by about 30% for Sonnet; Haiku needed the most tokens on the hard suite (10.1k per task).
- **Localisation did not change outcomes for these models.** With it off, Sonnet still solved 12/12 and used about 3% more tokens. The tasks are small enough to explore directly; the localiser is meant for larger codebases.
- **Honest limit:** at 32 tasks, a strong model is at ceiling, so these runs show the agent and its guardrails work, not how far it is from failing. The next step for separating models is real bugs from open-source project history (see below).
- One task in the 9 Dec bug-report run took 607 s of wall time waiting on the API; the agent itself still used 5 steps.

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
bugfix-bench --provider anthropic --suite hard # the 12 hard tasks
bugfix-bench --provider oracle --suite all     # harness check, no key needed

python -m pytest -q                            # unit tests + benchmark integrity (95)

# browser demo: paste a module + tests, see the diff
pip install -e ".[ui]" && bugfix-ui
```

Model ids default to `gpt-6.2-sol` and `claude-sonnet-5-5`; override with `--model` or `BUGFIX_OPENAI_MODEL` / `BUGFIX_ANTHROPIC_MODEL`.

## Limits and next steps

- Both suites are synthetic and small (at most 12 modules), and Claude Sonnet solves all 32 tasks. Next: real bugs replayed from open-source history (the commit before a fix, with that fix's tests as hidden tests), projects with hundreds of files where localisation should pay off, and tighter step or token budgets to compare cost-efficiency.
- Only Python and pytest are wired in; the loop itself is language-agnostic as long as there is a test command.
- Run it as a CI job that opens a pull request with the diff and the model's root-cause summary when the main branch goes red.
- Add a cost column from token counts and per-model prices.

## License

MIT
