"""dynamics/forces.py: force assembly from model outputs (§7).

`net_axial_force` is what M1's RHS (rhs_point.py, §5.4.1) actually calls: thrust and drag act
*exactly* along the velocity vector, so there is no normal/lift component to assemble.
`drag_force` is the standard aerodynamic-drag formula -- not yet called by any RHS in this
package (no aerodynamics adapter exists, `models/README.md`), built now so the first real aero
adapter has a force-assembly function ready to feed into.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.dynamics.forces import drag_force, net_axial_force


def test_net_axial_force_is_thrust_minus_drag() -> None:
    assert net_axial_force(100.0, 30.0) == 70.0


def test_net_axial_force_is_zero_when_thrust_and_drag_are_both_zero() -> None:
    assert net_axial_force(0.0, 0.0) == 0.0


def test_net_axial_force_broadcasts_over_an_ensemble_array() -> None:
    thrust = np.array([100.0, 200.0, 0.0])
    drag = np.array([30.0, 50.0, 0.0])
    np.testing.assert_array_equal(net_axial_force(thrust, drag), [70.0, 150.0, 0.0])


def test_drag_force_matches_the_standard_dynamic_pressure_formula() -> None:
    # 0.5 * rho * V^2 * A_ref * Cd = 0.5 * 1.225 * 10**2 * 0.02 * 0.5 = 0.6125 N
    result = drag_force(density=1.225, speed=10.0, reference_area=0.02, drag_coefficient=0.5)
    assert result == 0.6125


def test_drag_force_is_zero_at_zero_speed() -> None:
    assert drag_force(density=1.225, speed=0.0, reference_area=0.02, drag_coefficient=0.5) == 0.0


def test_drag_force_broadcasts_over_an_ensemble_array() -> None:
    speed = np.array([0.0, 10.0, 20.0])
    result = drag_force(density=1.225, speed=speed, reference_area=0.02, drag_coefficient=0.5)
    np.testing.assert_allclose(result, [0.0, 0.6125, 2.45])
