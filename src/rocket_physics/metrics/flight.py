"""`metrics/flight.py` -- L3: pure `Trajectory -> number` functions (§7). `apogee`,
`apogee_time`, `rail_exit_speed`, each individually testable -- this is v1's single 20.7 KB
`flight_stats.py`, split by concern from the start.
"""

from __future__ import annotations

import numpy as np

from rocket_physics.types.trajectory import Trajectory


def apogee(trajectory: Trajectory) -> np.ndarray:
    """Maximum altitude reached, per ensemble member -- shape `(N,)`."""
    return np.max(trajectory.altitude, axis=-1)


def apogee_time(trajectory: Trajectory) -> np.ndarray:
    """The time of `apogee`, per ensemble member -- shape `(N,)`."""
    index = np.argmax(trajectory.altitude, axis=-1)
    return trajectory.t[index]


def rail_exit_speed(trajectory: Trajectory, rail_length: float) -> np.ndarray:
    """Speed at the moment the vehicle has travelled `rail_length` of arc length along its own
    heading, per ensemble member -- shape `(N,)`.

    M1 has no rail-constrained phase of its own (that is an M2 feature, §5.4's M2 row): the
    vehicle's attitude already equals its velocity direction from `t=0` (angle of attack
    identically zero, §5.4.1), so the arc length travelled -- the trapezoidal integral of speed
    over time -- is the best available proxy for "distance up the rail" in this model, not an
    exact rail-exit detection (a real rail-exit *event*, refined via `numerics/events.py`'s
    bisection, is a later ticket's job once a model actually constrains rail motion). A member
    whose arc length never reaches `rail_length` (e.g. a too-short or no-thrust run) reports the
    speed at its last sample rather than raising -- consistent with §10's "never raise on
    out-of-domain input".
    """
    speed = trajectory.speed  # (N, K)
    dt = np.diff(trajectory.t)  # (K-1,)
    step_lengths = 0.5 * (speed[:, :-1] + speed[:, 1:]) * dt  # trapezoidal rule, (N, K-1)
    arc_length = np.concatenate(
        [np.zeros((speed.shape[0], 1)), np.cumsum(step_lengths, axis=-1)], axis=-1
    )  # (N, K), arc_length[:, 0] == 0

    result = np.empty(speed.shape[0])
    for member in range(speed.shape[0]):
        reached = np.flatnonzero(arc_length[member] >= rail_length)
        index = int(reached[0]) if reached.size else speed.shape[1] - 1
        result[member] = speed[member, index]
    return result
