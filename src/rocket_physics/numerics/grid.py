"""Step grid / control-sample-rate alignment (§4.2 Seam 2).

A discrete-time controller sampling at a fixed rate is a *discontinuity*: it must be evaluated
exactly on a grid point, never between two steps (this is D2's objection to an adaptive-only
integrator, §9). `make_step_grid` builds the explicit, deterministic grid the production RK4
adapter steps on, guaranteeing every control-sample boundary is a grid point while no individual
step exceeds `max_step`.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.errors import ConfigError


def make_step_grid(
    t_start: float,
    t_end: float,
    *,
    max_step: float,
    control_sample_rate_hz: float | None = None,
) -> np.ndarray:
    """A strictly increasing 1-D array from `t_start` to `t_end` inclusive. No gap exceeds
    `max_step`; if `control_sample_rate_hz` is given, every multiple of its period in
    `[t_start, t_end]` is exactly a grid point (sub-stepped evenly so no step exceeds `max_step`
    either side of it)."""
    if max_step <= 0:
        raise ConfigError(f"make_step_grid: max_step must be positive, got {max_step!r}")
    if t_end < t_start:
        raise ConfigError(f"make_step_grid: t_end ({t_end}) must be >= t_start ({t_start})")
    if t_end == t_start:
        return np.array([t_start])

    if control_sample_rate_hz is None:
        boundaries = np.array([t_start, t_end])
    else:
        if control_sample_rate_hz <= 0:
            raise ConfigError(
                f"make_step_grid: control_sample_rate_hz must be positive, "
                f"got {control_sample_rate_hz!r}"
            )
        period = 1.0 / control_sample_rate_hz
        n_periods = int(np.floor((t_end - t_start) / period + 1e-9))
        mandatory = t_start + period * np.arange(0, n_periods + 1)
        boundaries = np.union1d(mandatory, [t_start, t_end])
        boundaries = boundaries[(boundaries >= t_start) & (boundaries <= t_end)]

    points: list[float] = [boundaries[0]]
    for lo, hi in zip(boundaries[:-1], boundaries[1:], strict=True):
        span = hi - lo
        n_substeps = max(1, int(np.ceil(span / max_step - 1e-9)))
        sub_grid = np.linspace(lo, hi, n_substeps + 1)
        points.extend(sub_grid[1:].tolist())
    return np.array(points)
