# MuralGuard AI — System Architecture (Phase I)

**Course:** BITS Pilani WILP — Conversational AI  
**Project:** MuralGuard AI — Public-Mural Conservation and Materials-Approval Coordinator  
**Group:** 41  
**Version:** Phase I architecture documentation  
**Implementation style:** Deterministic conversational orchestration with rule-based domain services and SQLite persistence

## 1. Purpose and scope

MuralGuard AI is a Streamlit-based conversational prototype for managing synthetic mural records, inspection evidence, registered materials, documented compatibility rules, treatment proposals and workflow approvals.

The system helps a user retrieve records and check whether the configured workflow prerequisites for a proposed treatment have been recorded. It is a decision-support prototype. It does **not** certify conservation materials, replace a conservation specialist, or authorize physical restoration.

## 2. High-level architecture

```mermaid
flowchart TB
    U[User] --> UI[Streamlit user interface<br/>app.py]
    UI --> CM[Conversation orchestration<br/>conversation_manager.py]
    CM --> ROUTE[Deterministic intent and entity routing<br/>keyword rules and regular expressions]
    ROUTE --> MM[Mural management<br/>mural_manager.py]
    ROUTE --> MV[Material catalogue and compatibility<br/>material_validator.py]
    ROUTE --> IM[Inspection management<br/>inspection_manager.py]
    ROUTE --> AM[Approval management<br/>approval_manager.py]
    ROUTE --> TM[Treatment workflow evaluation<br/>treatment_manager.py]
    MM --> DB[(SQLite database<br/>muralguard.db)]
    MV --> DB
    IM --> DB
    AM --> DB
    TM --> DB
    CM --> DB
    CM --> RESP[Formatted conversational response]
    RESP --> UI
    UI --> U
```

**Figure 1.** High-level architecture of the Phase I implementation. The diagram describes the code modules and interactions currently represented in the project files. The application does not call an LLM or external model API in Phase I.

## 3. Component responsibilities

| Component | Responsibility | Main interfaces / behavior |
|---|---|---|
| `app.py` | Streamlit presentation layer; displays the application, chat input and chat messages. | Renders user input and assistant responses; maintains UI/session interaction. |
| `src/conversation_manager.py` | Orchestrates each conversation turn; identifies supported requests; manages pending guided workflows and context references. | `new_conversation_state()`, `handle_message(message, state, session_id)`, `get_chat_history(session_id)`. |
| `src/database.py` | Creates and opens the SQLite database; enables foreign-key enforcement; exposes table verification. | `get_connection()`, `initialize_database()`, `get_table_names()`. |
| `src/mural_manager.py` | Creates, retrieves, lists and updates mural records. | `add_mural()`, `get_mural()`, `list_murals()`, `update_mural_condition()`. |
| `src/material_validator.py` | Manages registered materials and compatibility rules; returns `compatible`, `incompatible` or `unknown`. | `add_material()`, `get_material()`, `list_materials()`, `add_compatibility_rule()`, `check_material_compatibility()`. |
| `src/inspection_manager.py` | Records inspection observations and their evidence reference. | `add_inspection()` is called by the conversation orchestrator. |
| `src/approval_manager.py` | Creates, updates and lists approval records associated with treatments. | `create_approval()`, `update_approval()`, `list_approvals()`. |
| `src/treatment_manager.py` | Creates and retrieves proposed treatments; evaluates configured compatibility, inspection-evidence and approval prerequisites. | `create_treatment()`, `get_treatment()`, `evaluate_treatment()`. |
| `src/seed_data.py` | Inserts synthetic demonstration mural records for local demonstration. | `seed_murals()`. |

## 4. User-to-response processing pipeline

```mermaid
flowchart TD
    A[User enters message in Streamlit] --> B[Normalize whitespace and case]
    B --> C{Is the message empty?}
    C -- Yes --> D[Ask user to enter a question or command]
    C -- No --> E[Persist user message in conversation_history]
    E --> F{Is a guided action pending?}
    F -- Yes --> G[Validate and collect next required field]
    G --> H{Are all fields available?}
    H -- No --> I[Ask the next clarification question]
    H -- Yes --> J[Call the relevant domain service]
    F -- No --> K[Identify intent and extract mural/treatment/material references]
    K --> L[Route to the appropriate domain service]
    L --> M[Build response from returned service data]
    J --> M
    M --> N[Persist assistant response]
    N --> O[Display response in Streamlit]
```

**Figure 2.** User-to-response pipeline. The routing stage uses explicit keyword checks and regular expressions; it is not an LLM-based natural-language understanding component.

### 4.1 Input preprocessing and routing

The conversation manager:
- strips leading and trailing whitespace;
- uses case-insensitive matching for supported commands;
- extracts mural identifiers matching the `M-<digits>` pattern;
- extracts treatment identifiers from supported treatment-number forms;
- matches a material name against the registered material catalogue;
- routes the message using deterministic keyword/phrase conditions.

The supported request families include help, listing murals, mural retrieval, mural registration, compatibility checks, treatment proposal creation, inspection recording, approval recording, approval lookup and treatment evaluation.

Requests outside the supported patterns receive a recovery response that directs the user to `help` and examples of supported commands.

### 4.2 Guided multi-turn workflows

The conversation state returned by `new_conversation_state()` contains:
- `pending_action` — the active guided workflow, if any;
- `pending_fields` — values collected so far for that workflow;
- `last_mural_id` — the most recently referenced mural;
- `last_treatment_id` — the most recently referenced treatment.

The guided workflows ask for required information in sequence. For example, mural registration collects a mural ID, name, location, surface type and condition. Treatment proposal creation collects a mural ID, registered material and proposed treatment description.

When a follow-up refers to “it”, “its”, “that mural” or “this mural”, the conversation manager can use the last mural ID retained in the current state. A similar reference mechanism is used for the last treatment.

### 4.3 Response generation

Responses are assembled from the results returned by the domain modules. Compatibility and treatment-eligibility decisions are not generated freely by a language model. The conversation manager reports the status, rationale, source reference and blockers returned by the underlying services.

## 5. Domain workflow: treatment eligibility

```mermaid
flowchart TD
    A[Evaluate treatment request] --> B{Treatment exists?}
    B -- No --> X[Return not found]
    B -- Yes --> C[Check surface-material compatibility]
    C --> D{Status is compatible<br/>and source reference exists?}
    D -- No --> E[Add compatibility blocker]
    D -- Yes --> F[Continue]
    E --> F
    F --> G{Required inspection evidence found?}
    G -- No --> H[Add inspection-evidence blocker]
    G -- Yes --> I[Continue]
    H --> I
    I --> J[Read approval records]
    J --> K{Each required approval<br/>approved with evidence?}
    K -- No --> L[Add missing, pending,<br/>rejected or evidence blocker]
    K -- Yes --> M[No approval blocker]
    L --> N{Any blockers?}
    M --> N
    N -- Yes --> O[Set workflow status to blocked]
    N -- No --> P[Set workflow status to eligible]
    O --> Q[Return result and blocker list]
    P --> Q
```

**Figure 3.** Configured treatment-prerequisite evaluation. The default demonstration approval types are `conservation_specialist` and `project_authority`. They are configurable example workflow roles, not universal regulatory requirements.

The current `evaluate_treatment()` logic checks:
1. documented material compatibility for the mural surface;
2. presence of a compatibility source reference;
3. inspection evidence, when the `require_inspection_evidence` option is enabled (enabled by default);
4. each configured required approval;
5. approval status and supporting evidence;
6. rejected approval records.

The service returns a structured result containing the workflow status, blockers, compatibility details, inspection-evidence presence, approval records and required approval types. An `eligible` result means only that the configured software checks passed; it is not conservation certification or permission to start physical work.

## 6. Data flow and persistence

```mermaid
flowchart LR
    UI[Streamlit UI] --> CM[Conversation manager]
    CM -->|read/write chat turns| CH[(conversation_history)]
    CM --> MM[Mural manager]
    MM --> M[(murals)]
    IM[Inspection manager] --> I[(inspections)]
    MV[Material validator] --> MAT[(materials)]
    MV --> CR[(compatibility_rules)]
    AM[Approval manager] --> A[(approvals)]
    TM[Treatment manager] --> T[(treatments)]
    TM -->|reads| M
    TM -->|reads| MAT
    TM -->|checks| CR
    TM -->|checks| I
    TM -->|checks| A
```

**Figure 4.** Logical data flow between services and SQLite entities. The diagram is a logical view; the actual SQL access is implemented inside the Python modules through `get_connection()`.

The database file is configured as `data/muralguard.db`. `get_connection()` creates the data directory if necessary, sets `sqlite3.Row` as the row factory, and enables SQLite foreign-key enforcement for each connection.

## 7. Dialogue state and conversation history

There are two distinct forms of conversation information:

- **Active dialogue state:** the Python state dictionary used by the Streamlit conversation to retain pending workflow fields and last-referenced mural/treatment identifiers.
- **Persisted transcript:** the `conversation_history` table stores user and assistant messages with a `session_id`, role, message text and timestamp. `get_chat_history(session_id)` reads these messages in message order.

The transcript table is not, by itself, a semantic long-term memory or an automatic reconstruction of the pending workflow state. The active context fields are held in the application session state. A new conversation is intended to begin with a fresh dialogue state.

## 8. Technology selection

| Technology | Use in Phase I | Reason for selection |
|---|---|---|
| Python 3.11 | Application and domain logic | The project modules and test suite are implemented in Python. |
| Streamlit | Browser-based conversational UI | Provides a lightweight interface for chat input, messages and prototype demonstrations. |
| SQLite | Structured local persistence | File-based database, built into Python's standard library, suitable for a small synthetic-data prototype. |
| `sqlite3` | Database access | Standard-library interface to SQLite; no separate database server is required. |
| Regular expressions and keyword rules | Intent and entity routing | Transparent and deterministic for the project's deliberately bounded Phase I command set. |
| pytest | Automated tests | Supports repeatable tests of database, domain services and conversational acceptance scenarios. |
| Anaconda/Conda | Local Python environment | Isolates the `muralguard` Python environment and dependencies. |

**No LLM, embedding model, vector database or external retrieval service is used in the current Phase I conversational path.** The project therefore does not claim generative response quality or semantic retrieval capability.

## 9. Error handling and safety boundaries

- Empty messages receive a prompt instead of entering the routing flow.
- Unknown mural and treatment identifiers return not-found responses.
- Guided workflows validate selected fields and ask the user to correct invalid values.
- Unknown materials and missing compatibility rules are not treated as compatible.
- Incompatible or unknown compatibility results block treatment eligibility.
- Missing inspection evidence, missing/pending/rejected approvals, or missing approval evidence are reported as blockers.
- The application labels synthetic-data outputs as decision support and not conservation certification.

## 10. Deployment and execution

The Phase I prototype is run locally from the project root:

```bash
conda activate muralguard
streamlit run app.py
```

Automated tests are run from the same project root:

```bash
pytest -v
```

The project is a local Streamlit and SQLite prototype. The documentation does not claim production hosting, multi-user authentication, role-based access control, external approval integrations or production-grade concurrency.

## 11. Phase II extension boundary

The earlier project proposal identified possible Phase II extensions such as image-assisted condition review, retrieval over conservation guidance/material documents with source references, and more complete approval tracking. These are proposed extensions, not current Phase I features. Any Phase II implementation should preserve the existing Phase I repository and clearly distinguish newly implemented capabilities from planned work.
