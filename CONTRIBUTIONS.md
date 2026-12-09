# MuralGuard AI — Individual Contribution and Implementation Evidence

**Course:** BITS Pilani WILP — Conversational AI (S1-26_AIMLCZG521)  
**Assignment:** Assignment 1 — Phase I  
**Group:** 41  
**Project:** MuralGuard AI — Public-Mural Conservation and Materials-Approval Coordinator  
**Repository:** https://github.com/aksinghhyd/MuralGuard-AI-Group-41

## Contribution statement

The team has confirmed that all four members implemented their respective technical modules. The module ownership below follows the Group 41 allocation and is mapped to the project files, implemented behavior and test evidence available in the project record.

The challenge-and-resolution entries describe technical problems addressed by the implementation and verified by the available tests. They are written as implementation evidence, not as invented personal anecdotes. Each member should be prepared to explain and demonstrate their own work during the individual assessment.

## Individual contribution matrix

| Member | Registration number | Technical ownership | Implementation files and behavior evidenced | Technical challenge addressed and implementation response | Evidence available |
|---|---|---|---|---|---|
| **AMIT KUMAR SINGH** | 2025aa05534 | Streamlit application, conversation management and integration | `app.py`; `src/conversation_manager.py`. Conversational routing across mural lookup, compatibility checks, treatment proposals, inspection records, approvals and treatment evaluation; multi-turn context and chat-history handling. | **Challenge:** Maintain useful conversational context while handling incomplete, ambiguous, unsupported and sequential requests. **Implementation response:** Conversation state/history and context-aware handling allow follow-up requests to reuse the relevant mural/treatment context; unsupported requests and unknown records return a recoverable response rather than crashing. | `tests/test_conversation_manager.py` (multi-turn, context retention, context reference, unsupported request and recovery tests); `tests/test_d4_acceptance.py` (multi-turn and edge scenarios); application screenshots `D4-01` and `D4-03`; full test run `D4-04`. |
| **PALADI S G VENKATA VIJAY** | 2025ab05193 | SQLite persistence, database setup and mural management | `src/database.py`; `src/mural_manager.py`. Database/table initialization and mural registration, retrieval, listing and condition updates. | **Challenge:** Keep mural records persistent and validate identifiers/condition data while ensuring tests do not contaminate one another through a shared database. **Implementation response:** Database setup is exercised independently; mural operations cover existing and unknown records, listing, record creation and condition updates, with invalid condition input rejected. | `tests/test_database_setup.py`; `tests/test_mural_manager.py` (record retrieval, missing record, listing, creation, condition update and invalid condition); `tests/conftest.py` (temporary SQLite test database fixture); full test run `D4-04`; mural lookup screenshot `D4-03`. |
| **THOTAPALLI VENKATA SRINIVAS KALYAN** | 2025ab05020 | Material catalogue and documented compatibility validation | `src/material_validator.py`. Material registration/listing, compatibility-rule handling and compatibility decisions. | **Challenge:** Avoid treating absent or incomplete compatibility evidence as proof that a treatment material is safe. **Implementation response:** Compatibility outcomes distinguish compatible, incompatible and unknown; duplicate/unregistered materials and invalid status values are rejected or handled explicitly, and a missing documented source does not become an approval. | `tests/test_material_validator.py` (compatible, incompatible, unknown, unregistered material, duplicate material and invalid status cases); `tests/test_treatment_manager.py` (blocking when compatibility/source is missing); screenshot `D4-02`; full test run `D4-04`. |
| **AMIT KUMAR** | 2025aa05856 | Approval records, treatment proposals and treatment eligibility | `src/approval_manager.py`; `src/treatment_manager.py`. Approval creation/update/listing, treatment creation and prerequisite evaluation. | **Challenge:** Ensure a treatment cannot proceed on stale, mismatched, missing or rejected approval evidence, and prevent re-evaluation from incorrectly overwriting a completed treatment state. **Implementation response:** Eligibility checks use the latest matching approval, normalize approval-type matching, validate required-approval configuration, preserve in-progress/completed status appropriately, and block missing/rejected approvals, missing inspection evidence and incompatible/unknown material evidence. | `tests/test_approval_manager.py`; `tests/test_treatment_manager.py` (latest approval, case/space-insensitive type matching, missing/rejected approvals, inspection evidence, compatibility source, invalid configuration and status preservation); full test run `D4-04`. |

## Shared implementation and test evidence

The available terminal screenshot records **65 tests collected and 65 passed in 2.46 seconds**. The D4 acceptance suite contains 13 named tests: 8 scenario tests and 5 negative/edge tests. The supplied evidence also includes application transcripts/screenshots for help, compatibility outcomes and mural retrieval, plus Git commit/push output.

Relevant evidence files included in the report package:

- `report/screenshots/D4-01_application_help_and_supported_functions.png`
- `report/screenshots/D4-02_compatible_and_incompatible_material_checks.png`
- `report/screenshots/D4-03_mural_retrieval_context_and_unknown_records.png`
- `report/screenshots/D4-04_full_pytest_run_65_passed.png`
- `report/screenshots/D4-05_git_commit_and_push.png`
- `evidence/D4_EVIDENCE_LOG.md`
- `docs/ARCHITECTURE.md`
- `docs/DATA_MODEL.md`
- `docs/DESIGN_DECISIONS.md`
- `docs/D4_TEST_PLAN.md`

## Git evidence and attribution limitation

The supplied terminal screenshots demonstrate group-level commits and successful pushes to the Group 41 repository. Visible commit subjects include:

- `Isolate tests with temporary SQLite databases`
- `Add D4 acceptance tests and improve error handling`
- `Add Phase I architecture and design documentation`
- `Improve Git ignore rules for databases and test artifacts`

These records establish repository activity, but the screenshots do not establish which individual authored each commit. Therefore, this document does **not** assign those commits to particular members. If the assessor requires per-member commit attribution, use the repository's GitHub commit history to identify the actual author and SHA for each member; do not infer authorship from module ownership.

## Individual demonstration record

The assignment requires each member to identify themselves, explain their module, show their own files/functions, run or test their implementation, and discuss a genuine technical challenge and its resolution.

| Member | Individual module demonstration | Recording timestamp |
|---|---|---|
| AMIT KUMAR SINGH | Demonstrate `app.py` and `src/conversation_manager.py`; run at least one multi-turn conversation and explain context handling/recovery. | To be entered from the final recording |
| PALADI S G VENKATA VIJAY | Demonstrate `src/database.py` and `src/mural_manager.py`; register/retrieve/update a mural and explain test database isolation. | To be entered from the final recording |
| THOTAPALLI VENKATA SRINIVAS KALYAN | Demonstrate `src/material_validator.py`; show compatible, incompatible and unknown compatibility outcomes. | To be entered from the final recording |
| AMIT KUMAR | Demonstrate `src/approval_manager.py` and `src/treatment_manager.py`; show treatment blocking and eligibility behavior for approval/evidence prerequisites. | To be entered from the final recording |

**Final Microsoft Stream URL:** Add after recording upload and access-permission testing.  
**Note:** The timestamps and final recording URL cannot be completed until the recording exists. The table above provides the precise demonstration scope for each member.

## Submission integrity note

This matrix documents the agreed module ownership and implementation behaviors supported by the supplied code/test names and screenshots. It does not claim that unobserved individual commits, presentation timestamps, personal anecdotes or external-environment demonstrations have been verified. Each member should review the entry bearing their name and be able to explain and run the listed implementation during assessment.
