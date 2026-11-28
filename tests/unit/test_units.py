"""units.py (§4.3 I5): SI conversion helpers, edge-use only. No conversion function is named by
the architecture or task spec yet (no config/loaders/presentation module exists to need one) —
RP-004/RP-006/RP-007/RP-008 add functions here only when a real edge consumer needs one, per TDD
(no speculative API surface).

Seam: the module imports cleanly and has no import-time side effects, same contract as the
top-level package (§7).
"""

import ast
from pathlib import Path

MODULE_PATH = Path(__file__).resolve().parent.parent.parent / "src" / "rocket_physics" / "units.py"


def test_units_module_imports_without_side_effects() -> None:
    import rocket_physics.units  # noqa: F401 — import itself is the behaviour under test


def test_units_module_defines_no_top_level_code_yet() -> None:
    tree = ast.parse(MODULE_PATH.read_text(encoding="utf-8"))
    non_docstring_statements = [
        node
        for node in tree.body
        if not (isinstance(node, ast.Expr) and isinstance(node.value, ast.Constant))
    ]
    assert non_docstring_statements == []
