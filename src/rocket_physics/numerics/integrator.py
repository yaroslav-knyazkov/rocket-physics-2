"""`Integrator` — Seam 2 (§4.2): the integration kernel, model-agnostic.

Invariants a caller must know (§4.2):
- the step grid is explicit and deterministic — nothing here chooses its own step adaptively
  for the production adapter (the verification adapter's *internal* adaptive stepping is hidden
  behind the same `t_grid`-in, `y`-at-`t_grid`-out contract);
- the RHS is called an implementation-defined number of times per step;
- no state is retained between calls — an `Integrator` instance may be reused across runs;
- `y0` carries the leading ensemble axis `(N, n_state)` from day one (D3).
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
from typing import Protocol

import numpy as np

# `rhs(t, y) -> dy`: `y` and `dy` both have shape `(N, n_state)` (§4.2). Pure: no state retained
# between calls, no I/O (I1), all randomness (if any) via an explicitly passed Generator (I3).
type RHS = Callable[[float, np.ndarray], np.ndarray]

# `event_fn(t, y) -> value`: `value` has shape `(N,)`. A sign change in `value` between two
# consecutive accepted steps, for a given ensemble member, triggers bisection refinement
# (§10: "sign change plus bisection refinement to a declared time tolerance").
type EventFn = Callable[[float, np.ndarray], np.ndarray]


@dataclass(frozen=True)
class DetectedEvent:
    """One refined zero-crossing: which `event_fn` (by index into the list the caller passed),
    which ensemble member, and the refined time — never the step time (§10)."""

    event_index: int
    member_index: int
    time: float


@dataclass(frozen=True, eq=False)
class IntegratorResult:
    """`t: (K,)`, `y: (N, K, n_state)`, `events`. Physics-agnostic: naming a `DetectedEvent` as
    "apogee" or "burnout" is the caller's job (`dynamics`/`simulations`, §5.2's `EventLog`), not
    the integrator's — this seam only knows "value crossed zero", not what the value means."""

    t: np.ndarray
    y: np.ndarray
    events: tuple[DetectedEvent, ...]

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, IntegratorResult):
            return NotImplemented
        return (
            np.array_equal(self.t, other.t)
            and np.array_equal(self.y, other.y)
            and self.events == other.events
        )


class Integrator(Protocol):
    """The seam. `FixedStepRK4` (production) and `ScipySolveIvp` (verification) are the two
    adapters that exist from day one (§4.2) so the seam is justified immediately."""

    def integrate(
        self,
        rhs: RHS,
        y0: np.ndarray,
        t_grid: np.ndarray,
        *,
        event_fns: tuple[EventFn, ...] = (),
    ) -> IntegratorResult: ...
