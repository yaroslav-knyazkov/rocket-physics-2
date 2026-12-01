"""The `atmosphere` test adapter (§4.2 Seam 3): constant density regardless of altitude.

Docs: dev/docs/latex/models/atmosphere.tex (§8.1) — RP-007 creates the file; this adapter has no
equation
of its own to cite (it is a test double, not a physics model), so it carries no `Implements:`
line.
"""

from __future__ import annotations

import numpy as np
import pydantic

from rocket_physics.models.protocols import AtmosphereState


class ConstantAtmosphereConfig(pydantic.BaseModel):
    density_kg_m3: float


class ConstantAtmosphere:
    """Stateless (I4): constructed once from a validated config, reusable across calls."""

    def __init__(self, config: ConstantAtmosphereConfig) -> None:
        self._density = config.density_kg_m3

    def state(self, altitude: np.ndarray) -> AtmosphereState:
        altitude = np.asarray(altitude, dtype=float)
        return AtmosphereState(density=np.full_like(altitude, self._density))
