"""Physical constants, each cross-referenced to `dev/docs/latex/appendix/constants.tex` (§8.3).

Every constant below is a known-good external literal (an SI/CGPM-defined value or a measured
physical quantity with a citable source), never a value re-derived the way a model would compute
it — that is what makes `tests/unit/test_constants.py` a real check rather than a tautology.

Note for RP-007 (the docs<->code checker, `tools/check_model_docs.py`): §8.3's `Implements:`/
`Docs:` convention is specified for a *function* docstring. A bare constant has no docstring
container, so the back-reference below is a plain comment carrying the same two literal lines —
the checker must be able to find them outside a triple-quoted string too.
"""

from __future__ import annotations

# Implements: eq:appendix:standard-gravity
# Docs: dev/docs/latex/appendix/constants.tex
# Exact by definition (3rd CGPM, 1901; ISO 80000-3) — not a measured/rounded value.
STANDARD_GRAVITY_M_S2: float = 9.80665
