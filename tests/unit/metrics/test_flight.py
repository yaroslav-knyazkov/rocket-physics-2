"""metrics/flight.py: apogee, apogee_time, rail_exit_speed -- individually testable pure
`Trajectory -> number` functions (§7, unlike v1's 20.7 KB `flight_stats.py`).
"""

from __future__ import annotations

import numpy as np

from rocket_physics.metrics.flight import apogee, apogee_time, rail_exit_speed
from rocket_physics.types.state import point_state
from rocket_physics.types.trajectory import Trajectory


def _vertical_trajectory(altitude: list[float], speed: list[float], t: list[float]) -> Trajectory:
    """A `d=1` point-layout trajectory (h, V, mass) for one ensemble member, built directly from
    the given per-sample altitude/speed/time arrays -- no integration needed to test a metric."""
    layout = point_state(d=1)
    y = np.zeros((1, len(t), layout.n_state))
    y[0, :, layout.slices["h"]] = np.asarray(altitude)[:, np.newaxis]
    y[0, :, layout.slices["V"]] = np.asarray(speed)[:, np.newaxis]
    y[0, :, layout.slices["mass"]] = 1.0
    return Trajectory(t=np.asarray(t), y=y, layout=layout)


def test_apogee_is_the_maximum_altitude_reached() -> None:
    trajectory = _vertical_trajectory(
        altitude=[0.0, 50.0, 80.0, 60.0, 10.0],
        speed=[20.0, 15.0, 0.0, -10.0, -15.0],
        t=[0.0, 1.0, 2.0, 3.0, 4.0],
    )
    np.testing.assert_allclose(apogee(trajectory), [80.0])


def test_apogee_time_is_the_time_at_the_maximum_altitude() -> None:
    trajectory = _vertical_trajectory(
        altitude=[0.0, 50.0, 80.0, 60.0, 10.0],
        speed=[20.0, 15.0, 0.0, -10.0, -15.0],
        t=[0.0, 1.0, 2.0, 3.0, 4.0],
    )
    np.testing.assert_allclose(apogee_time(trajectory), [2.0])


def test_apogee_and_apogee_time_are_computed_per_ensemble_member() -> None:
    layout = point_state(d=1)
    t = np.array([0.0, 1.0, 2.0])
    y = np.zeros((2, 3, layout.n_state))
    y[0, :, layout.slices["h"]] = np.array([[0.0], [10.0], [5.0]])
    y[1, :, layout.slices["h"]] = np.array([[0.0], [30.0], [40.0]])
    y[:, :, layout.slices["mass"]] = 1.0
    trajectory = Trajectory(t=t, y=y, layout=layout)
    np.testing.assert_allclose(apogee(trajectory), [10.0, 40.0])
    np.testing.assert_allclose(apogee_time(trajectory), [1.0, 2.0])


def test_rail_exit_speed_is_the_speed_when_arc_length_first_reaches_rail_length() -> None:
    # Constant speed of 10 m/s for 1 s per step -> arc length 0, 10, 20, 30 at t=0,1,2,3.
    trajectory = _vertical_trajectory(
        altitude=[0.0, 10.0, 20.0, 30.0],
        speed=[10.0, 10.0, 10.0, 10.0],
        t=[0.0, 1.0, 2.0, 3.0],
    )
    # rail_length=15 is first reached (arc length >= 15) at the t=2 sample (arc length 20).
    np.testing.assert_allclose(rail_exit_speed(trajectory, rail_length=15.0), [10.0])


def test_rail_exit_speed_falls_back_to_the_last_sample_if_never_reached() -> None:
    trajectory = _vertical_trajectory(
        altitude=[0.0, 1.0],
        speed=[1.0, 1.0],
        t=[0.0, 1.0],
    )
    np.testing.assert_allclose(rail_exit_speed(trajectory, rail_length=1000.0), [1.0])
