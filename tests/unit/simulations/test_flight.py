"""simulations/flight.py: `run_flight` -- the pure integration-point core (§7, RP-008). Returns
a `SimulationResult`; never writes (I2). Seam under test: `run_flight(layout, y0, t_grid, ...)`
taking already-resolved model callables -- `simulations.flight.run_flight_from_scenario` (one
layer up, exercised by `tests/unit/test_api.py`) is what resolves a `Scenario` into these.
"""

from __future__ import annotations

import json
import math

import numpy as np
import pytest

from rocket_physics.simulations.flight import run_flight
from rocket_physics.types.state import point_state

G = 9.80665


def _zero_thrust_drag_vacuum_kwargs(**overrides):
    kwargs = dict(
        gravity_magnitude=lambda h: np.full_like(np.asarray(h, dtype=float), G),
        thrust=lambda t: 0.0,
        drag=lambda t, v: 0.0,
        mass_flow_rate=lambda t: 0.0,
    )
    kwargs.update(overrides)
    return kwargs


def test_run_flight_returns_a_populated_simulation_result_for_a_vertical_launch() -> None:
    layout = point_state(d=1)
    y0 = np.array([[0.0, 50.0, 5.5]])  # h, V, mass
    t_grid = np.linspace(0.0, 10.0, 2001)
    result = run_flight(layout, y0, t_grid, **_zero_thrust_drag_vacuum_kwargs())

    assert result.trajectory.y.shape == (1, 2001, layout.n_state)
    assert result.metrics["apogee"] > 0.0
    assert result.metrics["apogee_time"] > 0.0


def test_run_flight_populates_provenance() -> None:
    layout = point_state(d=1)
    y0 = np.array([[0.0, 50.0, 5.5]])
    t_grid = np.linspace(0.0, 1.0, 11)
    result = run_flight(
        layout,
        y0,
        t_grid,
        seed=42,
        schema_version=7,
        model_selection={"gravity": "constant"},
        **_zero_thrust_drag_vacuum_kwargs(),
    )
    provenance = result.provenance
    assert provenance.package_version
    assert provenance.schema_version == 7
    assert provenance.seed == 42
    assert provenance.model_selection == {"gravity": "constant"}
    assert provenance.integrator_name == "FixedStepRK4"
    assert provenance.step_size == pytest.approx(0.1)


def test_run_flight_result_to_dict_round_trips_through_json() -> None:
    layout = point_state(d=1)
    y0 = np.array([[0.0, 50.0, 5.5]])
    t_grid = np.linspace(0.0, 1.0, 11)
    result = run_flight(layout, y0, t_grid, **_zero_thrust_drag_vacuum_kwargs())
    payload = json.loads(json.dumps(result.to_dict()))
    assert payload["trajectory"]["layout"]["kind"] == "point"
    assert payload["metrics"]["apogee"] == result.metrics["apogee"]
    assert payload["provenance"]["seed"] == result.provenance.seed


def test_run_flight_includes_rail_exit_speed_only_when_rail_length_is_given() -> None:
    layout = point_state(d=1)
    y0 = np.array([[0.0, 50.0, 5.5]])
    t_grid = np.linspace(0.0, 1.0, 11)

    without_rail = run_flight(layout, y0, t_grid, **_zero_thrust_drag_vacuum_kwargs())
    assert "rail_exit_speed" not in without_rail.metrics

    with_rail = run_flight(layout, y0, t_grid, rail_length=3.0, **_zero_thrust_drag_vacuum_kwargs())
    assert "rail_exit_speed" in with_rail.metrics


# -- D3 + I3: N identical members yield identical trajectories (determinism) --------------------


def test_n_identical_members_yield_n_identical_trajectories() -> None:
    layout = point_state(d=1)
    n_members = 100
    y0 = np.tile(np.array([[0.0, 50.0, 5.5]]), (n_members, 1))
    t_grid = np.linspace(0.0, 1.0, 101)
    result = run_flight(layout, y0, t_grid, **_zero_thrust_drag_vacuum_kwargs())

    assert result.trajectory.y.shape[0] == n_members
    for member in range(1, n_members):
        np.testing.assert_array_equal(result.trajectory.y[member], result.trajectory.y[0])


# -- d=1, d=2, d=3 agree for a purely vertical scenario ------------------------------------------


def test_d1_d2_d3_agree_on_altitude_and_speed_for_a_purely_vertical_scenario() -> None:
    t_grid = np.linspace(0.0, 1.0, 101)
    results = {}
    for d in (1, 2, 3):
        layout = point_state(d=d)
        y0 = np.zeros((1, layout.n_state))
        y0[0, layout.slices["h"]] = 0.0
        y0[0, layout.slices["V"]] = 50.0
        y0[0, layout.slices["mass"]] = 5.5
        if d >= 2:
            y0[0, layout.slices["theta"]] = math.pi / 2  # vertical: theta0 = pi/2
        # x0/y0/psi0 default to zero, which is what "purely vertical" means here.
        results[d] = run_flight(layout, y0, t_grid, **_zero_thrust_drag_vacuum_kwargs())

    h1, h2, h3 = (results[d].trajectory.altitude for d in (1, 2, 3))
    v1, v2, v3 = (results[d].trajectory.speed for d in (1, 2, 3))
    np.testing.assert_allclose(h1, h2, atol=1e-9)
    np.testing.assert_allclose(h1, h3, atol=1e-9)
    np.testing.assert_allclose(v1, v2, atol=1e-9)
    np.testing.assert_allclose(v1, v3, atol=1e-9)
