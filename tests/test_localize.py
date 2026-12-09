from bugfix_agent.localize import failing_tests, summary_line, suspects

OUTPUT = """\
F.                                                                       [100%]
=================================== FAILURES ===================================
___________________________________ test_add ___________________________________
tests/test_ops.py:4: in test_add
    assert add(2, 3) == 5
calc/ops.py:2: in add
    return a - b
E   assert -1 == 5
=========================== short test summary info ============================
FAILED tests/test_ops.py::test_add - assert -1 == 5
========================= 1 failed, 1 passed in 0.02s ==========================
"""


def test_failing_tests_and_summary():
    assert failing_tests(OUTPUT) == ["tests/test_ops.py::test_add"]
    assert summary_line(OUTPUT) == "1 failed, 1 passed in 0.02s"


def test_suspects_skip_test_files():
    files = ["calc/__init__.py", "calc/ops.py", "tests/test_ops.py"]
    ranked = suspects(OUTPUT, files, lambda f: f.startswith("tests/"))
    assert ranked == [("calc/ops.py", [2])]


def test_python_traceback_absolute_paths():
    out = 'File "/tmp/x/project/app/bank.py", line 14, in transfer\n'
    assert suspects(out, ["app/bank.py"], lambda f: False) == [("app/bank.py", [14])]


def test_suspects_from_failing_test_imports():
    out = "FAILED tests/test_cart.py::test_total - assert 2.7 == 27.0\n1 failed in 0.01s\n"
    src = {
        "tests/test_cart.py": "from app.cart import Cart\n",
        "app/cart.py": "from .discounts import apply_discount\n",
        "app/discounts.py": "def apply_discount(p, d): ...\n",
        "app/__init__.py": "",
    }
    ranked = suspects(out, list(src), lambda f: f.startswith("tests/"), read=src.__getitem__)
    assert [f for f, _ in ranked] == ["app/cart.py", "app/discounts.py"]
    assert summary_line(out) == "1 failed in 0.01s"
