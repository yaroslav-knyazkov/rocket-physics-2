"""The `gravity_magnitude` test adapter (§4.2 Seam 3): constant magnitude, independent of
altitude — what M1's own closed-form validation (`tests/analytic/test_vacuum_ballistic.py`,
RP-008) needs. Renamed from `ConstantGravity`/`ConstantGravityConfig` (§17) for symmetry with
its new sibling, `gravity/flat_earth_direction.py::FlatEarthDirection` — same logic, mechanical
rename only.
Docs: dev/docs/latex/models/gravity.tex (§8.1, RP-007); no `Implements:` line (test double)."""

from __future__ import annotations

import numpy as np
import pydantic


class ConstantGravityMagnitudeConfig(pydantic.BaseModel):
    magnitude_m_s2: float


class ConstantGravityMagnitude:
    """Stateless (I4)."""

    def __init__(self, config: ConstantGravityMagnitudeConfig) -> None:
        self._magnitude = config.magnitude_m_s2

    def magnitude(self, altitude: np.ndarray) -> np.ndarray:
        return np.full_like(np.asarray(altitude, dtype=float), self._magnitude)
