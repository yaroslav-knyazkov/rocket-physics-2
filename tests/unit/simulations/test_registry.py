"""simulations/registry.py: name -> SimulationInfo (§7), the catalogue `api.list_simulations()`
wraps and `api.run_simulation(name, ...)` dispatches through. Mirrors `models/registry.py`'s
shape (RP-006) one level up, without the per-family grouping (a simulation name is already
unique).
"""

from __future__ import annotations

import pytest

from rocket_physics.errors import ConfigError
from rocket_physics.simulations.registry import (
    SimulationInfo,
    SimulationRegistry,
    register_builtin_simulations,
)


def _make_entry(name: str = "dummy") -> SimulationInfo:
    return SimulationInfo(name=name, title="Dummy", run=lambda scenario, registry, progress: None)


def test_register_then_get_returns_the_same_entry() -> None:
    registry = SimulationRegistry()
    entry = _make_entry()
    registry.register(entry)
    assert registry.get("dummy") is entry


def test_get_on_an_unknown_name_raises_config_error() -> None:
    registry = SimulationRegistry()
    with pytest.raises(ConfigError):
        registry.get("nope")


def test_registering_the_same_name_twice_raises() -> None:
    registry = SimulationRegistry()
    registry.register(_make_entry())
    with pytest.raises(ConfigError):
        registry.register(_make_entry())


def test_list_returns_every_registered_entry() -> None:
    registry = SimulationRegistry()
    registry.register(_make_entry(name="a"))
    registry.register(_make_entry(name="b"))
    assert {entry.name for entry in registry.list()} == {"a", "b"}


def test_an_empty_registry_has_no_entries() -> None:
    assert SimulationRegistry().list() == []


def test_register_builtin_simulations_populates_exactly_flight() -> None:
    registry = SimulationRegistry()
    register_builtin_simulations(registry)
    assert {entry.name for entry in registry.list()} == {"flight"}


def test_importing_the_registry_module_has_no_side_effects() -> None:
    import importlib

    import rocket_physics.simulations.registry as registry_module

    importlib.reload(registry_module)
    assert registry_module.SimulationRegistry().list() == []
