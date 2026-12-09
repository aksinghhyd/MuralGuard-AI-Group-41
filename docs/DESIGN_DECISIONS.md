# MuralGuard AI — Design Decisions and Rationale (Phase I)

## 1. Decision summary

This document records the principal implementation choices visible in the Phase I project code and explains their rationale and trade-offs.

| ID | Decision | Rationale | Trade-off / limitation |
|---|---|---|---|
| ADR-01 | Use Streamlit for the interface. | Enables a browser-based chat prototype with minimal frontend code and supports rapid demonstration. | UI and application session handling are coupled to the Streamlit runtime; this is not a separate frontend/backend deployment. |
| ADR-02 | Use SQLite for persistence. | The project needs structured records and a reproducible local database without a separate database server. | Suitable for a local prototype; production multi-user concurrency, access control and centralized operations are outside scope. |
| ADR-03 | Use deterministic keyword/regex routing instead of an LLM. | The Phase I command set is bounded and the workflow contains decisions that must be transparent and repeatable. | Natural-language flexibility is limited; paraphrases outside the implemented patterns may not be understood. |
| ADR-04 | Keep domain logic in dedicated Python modules. | Separates mural, material, inspection, approval and treatment responsibilities from conversation orchestration. | Requires explicit service interfaces and coordinated changes when the data model changes. |
| ADR-05 | Make unknown compatibility a distinct result. | Absence of a compatibility rule must not be interpreted as proof of compatibility. | The rule catalogue must be maintained; incomplete synthetic data produces an `unknown` result. |
| ADR-06 | Block treatment eligibility when mandatory prerequisites are missing or failed. | Prevents the prototype from presenting an incomplete workflow as eligible. | The configured rules are workflow checks only and do not establish real-world conservation suitability. |
| ADR-07 | Require approval evidence for an approved decision. | An approval status without a supporting evidence reference is incomplete in this workflow. | The prototype stores references and text; it does not verify the authenticity of the underlying evidence. |
| ADR-08 | Maintain both active dialogue state and a persisted transcript. | Active state supports guided multi-turn workflows; transcript persistence supports session history. | The transcript is not a semantic memory store and does not automatically restore pending fields in a new session. |
| ADR-09 | Use synthetic demonstration data. | Allows repeatable tests and demonstrations without using unauthorized or sensitive records. | Demonstration outcomes cannot be generalized to real murals, materials or conservation projects. |
| ADR-10 | Use pytest for automated verification. | Makes domain and conversational behaviors repeatable and provides visible test evidence. | Passing tests only verifies covered cases; manual browser testing is still required. |

## 2. Detailed decisions

### ADR-01 — Streamlit interface

**Context:** The project requires an executable conversational interface for Phase I.

**Decision:** Use Streamlit as the browser-facing interface, with a chat input and displayed user/assistant messages.

**Consequences:** The application can be launched with `streamlit run app.py`. The UI is intentionally lightweight. It is suitable for the demonstration scope, but it is not a production web architecture with a separately deployed frontend and API service.

### ADR-02 — SQLite persistence

**Context:** The application must retain mural, material, treatment, approval and conversation records.

**Decision:** Use SQLite through Python's `sqlite3` module. The database is stored at `data/muralguard.db`. Connections enable foreign-key enforcement and return rows through `sqlite3.Row`.

**Consequences:** The application remains easy to run locally and does not require a database server. The project does not currently provide production-grade database administration, authentication, concurrent-user controls or backup orchestration.

### ADR-03 — Deterministic conversational routing

**Context:** The Phase I scope has a finite set of supported tasks and includes safety-sensitive workflow outcomes.

**Decision:** The conversation manager uses keyword/phrase checks, regular expressions for identifiers and registered-material matching. It routes requests to explicit Python services.

**Consequences:** The system's behavior is inspectable and reproducible, and critical decisions remain in deterministic code. The trade-off is reduced flexibility: unsupported wording may produce a clarification or fallback response. No LLM is used to infer compatibility or approval.

### ADR-04 — Separation of conversation and domain services

**Context:** The interface should not contain the database and workflow rules directly.

**Decision:** Keep conversation orchestration in `conversation_manager.py` and domain operations in dedicated modules such as `mural_manager.py`, `material_validator.py`, `approval_manager.py` and `treatment_manager.py`.

**Consequences:** Domain operations can be tested independently and reused by the conversation layer. The service functions return structured dictionaries or records that the conversation manager formats for the user.

### ADR-05 — Three-state compatibility result

**Context:** A material may have a documented compatible rule, a documented incompatible rule, or no rule.

**Decision:** `check_material_compatibility()` returns one of `compatible`, `incompatible` or `unknown`. The database stores only explicit `compatible` and `incompatible` rules; no matching rule is returned as `unknown`.

**Consequences:** Missing information is not silently converted into a positive result. The system can block eligibility when compatibility is unknown. The rule catalogue remains a synthetic demonstration dataset and must not be treated as professional conservation guidance.

### ADR-06 — Prerequisite-based treatment evaluation

**Context:** A treatment should not be marked eligible if configured checks are incomplete or failed.

**Decision:** `evaluate_treatment()` checks compatibility and its source reference, inspection evidence (enabled by default), and configured approval types. The default example roles are `conservation_specialist` and `project_authority`.

**Consequences:** The service returns `blocked` with a list of blockers when any check fails, and `eligible` only when all configured checks pass. These are application workflow statuses, not a professional or regulatory decision.

### ADR-07 — Approval evidence

**Context:** A status value alone may not be enough to make an approval record traceable.

**Decision:** The treatment evaluator requires a non-empty evidence reference for each required approval whose status is `approved`.

**Consequences:** An approval marked approved without an evidence reference remains a blocker. The prototype does not open or authenticate the evidence file; it checks that a reference string is recorded.

### ADR-08 — Dialogue state and transcript

**Context:** Multi-turn workflows need to remember answers supplied in earlier turns.

**Decision:** The conversation state dictionary stores `pending_action`, `pending_fields`, `last_mural_id` and `last_treatment_id`. Separately, user and assistant messages are written to `conversation_history` with a session identifier.

**Consequences:** Guided registration, treatment proposal, inspection and approval flows can collect fields across turns. Follow-up references can use the last mural or treatment within the active state. Persisted messages support transcript display/retrieval but are not a semantic memory system and do not automatically reconstruct pending workflow state after a new session.

### ADR-09 — Synthetic data and safety boundary

**Context:** The assignment requires authorized or synthetic datasets and prohibits unsupported claims.

**Decision:** Use synthetic mural/material/approval/inspection examples and visibly label the application as decision support.

**Consequences:** Demonstrations are safe and repeatable. The prototype cannot validate real-world material suitability, verify real approval authority, or authorize physical restoration.

### ADR-10 — Automated tests

**Context:** D4 requires scenario and negative/edge tests, including multi-turn context and graceful recovery.

**Decision:** Use pytest for module-level and conversational acceptance tests. The latest supplied full-suite screenshot reports 65 tests passed in 2.46 seconds on Python 3.11.18 / pytest 9.2.0.

**Consequences:** This is the recorded result for that run, not a guarantee that all possible inputs work. Re-run `pytest -v` against the final repository before submission and retain the new output.

## 3. Explicitly deferred capabilities

The following are not implemented in the current Phase I conversational path and must not be described as current features:

- LLM-based natural-language understanding or response generation;
- retrieval-augmented generation (RAG) over conservation documents;
- image-based mural-condition diagnosis;
- vector embeddings or a vector database;
- external approval-system integration;
- production authentication, role-based authorization or multi-user deployment;
- verification of the authenticity or content of evidence references.

These are potential areas for future development, subject to the approved Phase II scope.
