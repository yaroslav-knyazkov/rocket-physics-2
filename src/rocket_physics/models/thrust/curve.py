"""`models/thrust/curve.py` -- the first real tabulated-thrust-curve `ThrustModel` (§4.2 Seam 3):
a `(time, thrust)` table from a motor data sheet, linearly interpolated (`thrust.tex`
§model:thrust:magnitude, line 34-35: "T(t) is read from an interpolated static (test-stand)
thrust curve rather than derived term by term"). Same minimal `np.interp`-over-one-axis shape
`models/aerodynamics/tabulated.py::TabulatedAero` uses over Mach number -- table lookup plus
interpolation, nothing fancier; out-of-support behaviour is whatever `np.interp` itself gives
(clamped to the table's end values), unvalidated here, same scope limitation `TabulatedAero`
states about its own table.

Built to feed `models/mass/from_curve.py::FromCurveMass` (`flow_rate(t, thrust)` needs a real
`T(t)` source -- `ConstantThrust` is constant-only) and to be the `base` a
`models/thrust/pressure_corrected.py::PressureCorrectedThrust` can wrap.

`ambient_pressure` is accepted (protocol-required, §4.2's own example signature) but ignored:
the curve is read at the pressure it was measured at; pressure correction is a separate adapter
(`PressureCorrectedThrust`), composed on top rather than built into this one.

Docs: dev/docs/latex/models/thrust.tex (§8.1); no `Implements:` line -- "T(t) is read from an
interpolated ... thrust curve" (line 34-35) is prose, not a labelled equation.
"""

from __future__ import annotations

import numpy as np
import pydantic


class ThrustCurveConfig(pydantic.BaseModel):
    #: Table nodes: seconds since ignition, ascending (`np.interp`'s own requirement,
    #: unchecked here -- same scope limitation `TabulatedAeroConfig.mach` states).
    time_s: list[float]
    #: Thrust (N) at each `time_s` node, from a motor data sheet.
    thrust_n: list[float]

    @pydantic.model_validator(mode="after")
    def _check_shape(self) -> ThrustCurveConfig:
        if len(self.time_s) != len(self.thrust_n):
            raise ValueError(
                f"time_s and thrust_n must be the same length "
                f"(got {len(self.time_s)} and {len(self.thrust_n)})"
            )
        return self


class ThrustCurve:
    """Stateless (I4): linear interpolation (`np.interp`) of `thrust_n` over `time_s`."""

    def __init__(self, config: ThrustCurveConfig) -> None:
        self._config = config

    def thrust(self, t: np.ndarray, ambient_pressure: np.ndarray) -> np.ndarray:
        del ambient_pressure  # ignored: the curve is read at the pressure it was measured at
        return np.interp(np.asarray(t, dtype=float), self._config.time_s, self._config.thrust_n)
