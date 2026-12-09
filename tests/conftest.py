import textwrap
from pathlib import Path

import pytest


@pytest.fixture
def buggy_project(tmp_path: Path) -> Path:
    (tmp_path / "calc").mkdir()
    (tmp_path / "calc" / "__init__.py").write_text("")
    (tmp_path / "calc" / "ops.py").write_text(textwrap.dedent('''\
        def add(a, b):
            return a - b


        def mul(a, b):
            return a * b
        '''))
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_ops.py").write_text(textwrap.dedent('''\
        from calc.ops import add, mul

        def test_add():
            assert add(2, 3) == 5

        def test_mul():
            assert mul(2, 3) == 6
        '''))
    return tmp_path


TEST_CMD = "python -m pytest -q --tb=short -p no:cacheprovider"
