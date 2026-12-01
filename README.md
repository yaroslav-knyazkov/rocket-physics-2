# rocket-physics

A pure, importable Python library for rocket trajectory and stability simulation, control
implementation and optimization. It has no command-line interface, no console entry point, and no
application shell: it is a dependency, consumed by run files and projects that live in separate
repositories.

## Status — Stage 1

**Currently implemented:** point-mass gravity-turn dynamics model (M1), `linear_burn` thrust-based
mass model, essential numerics (vectorised RK4 integrator with event detection), configuration
validation (pydantic v2), and the public API surface for model registration, simulation execution and
result inspection. The API is stable and usable.

**Not yet implemented:** 2D rigid-body dynamics (M2) and full 6-DOF dynamics (M3), sensitivity
analysis, parameter sweep and ensemble simulations beyond stub definitions, trajectory optimization,
and cross-validation against other codes. These are deferred to later stages.

## Install

```bash
# Minimal install (required dependencies only)
uv add rocket-physics

# Or during development, install from a checkout in editable mode
uv pip install -e .

# Optional: plotting and reporting (matplotlib)
uv pip install -e ".[plots]"
```

For consumers developing against this package (e.g., in `fx27`), use editable install:

```bash
# In the consumer's project venv
uv pip install -e /path/to/rocket-physics/checkout
```

## Usage

The public surface lives in `rocket_physics.api`. Here's a minimal example:

```python
from rocket_physics.api import list_models, list_simulations, run_simulation, validate

# List available models
models = list_models()
print(models)  # [ModelInfo(family='mass', name='linear_burn', ...)]

# Configure a scenario (dict or pydantic model)
config = {
    "vehicle": {
        "empty_mass_kg": 2.5,
        "motor_initial_mass_kg": 0.72,
        "reference_area_m2": 0.0053,
        "center_of_gravity_m": 0.195,
        "inertia_xyz_kg_m2": [0.001, 0.001, 0.0001],
    },
    "propulsion": {"thrust_model": "constant", "thrust_N": 300.0, "burn_time_s": 3.5},
    "environment": {"gravity_model": "constant", "wind_model": "zero"},
    "control": {"attitude_model": "fixed", "pitch_angle_deg": 0.0},
    "site": {"elevation_m": 0.0},
}

# Validate the configuration
scenario = validate(config)

# Run a flight simulation
result = run_simulation("flight", scenario)

# Access trajectory, metadata, provenance
print(result.trajectory.time)        # NumPy array, shape (N_steps,)
print(result.trajectory.position)    # shape (3, N_steps)
print(result.provenance.model_names) # which models were used
```

For more context, see the physics documentation in `dev/docs/latex/models/` (LaTeX) and the
architecture guide in `dev/docs/architecture-stage1.md`.

## Running tests

```bash
# Default suite (excludes performance, crosscheck, and validation markers)
uv run pytest

# Include fx27 validation tests
uv run pytest -m validation

# Include differential tests against rocket-physics v1 (if available)
uv run pytest -m crosscheck

# Performance budget tests (opt-in, excluded by default)
uv run pytest -m perf
```

**Note:** Use `uv run pytest`, not `pytest` alone — the project is managed by uv, which ensures
dependencies and Python version are correct.

## Documentation

**Physics:** The equations of motion, model assumptions, and numerical methods are derived in
`dev/docs/latex/` as a LaTeX document. Start at `dev/docs/latex/main.tex` or build with
`make -C dev/docs/latex/`.

**Code–docs coupling:** Every equation meant for implementation carries a `\label{eq:...}` in the LaTeX,
and each implementing function has an `Implements: eq:...` docstring. The script `tools/check_model_docs.py`
(run as a test) verifies that code and LaTeX stay in sync — if you write a LaTeX equation and don't mark
it `\simtodo` or implement it, the test fails.

**Architecture and tickets:** `dev/docs/` also holds the stage-by-stage build plan
(`task-stage1.md`), architectural decisions (`architecture-stage1.md`), and decision records
(`adr/`) — process artifacts, alongside the `latex/` product document.

## For consumers

If you are using this package from another project (`fx27` or similar):

1. Install via editable path (`uv pip install -e …`).
2. Import from `rocket_physics.api`: `list_models`, `list_simulations`, `validate`, `run_simulation`,
   `register_model` (to extend with your own models).
3. Pass configurations as dicts (automatically validated to `Scenario`) or pre-validated `Scenario`
   objects.
4. All physics is deterministic and pure: no I/O, no global state, no randomness by default.

## For contributors

1. Clone the repository and ensure Python ≥3.12 is available.
2. Install the development dependencies: `uv sync`.
3. Run tests: `uv run pytest`.
4. All code changes must include tests; use `hypothesis` for property-based tests on invariants.
5. If you add or modify an equation, update `dev/docs/latex/models/<family>.tex` first, then update
   the code, then run `uv run pytest tests/test_model_docs.py` to ensure they stay in sync.

## License

MIT
