"""Zero-crossing detection plus bisection refinement to a declared time tolerance (§10): events
are recorded with the *refined* time, not the step time.

`detect_sign_changes` is the cheap per-step scan `rk4.py` runs on every accepted step;
`refine_event_time` is the bisection that narrows a detected bracket down to `time_tol`. Only the
two step endpoints are available (fixed-step RK4 has no dense output, §4.2), so the state in
between is linearly interpolated — adequate once `time_tol` is small relative to the step, which
is the caller's responsibility to choose.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np

from rocket_physics.errors import ConfigError


def detect_sign_changes(values_lo: np.ndarray, values_hi: np.ndarray) -> np.ndarray:
    """Which ensemble members (boolean mask, shape `(N,)`) have an `event_fn` value that
    changed sign between the two step endpoints. A value of exactly zero at either endpoint
    counts as "no change" here — the next step's comparison catches the crossing."""
    return (values_lo < 0) != (values_hi < 0)


def refine_event_time(
    event_fn: Callable[[float, np.ndarray], np.ndarray],
    t_lo: float,
    t_hi: float,
    y_lo: np.ndarray,
    y_hi: np.ndarray,
    *,
    member_index: int,
    time_tol: float,
    max_iterations: int = 64,
) -> float:
    """Bisect `[t_lo, t_hi]` until the bracket is narrower than `time_tol`, returning its
    midpoint. `y_lo`/`y_hi` are the **full ensemble batch** at the step endpoints (shape
    `(N, n_state)`) — `event_fn` is always called with that documented batch shape (§4.2's
    `EventFn` contract), exactly like the step-boundary detection call; only `member_index`'s
    entry of the `(N,)` result is read. `y` at an intermediate time is linearly interpolated
    between `y_lo` and `y_hi` across the *whole* batch (cheap, and keeps every other member's
    slot populated with *something* finite, even though only `member_index` is read back)."""
    value_lo = float(np.asarray(event_fn(t_lo, y_lo))[member_index])
    value_hi = float(np.asarray(event_fn(t_hi, y_hi))[member_index])
    if (value_lo < 0) == (value_hi < 0):
        raise ConfigError(
            f"refine_event_time: no sign change in [{t_lo}, {t_hi}] for member {member_index} "
            f"(event_fn = {value_lo} at t_lo, {value_hi} at t_hi)"
        )

    for _ in range(max_iterations):
        if t_hi - t_lo <= time_tol:
            break
        t_mid = 0.5 * (t_lo + t_hi)
        frac = (t_mid - t_lo) / (t_hi - t_lo)
        y_mid = y_lo + frac * (y_hi - y_lo)
        value_mid = float(np.asarray(event_fn(t_mid, y_mid))[member_index])
        if (value_mid < 0) == (value_lo < 0):
            t_lo, y_lo, value_lo = t_mid, y_mid, value_mid
        else:
            t_hi, y_hi, value_hi = t_mid, y_mid, value_mid
    return 0.5 * (t_lo + t_hi)
