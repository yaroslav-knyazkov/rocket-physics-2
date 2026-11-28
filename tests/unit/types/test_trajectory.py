"""Trajectory: t: (K,), y: (N, K, n_state), layout, aux (§5.2, §5.3).

Seam: constructing a Trajectory and reading it back through named accessors — callers never index
a raw column (§5.2), so a metric survives a later change of layout.
"""

import json

import numpy as np
import pytest

from rocket_physics.errors import ConfigError
from rocket_physics.types.state import point_state
from rocket_physics.types.trajectory import Trajectory


def _make_d2_trajectory(n_members: int = 1, n_steps: int = 4) -> Trajectory:
    layout = point_state(d=2)
    t = np.linspace(0.0, 3.0, n_steps)
    y = np.zeros((n_members, n_steps, layout.n_state))
    # fields in order for d=2: x, h, V, theta, mass
    y[..., 0] = 10.0  # x
    y[..., 1] = 100.0  # h
    y[..., 2] = 50.0  # V
    y[..., 3] = 1.2  # theta
    y[..., 4] = 2.0  # mass
    return Trajectory(t=t, y=y, layout=layout)


def test_trajectory_rejects_a_y_whose_k_does_not_match_t() -> None:
    layout = point_state(d=2)
    t = np.linspace(0.0, 1.0, 5)
    y = np.zeros((1, 4, layout.n_state))  # K=4, but t has K=5
    with pytest.raises(ConfigError):
        Trajectory(t=t, y=y, layout=layout)


def test_trajectory_rejects_a_y_whose_last_axis_does_not_match_the_layout() -> None:
    layout = point_state(d=2)  # n_state == 5
    t = np.linspace(0.0, 1.0, 4)
    y = np.zeros((1, 4, 3))  # wrong n_state, must raise rather than silently broadcasting
    with pytest.raises(ConfigError):
        Trajectory(t=t, y=y, layout=layout)


def test_trajectory_rejects_an_aux_array_with_the_wrong_shape() -> None:
    # Code review finding: aux arrays were not shape-checked at all, contradicting the stated
    # design goal ("a Trajectory built with mismatched shapes raises rather than silently
    # broadcasting") for every OTHER field.
    layout = point_state(d=1)
    t = np.linspace(0.0, 1.0, 4)
    y = np.zeros((2, 4, layout.n_state))
    with pytest.raises(ConfigError):
        Trajectory(t=t, y=y, layout=layout, aux={"mach_warning": np.zeros((2, 5))})  # wrong K


def test_trajectory_accepts_an_aux_array_shaped_like_the_ensemble_and_step_axes() -> None:
    layout = point_state(d=1)
    t = np.linspace(0.0, 1.0, 4)
    y = np.zeros((2, 4, layout.n_state))
    traj = Trajectory(t=t, y=y, layout=layout, aux={"mach_warning": np.zeros((2, 4))})
    assert traj.aux["mach_warning"].shape == (2, 4)


def test_trajectory_rejects_a_non_1d_time_array() -> None:
    layout = point_state(d=1)
    t = np.zeros((4, 1))
    y = np.zeros((1, 4, layout.n_state))
    with pytest.raises(ConfigError):
        Trajectory(t=t, y=y, layout=layout)


def test_altitude_accessor_reads_the_h_column_not_a_raw_index() -> None:
    traj = _make_d2_trajectory()
    np.testing.assert_allclose(traj.altitude, 100.0)


def test_speed_accessor_reads_the_v_column() -> None:
    traj = _make_d2_trajectory()
    np.testing.assert_allclose(traj.speed, 50.0)


def test_accessors_preserve_the_ensemble_axis_for_n_greater_than_1() -> None:
    traj = _make_d2_trajectory(n_members=3, n_steps=4)
    assert traj.altitude.shape == (3, 4)
    assert traj.speed.shape == (3, 4)


def test_accessors_work_for_a_single_member_trajectory() -> None:
    traj = _make_d2_trajectory(n_members=1, n_steps=4)
    assert traj.altitude.shape == (1, 4)


@pytest.mark.parametrize("d", [1, 2, 3])
def test_altitude_and_speed_accessors_hold_for_every_point_dimension(d: int) -> None:
    # "accessor correctness for the point layout at d = 1, 2, 3" — altitude (h) and speed (V) are
    # present in every point-layout dimension, unlike theta (see the flight_path_angle tests).
    layout = point_state(d=d)
    t = np.linspace(0.0, 1.0, 3)
    y = np.zeros((1, 3, layout.n_state))
    y[..., layout.slices["h"]] = 250.0
    y[..., layout.slices["V"]] = 75.0
    traj = Trajectory(t=t, y=y, layout=layout)
    np.testing.assert_allclose(traj.altitude, 250.0)
    np.testing.assert_allclose(traj.speed, 75.0)


def test_flight_path_angle_reads_the_stored_theta_column_at_d2() -> None:
    traj = _make_d2_trajectory()
    np.testing.assert_allclose(traj.flight_path_angle, 1.2)


def test_flight_path_angle_reads_the_stored_theta_column_at_d3() -> None:
    layout = point_state(d=3)
    t = np.linspace(0.0, 1.0, 4)
    y = np.zeros((1, 4, layout.n_state))
    y[..., layout.slices["theta"]] = 0.7
    traj = Trajectory(t=t, y=y, layout=layout)
    np.testing.assert_allclose(traj.flight_path_angle, 0.7)


def test_flight_path_angle_is_the_synthesised_constant_pi_over_2_at_d1() -> None:
    # Sec5.4.1: d=1 vertical ascent drops the dtheta/dt equation; theta == pi/2 identically and
    # is never a stored state column.
    layout = point_state(d=1)
    t = np.linspace(0.0, 1.0, 4)
    y = np.zeros((2, 4, layout.n_state))
    traj = Trajectory(t=t, y=y, layout=layout)
    assert "theta" not in layout.slices
    np.testing.assert_allclose(traj.flight_path_angle, np.pi / 2)
    assert traj.flight_path_angle.shape == (2, 4)


def test_to_dict_round_trips_through_json_and_rebuilds_an_equal_trajectory() -> None:
    traj = _make_d2_trajectory(n_members=2, n_steps=3)
    payload = json.loads(json.dumps(traj.to_dict()))

    rebuilt_layout = point_state(d=payload["layout"]["d"])
    rebuilt = Trajectory(
        t=np.array(payload["t"]),
        y=np.array(payload["y"]),
        layout=rebuilt_layout,
        aux={k: np.array(v) for k, v in payload["aux"].items()},
    )
    np.testing.assert_allclose(rebuilt.t, traj.t)
    np.testing.assert_allclose(rebuilt.y, traj.y)
    assert rebuilt.layout == traj.layout


def test_equal_trajectories_with_array_fields_compare_equal_without_crashing() -> None:
    # Code review finding: the dataclass-default __eq__ does `(t, y, ...) == (t, y, ...)` as a
    # tuple comparison, and `self.y == other.y` for a multi-element ndarray raises ValueError
    # ("truth value of an array... is ambiguous") instead of ever reaching a bool.
    traj_a = _make_d2_trajectory(n_members=2, n_steps=3)
    traj_b = _make_d2_trajectory(n_members=2, n_steps=3)
    assert traj_a == traj_b


def test_trajectories_with_different_y_compare_unequal() -> None:
    traj_a = _make_d2_trajectory(n_members=1, n_steps=3)
    traj_b = _make_d2_trajectory(n_members=1, n_steps=3)
    traj_b.y[0, 0, 0] += 1.0
    assert traj_a != traj_b


def test_trajectory_is_explicitly_unhashable() -> None:
    # It holds numpy arrays and a dict (`aux`) — "frozen" means immutable interface, not
    # hashable value. A silent, misleading hash (e.g. identity-based) would be worse than a
    # clear TypeError.
    traj = _make_d2_trajectory()
    with pytest.raises(TypeError):
        hash(traj)


def test_to_dict_includes_aux_arrays_json_safely() -> None:
    layout = point_state(d=1)
    t = np.linspace(0.0, 1.0, 3)
    y = np.zeros((1, 3, layout.n_state))
    traj = Trajectory(t=t, y=y, layout=layout, aux={"mach_warning": np.array([[0, 0, 1]])})
    payload = json.loads(json.dumps(traj.to_dict()))
    assert payload["aux"]["mach_warning"] == [[0, 0, 1]]
