"""config/site.py: Site — latitude, longitude, elevation, rail_length, rail_azimuth,
rail_elevation (§5.1). All plain floats: no callables, no numpy arrays, no file paths.
"""

import pytest

from rocket_physics.config.site import Site
from rocket_physics.errors import ConfigError


def _make_site(**overrides: float) -> dict:
    data = {
        "latitude": 45.0,
        "longitude": -71.0,
        "elevation": 100.0,
        "rail_length": 3.0,
        "rail_azimuth": 90.0,
        "rail_elevation": 85.0,
    }
    data.update(overrides)
    return data


def test_a_well_formed_site_validates() -> None:
    site = Site.model_validate(_make_site())
    assert site.rail_length == 3.0


def test_site_rejects_a_latitude_outside_plus_minus_90() -> None:
    with pytest.raises(ConfigError):
        Site.validate(_make_site(latitude=120.0))


def test_site_rejects_a_non_positive_rail_length() -> None:
    with pytest.raises(ConfigError):
        Site.validate(_make_site(rail_length=0.0))


def test_site_to_dict_round_trips() -> None:
    site = Site.model_validate(_make_site())
    round_tripped = Site.model_validate(site.model_dump())
    assert round_tripped == site
