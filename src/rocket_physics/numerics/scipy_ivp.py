"""`ScipySolveIvp` — the verification `Integrator` adapter (§9 D2 option c).

Exists only to cross-check `FixedStepRK4` on smooth problems within `ANALYTIC` tolerance (the
entire justification for D2's "both, behind one seam"). `scipy.integrate.solve_ivp` has no
ensemble axis, so this adapter supports exactly `N=1` and raises a clear error otherwise — it is
not a second production path.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp

from rocket_physics.errors import ConfigError, StepFailure
from rocket_physics.numerics.integrator import RHS, DetectedEvent, EventFn, IntegratorResult


class ScipySolveIvp:
    """Stateless (I4), like `FixedStepRK4`."""

    def integrate(
        self,
        rhs: RHS,
        y0: np.ndarray,
        t_grid: np.ndarray,
        *,
        event_fns: tuple[EventFn, ...] = (),
    ) -> IntegratorResult:
        n_members, n_state = y0.shape
        if n_members != 1:
            raise ConfigError(
                f"ScipySolveIvp is a verification adapter with no ensemble axis: "
                f"got {n_members} members, expected exactly 1 (§9 D2)"
            )

        def flat_rhs(t: float, y_flat: np.ndarray) -> np.ndarray:
            return np.asarray(rhs(t, y_flat.reshape(1, n_state))).reshape(n_state)

        scipy_events = []
        for event_fn in event_fns:

            def flat_event(t: float, y_flat: np.ndarray, _fn: EventFn = event_fn) -> float:
                return float(np.asarray(_fn(t, y_flat.reshape(1, n_state))).reshape(()))

            scipy_events.append(flat_event)

        solution = solve_ivp(
            flat_rhs,
            (float(t_grid[0]), float(t_grid[-1])),
            y0[0],
            t_eval=np.asarray(t_grid, dtype=float),
            events=scipy_events or None,
            # Tight enough that cross-checking FixedStepRK4 at ANALYTIC tolerance (tests/
            # tolerances.py, rtol=1e-10) is meaningful — solve_ivp's own defaults (rtol=1e-3)
            # are far too loose for a verification adapter.
            rtol=1e-10,
            atol=1e-12,
        )

        if not solution.success:
            exc = StepFailure(f"ScipySolveIvp: {solution.message}")
            exc.state = solution.y[:, -1] if solution.y.size else y0[0]  # type: ignore[attr-defined]
            raise exc

        y = solution.y.T.reshape(1, len(t_grid), n_state)
        events = tuple(
            DetectedEvent(event_index=event_index, member_index=0, time=float(t))
            for event_index, times in enumerate(solution.t_events or ())
            for t in times
        )
        return IntegratorResult(t=np.asarray(t_grid, dtype=float), y=y, events=events)
