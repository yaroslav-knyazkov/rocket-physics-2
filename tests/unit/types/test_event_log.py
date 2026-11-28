"""EventLog: detected events with time, index, kind (§5.2).

Seam: constructing an EventLog from Event records and reading it back through to_dict().
"""

import json

import pytest

from rocket_physics.errors import ConfigError
from rocket_physics.types.trajectory import Event, EventLog


def test_event_accepts_one_of_the_six_declared_kinds() -> None:
    event = Event(time=12.5, index=0, kind="apogee")
    assert event.kind == "apogee"


def test_event_rejects_an_undeclared_kind() -> None:
    with pytest.raises(ConfigError):
        Event(time=1.0, index=0, kind="not_a_real_event")


def test_event_log_to_dict_round_trips_through_json() -> None:
    log = EventLog(
        events=(
            Event(time=0.3, index=0, kind="rail_exit"),
            Event(time=12.5, index=0, kind="apogee"),
        )
    )
    payload = json.loads(json.dumps(log.to_dict()))
    assert payload == {
        "events": [
            {"time": 0.3, "index": 0, "kind": "rail_exit"},
            {"time": 12.5, "index": 0, "kind": "apogee"},
        ]
    }


def test_event_log_defaults_to_empty() -> None:
    assert EventLog().events == ()
    assert EventLog().to_dict() == {"events": []}
