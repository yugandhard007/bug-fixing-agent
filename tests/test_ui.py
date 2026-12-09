"""The demo's examples must be genuinely broken and fixable (no gradio or key needed)."""
from bugfix_agent import ui
from bugfix_agent.llm import ScriptedLLM

FIXES = {
    "Coupon lookup (crash)": ("return round(total * (1 - COUPONS[code.upper()]), 2)",
                              "return round(total * (1 - COUPONS.get(code.upper(), 0)), 2)"),
    "Inventory count (silent wrong answer, no crash)": ("return inventory.get(sku)", "return inventory.get(sku, 0)"),
}


def test_examples_fail_then_fix(monkeypatch):
    for name, (code, tests) in ui.EXAMPLES.items():
        old, new = FIXES[name]
        script = ScriptedLLM([[("edit_file", {"path": "module.py", "old": old, "new": new})],
                              [("finish", {"summary": "ok"})]])
        monkeypatch.setattr(ui, "make_llm", lambda *a, **k: script)
        status, diff_html, fixed, log = ui.fix_snippet(code, tests, "openai")
        assert status.startswith("fixed"), (name, status)
        assert new in fixed and "#dafbe1" in diff_html
