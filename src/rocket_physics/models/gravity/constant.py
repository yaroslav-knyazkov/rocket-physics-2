"""The `gravity` test adapter (§4.2 Seam 3): constant magnitude, independent of altitude — what
M1's own closed-form validation (`tests/analytic/test_vacuum_ballistic.py`, RP-008) needs.
Docs: dev/docs/latex/models/gravity.tex (§8.1, RP-007); no `Implements:` line (test double)."""

from __future__ import annotations

import numpy as np
import pydantic


class ConstantGravityConfig(pydantic.BaseModel):
    magnitude_m_s2: float


class ConstantGravity:
    """Stateless (I4)."""

    def __init__(self, config: ConstantGravityConfig) -> None:
        self._magnitude = config.magnitude_m_s2

    def magnitude(self, altitude: np.ndarray) -> np.ndarray:
        return np.full_like(np.asarray(altitude, dtype=float), self._magnitude)
