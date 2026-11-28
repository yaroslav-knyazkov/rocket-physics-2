"""ScipySolveIvp — the verification Integrator adapter (§9 D2 option c). Exists only to
cross-check FixedStepRK4; raises a clear error for N > 1 (solve_ivp has no ensemble axis).
"""

import numpy as np
import pytest
from tolerances import ANALYTIC

from rocket_physics.errors import ConfigError
from rocket_physics.numerics.scipy_ivp import ScipySolveIvp


def _exponential_decay_rhs(t: float, y: np.ndarray) -> np.ndarray:
    return -2.0 * y


def test_scipy_ivp_matches_the_closed_form_exponential_decay() -> None:
    y0 = np.array([[1.0]])
    t_grid = np.linspace(0.0, 1.0, 11)
    result = ScipySolveIvp().integrate(_exponential_decay_rhs, y0, t_grid)
    expected = np.exp(-2.0 * t_grid)
    # The adapter's own internal rtol/atol are tightened for exactly this (scipy_ivp.py), so
    # ANALYTIC's ceiling is reachable even at a modest grid.
    np.testing.assert_allclose(result.y[0, :, 0], expected, rtol=ANALYTIC.rtol)


def test_scipy_ivp_rejects_an_ensemble_of_more_than_one_member() -> None:
    y0 = np.array([[1.0], [2.0]])
    t_grid = np.linspace(0.0, 1.0, 5)
    with pytest.raises(ConfigError):
        ScipySolveIvp().integrate(_exponential_decay_rhs, y0, t_grid)


def test_scipy_ivp_detects_an_event_at_the_analytically_known_time() -> None:
    def crosses_half(t: float, y: np.ndarray) -> np.ndarray:
        return y[..., 0] - 0.5

    y0 = np.array([[1.0]])
    t_grid = np.linspace(0.0, 1.0, 11)
    result = ScipySolveIvp().integrate(
        _exponential_decay_rhs, y0, t_grid, event_fns=(crosses_half,)
    )
    assert len(result.events) == 1
    expected_time = np.log(2.0) / 2.0
    assert result.events[0].time == pytest.approx(expected_time, rel=ANALYTIC.rtol)
