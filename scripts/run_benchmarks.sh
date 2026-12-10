#!/usr/bin/env bash
# Real-model benchmark runs (Anthropic). Results are committed and pushed to the current branch.
#   export ANTHROPIC_API_KEY=...      # read from the environment only, never written anywhere
#   bash scripts/run_benchmarks.sh
set -euo pipefail
: "${ANTHROPIC_API_KEY:?export ANTHROPIC_API_KEY first}"
cd "$(dirname "$0")/.."
if [ ! -d .venv ]; then
  if command -v uv >/dev/null; then uv venv -q --seed --python 3.12 .venv; else python3 -m venv .venv; fi
fi
# shellcheck disable=SC1091
. .venv/bin/activate
python -m pip install -q -e ".[anthropic]"

OUT=benchmark/results
SONNET=claude-sonnet-5-5
HAIKU=claude-haiku-5-5
echo "== hard suite, $SONNET";                  bugfix-bench --suite hard --provider anthropic --model $SONNET --out $OUT
echo "== hard suite, $SONNET, no localisation"; bugfix-bench --suite hard --provider anthropic --model $SONNET --no-localize --out $OUT
echo "== hard suite, $HAIKU";                   bugfix-bench --suite hard --provider anthropic --model $HAIKU --out $OUT
echo "== core suite, $HAIKU";                   bugfix-bench --suite core --provider anthropic --model $HAIKU --out $OUT

git add $OUT
git commit -q -m "Benchmark results: hard suite (Sonnet, Sonnet no-localisation, Haiku) and core suite (Haiku)"
git push -q origin HEAD
echo "Done: results pushed to $(git rev-parse --abbrev-ref HEAD)"
