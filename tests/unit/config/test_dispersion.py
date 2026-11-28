"""config/dispersion.py: Dispersion — per-field distributions for Monte Carlo (§5.1's own
example): `{"vehicle.dry_mass": {"normal": [m, sigma]}}`.
"""

from rocket_physics.config.dispersion import Dispersion


def test_dispersion_holds_a_field_path_to_distribution_mapping() -> None:
    dispersion = Dispersion.model_validate({"fields": {"vehicle.dry_mass": {"normal": [5.0, 0.1]}}})
    assert dispersion.fields["vehicle.dry_mass"] == {"normal": [5.0, 0.1]}


def test_dispersion_defaults_to_no_dispersed_fields() -> None:
    assert Dispersion.model_validate({}).fields == {}


def test_dispersion_round_trips_through_a_plain_dict() -> None:
    dispersion = Dispersion.model_validate(
        {"fields": {"motor.propellant_mass": {"uniform": [0.45, 0.55]}}}
    )
    round_tripped = Dispersion.model_validate(dispersion.model_dump())
    assert round_tripped == dispersion
