# MuralGuard AI
## Public-Mural Conservation and Materials-Approval Coordinator

**BITS Pilani WILP — Conversational AI (S1-26_AIMLCZG521)**  
**Assignment 1 — Phase I | Group 41**

MuralGuard AI is a local Streamlit conversational prototype for managing synthetic mural records, inspection observations and evidence references, a material catalogue and documented compatibility rules, treatment proposals, and approval workflow records.

It provides workflow decision support only. It does **not** certify conservation materials, replace conservation specialists, authenticate evidence, or authorize physical restoration.

## Phase I technology

- Python 3.11
- Streamlit
- SQLite
- Pandas
- Pydantic
- pytest
- Deterministic keyword/regular-expression routing and rule-based domain services

Phase I does not use an LLM, RAG pipeline, vector database, image diagnosis, or external approval integration.

## Repository structure

```text
.
├── app.py
├── src/
│   ├── database.py
│   ├── conversation_manager.py
│   ├── mural_manager.py
│   ├── material_validator.py
│   ├── inspection_manager.py
│   ├── approval_manager.py
│   ├── treatment_manager.py
│   └── seed_data.py
├── tests/
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DATA_MODEL.md
│   ├── DESIGN_DECISIONS.md
│   └── D4_TEST_PLAN.md
├── evidence/
├── report/
├── requirements.txt
├── .env.example
└── CONTRIBUTIONS.md
```

## Setup on Windows using Anaconda

Open Anaconda Prompt or Command Prompt:

```bat
conda create -n muralguard python=3.11 -y
conda activate muralguard
cd "C:\path\to\Assignment 1_Group 41_11 Dec"
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If the environment already exists, activate it and install any missing dependencies:

```bat
conda activate muralguard
pip install -r requirements.txt
```

## Initialise and run

The application initialises the SQLite schema and seeds synthetic demonstration mural records through its startup path.

```bat
streamlit run app.py
```

Open the local URL printed by Streamlit (normally `http://localhost:8501`). If port 8501 is occupied, Streamlit may select another port.

## Example conversational inputs

```text
help
list murals
show M-101
check compatibility for M-101 using limewash
check compatibility for M-101 using acrylic_paint
propose treatment
record inspection
record approval
show approvals for treatment 1
evaluate treatment 1
```

Some workflows are guided and request required fields over multiple turns. Use the treatment identifier returned by the application rather than assuming a fixed identifier.

## Run automated tests

From the project root with the `muralguard` environment active:

```bat
pytest -v
```

The uploaded Phase I project snapshot contains 65 collected tests. The terminal evidence supplied with the project records **65 passed in 2.46s** (Python 3.11.18 / pytest 9.2.0). Re-run the suite on the final submission snapshot and retain the actual output; do not copy the historical result if the final run differs.

For the D4 acceptance tests only:

```bat
pytest -v tests/test_d4_acceptance.py
```

## Evidence and report

- `docs/ARCHITECTURE.md` — system components, pipeline and data flow.
- `docs/DATA_MODEL.md` — SQLite tables and module interfaces.
- `docs/DESIGN_DECISIONS.md` — technology/design rationale and limitations.
- `docs/D4_TEST_PLAN.md` — acceptance and edge-case test plan.
- `evidence/` — submitted screenshots and D4 evidence log.
- `report/` — report and supporting screenshots.

## Data and safety boundaries

- Demonstration mural, material, compatibility, inspection and approval records are synthetic.
- Compatibility results are based only on configured demonstration rules.
- `eligible` means configured software prerequisites passed; it is not professional conservation approval.
- Evidence references are recorded as strings; the prototype does not authenticate or inspect the referenced evidence.
- The local SQLite application is not a production multi-user service and does not provide production authentication or role-based authorization.
- Dialogue state is held in the active Streamlit session; persisted conversation history is separate from semantic long-term memory.

## Testing and evidence

Run the complete automated suite from the repository root:

```bat
conda activate muralguard
python -m pytest -v
```

The supplied test evidence records **65 passed** in the full suite, including 13 D4 acceptance tests (8 scenario tests and 5 negative/edge tests). Re-run the suite against the exact final commit before submission and retain the output.

| Evidence | Repository location |
|---|---|
| Application screenshots | `evidence/screenshots/` |
| BITS Prayogshala execution screenshot | `evidence/Prayogshala/03_Prayogshala_Test_Results.jpg` |
| D4 evidence log | `evidence/D4_EVIDENCE_LOG.md` |
| Technical report and report screenshots | `report/` and `report/screenshots/` |
| D4 test plan | `docs/D4_TEST_PLAN.md` |

The archive includes selected application screenshots and test-run evidence. It does **not** include a separate folder of full conversational transcript files; refer to the report and recording, and add transcript files if required by the final submission instructions.

## Team contributions

See [`CONTRIBUTIONS.md`](CONTRIBUTIONS.md) for the four module owners, implementation evidence, technical challenges, and the recorded individual video time ranges. Per-member commit attribution is not asserted because the supplied evidence does not establish authorship for each commit.

## Reproducibility notes

Use Python 3.11 and install the dependencies from `requirements.txt`. Do not commit personal credentials, real personal data, private evidence, virtual environments, cache folders, or local runtime database files unless the team deliberately intends to distribute a clean synthetic demonstration database.

## References and AI-use acknowledgement

The project design and implementation are documented in `docs/`. The technical report cites the BITS assignment handout and course handout. The team must verify the AI-use acknowledgement against the tools actually used and the course disclosure requirements, and ensure all four members understand and can explain the submitted implementation.
