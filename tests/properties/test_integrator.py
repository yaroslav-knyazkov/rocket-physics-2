"""Integrator properties (§9 D2/D3) — RP-005's own text: "the two adapters agree within ANALYTIC
tolerance on a smooth problem... this is the entire justification for D2 option c, so it is not
optional." Also D3's mandatory batch/scalar equivalence property.
"""

import numpy as np
from hypothesis import given
from hypothesis import strategies as st
from tolerances import ANALYTIC, FLOAT_EPSILON

from rocket_physics.numerics.rk4 import FixedStepRK4
from rocket_physics.numerics.scipy_ivp import ScipySolveIvp


def _exponential_decay_rhs(t: float, y: np.ndarray) -> np.ndarray:
    return -2.0 * y


def test_rk4_and_scipy_ivp_agree_within_analytic_tolerance_on_a_smooth_problem() -> None:
    y0 = np.array([[1.0]])
    # RK4's own 4th-order global truncation error must itself be driven below ANALYTIC's
    # rtol=1e-10 for this comparison to be meaningful — a coarser grid compares two adapters'
    # *discretization errors* against each other, not their agreement near the true solution.
    t_grid = np.linspace(0.0, 1.0, 2001)
    rk4_result = FixedStepRK4().integrate(_exponential_decay_rhs, y0, t_grid)
    scipy_result = ScipySolveIvp().integrate(_exponential_decay_rhs, y0, t_grid)
    np.testing.assert_allclose(
        rk4_result.y, scipy_result.y, rtol=ANALYTIC.rtol, atol=FLOAT_EPSILON.atol
    )


@given(initial_values=st.lists(st.floats(min_value=0.1, max_value=10.0), min_size=1, max_size=5))
def test_rk4_batch_integration_matches_integrating_each_member_alone(
    initial_values: list[float],
) -> None:
    # D3's mandatory property: f(batch)[i] == f(batch[i]).
    t_grid = np.linspace(0.0, 1.0, 11)
    y0_batch = np.array([[v] for v in initial_values])
    batch_result = FixedStepRK4().integrate(_exponential_decay_rhs, y0_batch, t_grid)
    for i in range(len(initial_values)):
        single_result = FixedStepRK4().integrate(
            _exponential_decay_rhs, y0_batch[i : i + 1], t_grid
        )
        np.testing.assert_array_equal(batch_result.y[i], single_result.y[0])
