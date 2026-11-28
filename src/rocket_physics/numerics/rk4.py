"""`FixedStepRK4` — the production `Integrator` adapter (§9 D2 option c).

Classic 4th-order Runge-Kutta, vectorised over the leading `(N, ...)` ensemble axis (D3): one
NumPy call per sub-stage services every ensemble member at once. The step grid is whatever
`t_grid` the caller supplies (§4.2: "the step grid is explicit and deterministic" — this adapter
does not choose its own steps); `numerics/grid.py` is how a caller builds one aligned to a
control sample rate.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.errors import StepFailure
from rocket_physics.numerics.events import detect_sign_changes, refine_event_time
from rocket_physics.numerics.integrator import RHS, DetectedEvent, EventFn, IntegratorResult

#: Default bisection tolerance for event refinement — a caller with a tighter requirement can
#: build its own grid/call site; this is RP-005's sensible floor, not a tunable buried in config
#: (that lives in `config/scenario.py`'s `IntegrationSpec`, RP-004).
DEFAULT_EVENT_TIME_TOLERANCE_S = 1e-6


class FixedStepRK4:
    """Stateless (I4): a fresh instance or a reused one behaves identically — no state is
    retained between `integrate()` calls."""

    def integrate(
        self,
        rhs: RHS,
        y0: np.ndarray,
        t_grid: np.ndarray,
        *,
        event_fns: tuple[EventFn, ...] = (),
        event_time_tolerance_s: float = DEFAULT_EVENT_TIME_TOLERANCE_S,
    ) -> IntegratorResult:
        n_members, n_state = y0.shape
        k = t_grid.shape[0]
        y = np.empty((n_members, k, n_state), dtype=float)
        y[:, 0, :] = y0

        events: list[DetectedEvent] = []
        current = y0
        for step in range(k - 1):
            t_lo, t_hi = float(t_grid[step]), float(t_grid[step + 1])
            next_state = _rk4_step(rhs, t_lo, t_hi - t_lo, current)
            if not np.all(np.isfinite(next_state)):
                exc = StepFailure(
                    f"FixedStepRK4: non-finite state at t={t_hi} (step {step} -> {step + 1})"
                )
                # §10: debuggability is part of the interface — attach the failing state.
                # `errors.py` is out of this ticket's module boundary (RP-001), so this is a
                # dynamic attribute rather than a declared dataclass field on StepFailure.
                exc.state = next_state  # type: ignore[attr-defined]
                raise exc

            for event_index, event_fn in enumerate(event_fns):
                value_lo = np.asarray(event_fn(t_lo, current))
                value_hi = np.asarray(event_fn(t_hi, next_state))
                crossed = detect_sign_changes(value_lo, value_hi)
                for member_index in np.flatnonzero(crossed):
                    refined_time = refine_event_time(
                        event_fn,
                        t_lo,
                        t_hi,
                        current,
                        next_state,
                        member_index=int(member_index),
                        time_tol=event_time_tolerance_s,
                    )
                    events.append(
                        DetectedEvent(
                            event_index=event_index,
                            member_index=int(member_index),
                            time=refined_time,
                        )
                    )

            y[:, step + 1, :] = next_state
            current = next_state

        return IntegratorResult(t=np.asarray(t_grid, dtype=float), y=y, events=tuple(events))


def _rk4_step(rhs: RHS, t: float, h: float, y: np.ndarray) -> np.ndarray:
    """One classic RK4 step, vectorised over the leading ensemble axis of `y`."""
    k1 = rhs(t, y)
    k2 = rhs(t + 0.5 * h, y + 0.5 * h * k1)
    k3 = rhs(t + 0.5 * h, y + 0.5 * h * k2)
    k4 = rhs(t + h, y + h * k3)
    return y + (h / 6.0) * (k1 + 2.0 * k2 + 2.0 * k3 + k4)
