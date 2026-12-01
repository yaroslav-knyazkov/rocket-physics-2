"""The `thrust` test adapter (§4.2 Seam 3): constant thrust, independent of time and ambient
pressure. Docs: dev/docs/latex/models/thrust.tex (§8.1, RP-007); no `Implements:` line (test
double)."""

from __future__ import annotations

import numpy as np
import pydantic


class ConstantThrustConfig(pydantic.BaseModel):
    thrust_n: float


class ConstantThrust:
    """Stateless (I4)."""

    def __init__(self, config: ConstantThrustConfig) -> None:
        self._thrust = config.thrust_n

    def thrust(self, t: np.ndarray, ambient_pressure: np.ndarray) -> np.ndarray:
        shape = np.broadcast_shapes(np.shape(t), np.shape(ambient_pressure))
        return np.full(shape, self._thrust)
