"""`models/mass/linear_burn.py` -- the first real `MassModel` adapter (§4.2 Seam 3): constant
mass flow rate for the declared burn duration, zero before ignition and after burnout.

RP-008 builds this now because M1's RHS (`dynamics/rhs_point.py`, §5.4.1's `dm/dt = -mdot(t)`)
needs *some* `MassModel`, and a constant/trivial shape does not fit this family the way
atmosphere/gravity/thrust/wind's test doubles do (`models/README.md`: "a constant mass model
would mean no burn at all") -- the burn itself has to be modelled, even in its simplest linear
form. **Not registered in `register_builtin_adapters`** (RP-006's `models/registry.py`; its own
test locks the registry to exactly the four existing trivial entries) -- `simulations/
flight.py` builds this adapter directly from `config.motor.Motor`'s `propellant_mass`/
`burn_time` fields, the same way thrust is read directly from `Motor.thrust_curve` rather than
through the registry (`Motor` has no `ModelSelection` field for either family -- flagged as a
judgment call in the RP-008 report).

Docs: dev/docs/latex/models/mass.tex (§8.1, RP-007); no `Implements:` line yet -- the derivation
there is
still a `\\restodo{}` placeholder.
"""

from __future__ import annotations

import numpy as np
import pydantic


class LinearBurnMassConfig(pydantic.BaseModel):
    propellant_mass_kg: float = pydantic.Field(gt=0.0)
    burn_time_s: float = pydantic.Field(gt=0.0)


class LinearBurnMass:
    """Stateless (I4): `flow_rate(t)` is a constant `propellant_mass/burn_time` for
    `0 <= t <= burn_time`, zero outside that window (before ignition or after burnout)."""

    def __init__(self, config: LinearBurnMassConfig) -> None:
        self._rate = config.propellant_mass_kg / config.burn_time_s
        self._burn_time = config.burn_time_s

    def flow_rate(self, t: np.ndarray) -> np.ndarray:
        t_arr = np.asarray(t, dtype=float)
        return np.where((t_arr >= 0.0) & (t_arr <= self._burn_time), self._rate, 0.0)
