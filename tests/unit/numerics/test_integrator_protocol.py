"""IntegratorResult + the Integrator protocol (§4.2 Seam 2): a data container and an interface,
no behaviour of their own to test beyond "it holds what it says it holds."
"""

import numpy as np

from rocket_physics.numerics.integrator import IntegratorResult


def test_integrator_result_holds_t_y_and_events() -> None:
    t = np.array([0.0, 1.0, 2.0])
    y = np.zeros((1, 3, 2))
    result = IntegratorResult(t=t, y=y, events=())
    assert result.t is t
    assert result.y is y
    assert result.events == ()
