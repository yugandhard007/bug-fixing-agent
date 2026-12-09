"""Small Gradio demo: paste a module and its tests, watch the agent fix it.

    pip install -e ".[ui,openai]"   # or [ui,anthropic]
    bugfix-ui
"""

from __future__ import annotations

import html
import tempfile
from pathlib import Path

from .agent import BugFixAgent
from .llm import make_llm
from .workspace import Workspace

EXAMPLES = {
    "Coupon lookup (crash)": (
        '''COUPONS = {"SAVE10": 0.10, "SAVE20": 0.20}


def apply_coupon(total, code):
    """Unknown or empty codes leave the total unchanged."""
    return round(total * (1 - COUPONS[code.upper()]), 2)
''',
        '''from module import apply_coupon


def test_known_code():
    assert apply_coupon(100, "save10") == 90.0


def test_unknown_code_is_ignored():
    assert apply_coupon(100, "BOGUS") == 100
''',
    ),
    "Inventory count (silent wrong answer, no crash)": (
        '''def stock_left(inventory, sku):
    """Units in stock; unknown SKUs have 0."""
    return inventory.get(sku)
''',
        '''from module import stock_left


def test_known():
    assert stock_left({"A1": 4}, "A1") == 4


def test_unknown_sku_is_zero():
    assert stock_left({"A1": 4}, "ZZ") == 0
''',
    ),
}


def _diff_html(diff: str) -> str:
    if not diff:
        return "<pre>(no changes)</pre>"
    rows = []
    for line in diff.splitlines():
        style = ""
        if line.startswith(("+++", "---")):
            style = "font-weight:bold"
        elif line.startswith("@@"):
            style = "color:#0969da"
        elif line.startswith("+"):
            style = "background:#dafbe1;color:#1a7f37"
        elif line.startswith("-"):
            style = "background:#ffebe9;color:#cf222e"
        rows.append(f'<div style="{style}">{html.escape(line) or "&nbsp;"}</div>')
    return '<pre style="font-family:monospace;padding:8px">' + "".join(rows) + "</pre>"


def fix_snippet(code: str, tests: str, provider: str, model: str | None = None, max_steps: int = 15):
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        (root / "module.py").write_text(code)
        (root / "tests").mkdir()
        (root / "tests" / "test_module.py").write_text(tests)
        ws = Workspace(root, "python -m pytest -q --tb=short -p no:cacheprovider")
        try:
            res = BugFixAgent(make_llm(provider, model or None), max_steps=max_steps).fix(ws)
            fixed = (ws.root / "module.py").read_text()
        finally:
            ws.cleanup()
    log = "\n".join(f"{s.step:02d} {s.tool} -> {s.result.splitlines()[0][:100] if s.result else ''}"
                    for s in res.trajectory)
    status = (f"{res.status} · {res.steps} steps · {res.input_tokens + res.output_tokens} tokens · {res.seconds}s"
              + (f"\n\n{res.summary}" if res.summary else ""))
    return status, _diff_html(res.diff), fixed, log


def main() -> None:
    import gradio as gr

    first = next(iter(EXAMPLES))
    with gr.Blocks(title="bug-fixing-agent") as demo:
        gr.Markdown("# bug-fixing-agent\nPaste a module and pytest tests that describe the correct behaviour. "
                    "The agent edits the module (never the tests) until the tests pass.")
        with gr.Row():
            example = gr.Dropdown(list(EXAMPLES), value=first, label="Example")
            provider = gr.Dropdown(["openai", "anthropic"], value="openai", label="Provider")
            model = gr.Textbox(label="Model (blank = default)")
        with gr.Row():
            code = gr.Code(EXAMPLES[first][0], language="python", label="module.py")
            tests = gr.Code(EXAMPLES[first][1], language="python", label="tests/test_module.py")
        run = gr.Button("Fix it", variant="primary")
        status = gr.Textbox(label="Result", lines=3)
        diff = gr.HTML()
        with gr.Row():
            fixed = gr.Code(language="python", label="Fixed module.py")
            log = gr.Textbox(label="Agent steps", lines=12)
        example.change(lambda k: EXAMPLES[k], example, [code, tests])
        run.click(fix_snippet, [code, tests, provider, model], [status, diff, fixed, log])
    demo.launch()


if __name__ == "__main__":
    main()
