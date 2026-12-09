# MuralGuard AI — Stage 6 Documentation Package

This package contains documentation files for the current Phase I implementation.

## Files

- `docs/ARCHITECTURE.md` — high-level/component architecture, user-to-response pipeline, data flow, state handling and technology choices.
- `docs/DESIGN_DECISIONS.md` — design decisions, rationale, trade-offs and deferred capabilities.
- `docs/DATA_MODEL.md` — SQLite schema, relationships and module interfaces.

## Installation into the project

Copy the three Markdown files from this package's `docs` folder into the `docs` folder in the MuralGuard project. If the project does not yet contain a `docs` folder, create it in the project root.

Expected project layout:

```text
Assignment 1_Group 41_11 Dec/
├── app.py
├── src/
├── tests/
├── data/
├── evidence/
└── docs/
    ├── ARCHITECTURE.md
    ├── DESIGN_DECISIONS.md
    └── DATA_MODEL.md
```

These are documentation additions; they do not change Python source code, database schema, application behavior or test cases.

## Validation checklist

1. Open each Markdown file and verify that the module names match the current repository.
2. Confirm the current source code still matches the documented functions and state fields.
3. Run `pytest -v` from the project root.
4. Run `streamlit run app.py` and verify the application still starts.
5. Commit the documentation files to the same Group 41 repository.

## Important accuracy notes

- Phase I uses deterministic keyword/regular-expression routing, not an LLM.
- SQLite is the local persistence layer.
- The compatibility catalogue and demonstration records are synthetic.
- The default approval types are example workflow roles, not real-world regulatory requirements.
- Treatment `eligible` means configured software prerequisites passed; it is not conservation certification or authorization for physical work.
- Update the documentation if the code changes. Do not describe proposed Phase II capabilities as implemented Phase I features.
