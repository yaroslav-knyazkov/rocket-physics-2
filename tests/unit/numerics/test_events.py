"""events.py: sign-change detection plus bisection refinement to a declared time tolerance (§10).
Events are recorded with the refined time, not the step time.

`refine_event_time` must call `event_fn` with the full ensemble-shaped batch, exactly like the
step-boundary detection call does (§4.2's own `EventFn` contract: "value has shape (N,)") —
code review finding: an earlier version called it with a single already-indexed member (shape
`(n_state,)`), which crashes any `event_fn` written against the documented batch contract (e.g.
`y[:, 0] - 0.5`).
"""

import numpy as np
import pytest

from rocket_physics.errors import ConfigError
from rocket_physics.numerics.events import detect_sign_changes, refine_event_time


def test_refine_event_time_converges_to_the_known_root_of_a_linear_event() -> None:
    # event_fn(t, y) = y[:, 0] - root, called with the FULL batch shape (N, n_state) at every
    # evaluation — exactly the shape a real event_fn is written against (D3).
    root = 3.0

    def event_fn(t: float, y: np.ndarray) -> np.ndarray:
        return y[:, 0] - root

    t_lo, t_hi = 2.0, 4.0
    y_lo = np.array([[1.0], [t_lo]])  # member 0 is a decoy; member 1 is the one with the root
    y_hi = np.array([[1.0], [t_hi]])
    refined = refine_event_time(event_fn, t_lo, t_hi, y_lo, y_hi, member_index=1, time_tol=1e-9)
    assert refined == pytest.approx(root, abs=1e-6)


def test_refine_event_time_only_cares_about_its_own_member_index() -> None:
    # Member 0 never crosses zero; member 1 does. Refining member 1 must not be affected by
    # member 0's values.
    def event_fn(t: float, y: np.ndarray) -> np.ndarray:
        return y[:, 0]

    t_lo, t_hi = 0.0, 1.0
    y_lo = np.array([[5.0], [-1.0]])
    y_hi = np.array([[5.0], [1.0]])
    refined = refine_event_time(event_fn, t_lo, t_hi, y_lo, y_hi, member_index=1, time_tol=1e-6)
    assert t_lo <= refined <= t_hi


def test_refine_event_time_rejects_a_bracket_with_no_sign_change() -> None:
    def event_fn(t: float, y: np.ndarray) -> np.ndarray:
        return y[:, 0]

    with pytest.raises(ConfigError):
        refine_event_time(
            event_fn, 0.0, 1.0, np.array([[1.0]]), np.array([[2.0]]), member_index=0, time_tol=1e-6
        )


def test_detect_sign_changes_flags_only_the_members_that_crossed_zero() -> None:
    values_lo = np.array([-1.0, 1.0, -2.0])
    values_hi = np.array([1.0, 1.0, -3.0])
    np.testing.assert_array_equal(detect_sign_changes(values_lo, values_hi), [True, False, False])
