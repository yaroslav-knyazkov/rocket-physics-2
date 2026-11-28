"""grid.py: step grid / control-sample-rate alignment.

Seam: `make_step_grid(t_start, t_end, max_step=...)` — the production RK4 adapter steps exactly
on this grid, so a discrete-time controller sampling at a fixed rate must never see an off-grid
state (§4.2's "step grid is explicit and deterministic").
"""

import numpy as np
import pytest
from tolerances import FLOAT_EPSILON

from rocket_physics.errors import ConfigError
from rocket_physics.numerics.grid import make_step_grid


def test_grid_starts_at_t_start_and_ends_at_t_end() -> None:
    grid = make_step_grid(0.0, 1.0, max_step=0.3)
    assert grid[0] == pytest.approx(0.0)
    assert grid[-1] == pytest.approx(1.0)


def test_grid_spacing_never_exceeds_max_step() -> None:
    grid = make_step_grid(0.0, 1.0, max_step=0.3)
    spacings = np.diff(grid)
    assert np.all(spacings <= 0.3 + FLOAT_EPSILON.atol)


def test_grid_is_strictly_increasing() -> None:
    grid = make_step_grid(0.0, 1.0, max_step=0.3)
    assert np.all(np.diff(grid) > 0)


def test_grid_includes_every_control_sample_boundary() -> None:
    # A control update at 10 Hz (period 0.1 s) must land exactly on a grid point — a discrete
    # controller cannot be evaluated at an off-grid time.
    grid = make_step_grid(0.0, 0.5, max_step=0.03, control_sample_rate_hz=10.0)
    control_boundaries = np.arange(0.0, 0.5 + FLOAT_EPSILON.atol, 0.1)
    for boundary in control_boundaries:
        assert np.any(np.isclose(grid, boundary, atol=FLOAT_EPSILON.atol))


def test_grid_rejects_a_non_positive_max_step() -> None:
    with pytest.raises(ConfigError):
        make_step_grid(0.0, 1.0, max_step=0.0)


def test_grid_rejects_t_end_before_t_start() -> None:
    with pytest.raises(ConfigError):
        make_step_grid(1.0, 0.0, max_step=0.1)
