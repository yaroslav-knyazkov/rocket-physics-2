"""dynamics/frames.py: the rail-frame <-> point-layout angle conversion M1 needs (§5.4.1).

M1 has no separate rail phase of its own attitude (that is M2's "rail-constrained launch",
§5.4's M2 row) -- the vehicle's attitude already equals its velocity direction from t=0, so the
rail's own orientation (`Site.rail_elevation`/`rail_azimuth`, degrees) *is* the initial
theta0/psi0 (radians). This module is therefore a unit conversion, not a model.
"""

from __future__ import annotations

import math

from rocket_physics.dynamics.frames import (
    rail_azimuth_to_heading,
    rail_elevation_to_flight_path_angle,
)


def test_vertical_rail_gives_theta0_of_pi_over_2() -> None:
    assert rail_elevation_to_flight_path_angle(90.0) == math.pi / 2


def test_horizontal_rail_gives_theta0_of_zero() -> None:
    assert rail_elevation_to_flight_path_angle(0.0) == 0.0


def test_a_shallow_rail_angle_matches_the_degree_to_radian_conversion() -> None:
    assert rail_elevation_to_flight_path_angle(85.0) == math.radians(85.0)


def test_due_east_azimuth_gives_psi0_of_pi_over_2() -> None:
    assert rail_azimuth_to_heading(90.0) == math.pi / 2


def test_due_north_azimuth_gives_psi0_of_zero() -> None:
    assert rail_azimuth_to_heading(0.0) == 0.0
