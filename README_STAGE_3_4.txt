# MuralGuard AI – Stage 3.4

Copy the two `src` files into your project's `src` folder and the two test files into `tests`.

No changes to `database.py` or `material_validator.py` are required.

The default demonstration approval roles are `conservation_specialist` and `project_authority`.
They are configurable example workflow roles, not real-world regulatory requirements.

Run from the project root with the `muralguard` environment active:

    pytest -v tests/test_approval_manager.py
    pytest -v tests/test_treatment_manager.py
    pytest -v

Eligibility is a deterministic software workflow result, not a real-world conservation certification.
