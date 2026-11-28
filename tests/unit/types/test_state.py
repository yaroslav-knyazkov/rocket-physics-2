"""State: a layout descriptor (index names -> slices), not a per-step object (§5.2, §5.4).

Seam: the public factories (`point_state`, `planar_state`, `sixdof_state`) and the resulting
`State.slices` mapping that every `Trajectory` accessor is built on.
"""

import pytest

from rocket_physics.errors import ConfigError
from rocket_physics.types.state import planar_state, point_state, sixdof_state


def test_point_state_d1_is_vertical_ascent_with_no_theta_column() -> None:
    # §5.4.1: d=1 drops the dtheta/dt equation entirely; theta is not a stored state column.
    state = point_state(d=1)
    assert state.kind == "point"
    assert state.d == 1
    assert state.n_state == 3
    assert state.fields == (("h", 1), ("V", 1), ("mass", 1))
    assert "theta" not in state.slices


def test_point_state_d2_is_the_planar_gravity_turn() -> None:
    state = point_state(d=2)
    assert state.n_state == 5
    assert state.fields == (("x", 1), ("h", 1), ("V", 1), ("theta", 1), ("mass", 1))


def test_point_state_d3_adds_a_constant_heading_not_out_of_plane_motion() -> None:
    state = point_state(d=3)
    assert state.n_state == 7
    assert state.fields == (
        ("x", 1),
        ("y", 1),
        ("h", 1),
        ("V", 1),
        ("theta", 1),
        ("psi", 1),
        ("mass", 1),
    )


@pytest.mark.parametrize("bad_d", [0, 4, -1])
def test_point_state_rejects_an_out_of_range_dimension(bad_d: int) -> None:
    with pytest.raises(ConfigError):
        point_state(d=bad_d)


def test_slices_cover_the_vector_in_field_order_without_gaps_or_overlap() -> None:
    state = point_state(d=3)
    expected_starts = [0, 1, 2, 3, 4, 5, 6]
    for (name, _width), start in zip(state.fields, expected_starts, strict=True):
        assert state.slices[name] == slice(start, start + 1)


def test_planar_and_sixdof_are_placeholders_that_prove_the_mechanism_generalises() -> None:
    # §5.4: "do not invest in them" — only n_state/fields need to be correct.
    planar = planar_state()
    assert planar.kind == "planar"
    assert planar.n_state == 7
    assert planar.fields == (
        ("pos", 2),
        ("vel", 2),
        ("pitch", 1),
        ("pitch_rate", 1),
        ("mass", 1),
    )
    assert planar.slices["pos"] == slice(0, 2)
    assert planar.slices["vel"] == slice(2, 4)

    sixdof = sixdof_state()
    assert sixdof.kind == "6dof"
    assert sixdof.n_state == 14
    assert sixdof.slices["quat"] == slice(6, 10)
