# MuralGuard AI — Data Model and Module Interfaces (Phase I)

## 1. Database overview

The SQLite database is configured at `data/muralguard.db`. The current schema created by `initialize_database()` contains seven application tables.

```mermaid
erDiagram
    MURALS ||--o{ INSPECTIONS : has
    MURALS ||--o{ TREATMENTS : receives_proposals
    MATERIALS ||--o{ COMPATIBILITY_RULES : has_rules
    MATERIALS ||--o{ TREATMENTS : proposed_for
    TREATMENTS ||--o{ APPROVALS : requires
```

**Figure 1.** Logical entity relationships. The `conversation_history` table stores text messages and session identifiers; it has no foreign-key relationship to a mural.

## 2. Table definitions

| Table | Primary key | Important fields | Purpose |
|---|---|---|---|
| `murals` | `mural_id` | `mural_name`, `location`, `surface_type`, `current_condition`, `description`, `created_at` | Stores mural identity and current recorded condition. |
| `inspections` | `inspection_id` | `mural_id`, `inspection_date`, `condition_observations`, `evidence_reference`, `inspector_name` | Stores inspection observations and evidence reference for a mural. |
| `materials` | `material_id` | `material_name` (unique), `material_category`, `description`, `properties` | Catalogue of registered materials. |
| `compatibility_rules` | `rule_id` | `surface_type`, `material_id`, `compatibility_status`, `rationale`, `source_reference` | Stores explicit compatibility or incompatibility rules for a surface/material pair. |
| `treatments` | `treatment_id` | `mural_id`, `material_id`, `proposed_treatment`, `treatment_description`, `status`, `created_at` | Stores proposed treatment records and workflow status. |
| `approvals` | `approval_id` | `treatment_id`, `approval_type`, `reviewer_name`, `approval_status`, `evidence_reference`, `comments`, `updated_at` | Stores approval decisions and supporting evidence references for a treatment. |
| `conversation_history` | `message_id` | `session_id`, `role`, `message`, `created_at` | Stores user/assistant/system message text by conversation session. |

## 3. Integrity constraints visible in the schema

- `murals.mural_id` is the primary key.
- `materials.material_name` is unique.
- A surface/material pair is unique in `compatibility_rules`.
- `compatibility_rules.compatibility_status` accepts only `compatible` or `incompatible`.
- `treatments.status` accepts `pending_validation`, `blocked`, `eligible`, `in_progress` or `completed`.
- `approvals.approval_status` accepts `pending`, `approved` or `rejected`.
- `conversation_history.role` accepts `user`, `assistant` or `system`.
- Foreign keys connect inspections to murals; compatibility rules to materials; treatments to murals and materials; and approvals to treatments.
- `get_connection()` enables SQLite foreign-key enforcement on each connection.

## 4. Domain module interfaces

| Module | Public functions used by the application | Key inputs | Output / effect |
|---|---|---|---|
| `database.py` | `get_connection`, `initialize_database`, `get_table_names` | No domain inputs; database path is module-configured. | SQLite connection, schema initialization, table-name list. |
| `mural_manager.py` | `add_mural`, `get_mural`, `list_murals`, `update_mural_condition` | Mural ID and mural attributes. | Inserts, retrieves, lists or updates mural records. |
| `material_validator.py` | `add_material`, `get_material`, `list_materials`, `add_compatibility_rule`, `check_material_compatibility` | Material attributes; surface/material pair. | Material records and compatibility result (`compatible`, `incompatible`, `unknown`). |
| `approval_manager.py` | `create_approval`, `update_approval`, `list_approvals` | Treatment ID, approval type/status and evidence details. | Approval records or structured success/failure dictionaries. |
| `treatment_manager.py` | `create_treatment`, `get_treatment`, `evaluate_treatment` | Mural ID, registered material, proposal, treatment ID and optional evaluation configuration. | Treatment record and prerequisite-evaluation result. |
| `conversation_manager.py` | `new_conversation_state`, `handle_message`, `get_chat_history` | Message text, current state and session ID. | Assistant response and updated dialogue state; persisted transcript retrieval. |

`inspection_manager.py` is called by the conversation manager through `add_inspection()`. Confirm its current implementation and function signature in the repository before making interface changes.

## 5. Treatment evaluation result

The treatment evaluator returns a structured result with fields including:

- `success` — whether the treatment was found and evaluation was executed;
- `treatment_id`;
- `eligible` — Boolean result of the configured workflow checks;
- `status` — `eligible` or `blocked` for a found treatment, or `not_found` when it does not exist;
- `blockers` — list of missing or failed prerequisites;
- `compatibility` — compatibility result returned by the material validator;
- `inspection_evidence_found`;
- `approvals`;
- `required_approval_types`;
- `message` — human-readable summary.

The exact structure is implemented in `src/treatment_manager.py`. A successful evaluation execution (`success=True`) does not necessarily mean the treatment is eligible; `eligible` and `status` communicate the workflow decision.

## 6. Seed data

`seed_data.py` defines synthetic mural examples:
- `M-101` — Heritage Village Mural, Hyderabad, `lime_plaster`, condition `moderate`;
- `M-102` — Community Heritage Wall, Warangal, `sandstone`, condition `good`;
- `M-103` — Historic Market Mural, Secunderabad, `cement_plaster`, condition `poor`.

These records are demonstration data only.
