"""Deterministic conversational orchestration for MuralGuard AI Phase I.

This module routes user messages to the project's existing domain modules.
Critical compatibility and eligibility decisions remain in the rule-based
Python services; this module does not use an LLM to invent decisions.
"""

from __future__ import annotations

import re
import uuid
from typing import Any

from src.database import get_connection
from src.mural_manager import add_mural, get_mural, list_murals
from src.material_validator import (
    check_material_compatibility,
    list_materials,
)
from src.approval_manager import create_approval, list_approvals
from src.inspection_manager import add_inspection
from src.treatment_manager import (
    create_treatment,
    evaluate_treatment,
    get_treatment,
)

MURAL_ID_RE = re.compile(r"\bM-\d+\b", re.IGNORECASE)
TREATMENT_ID_RE = re.compile(r"\b(?:treatment\s*)?#?(\d+)\b", re.IGNORECASE)


def new_conversation_state() -> dict[str, Any]:
    """Return an empty state object for one Streamlit chat session."""
    return {"pending_action": None, "pending_fields": {}, "last_mural_id": None, "last_treatment_id": None}


def _save_message(session_id: str, role: str, message: str) -> None:
    """Persist one chat message in the SQLite conversation history."""
    with get_connection() as conn:
        conn.execute(
            "INSERT INTO conversation_history (session_id, role, message) VALUES (?, ?, ?)",
            (session_id, role, message),
        )


def get_chat_history(session_id: str) -> list[dict[str, Any]]:
    """Return persisted messages for a conversation, oldest first."""
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT role, message, created_at FROM conversation_history "
            "WHERE session_id = ? ORDER BY message_id",
            (session_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def _mural_id(text: str) -> str | None:
    match = MURAL_ID_RE.search(text or "")
    return match.group(0).upper() if match else None


def _treatment_id(text: str) -> int | None:
    # Prefer a number explicitly following the word "treatment".
    match = re.search(r"\btreatment\s*#?(\d+)\b", text or "", re.IGNORECASE)
    if not match:
        match = re.search(r"\bT-?(\d+)\b", text or "", re.IGNORECASE)
    if not match and re.fullmatch(r"\s*#?\d+\s*", text or ""):
        match = re.search(r"\d+", text)
    return int(match.group(1) if match.lastindex else match.group(0)) if match else None


def _find_material(text: str) -> str | None:
    lowered = (text or "").casefold()
    for material in list_materials():
        name = material["material_name"]
        if name.casefold() in lowered:
            return name
    return None


def _format_mural(mural: dict[str, Any]) -> str:
    return (
        f"**{mural['mural_name']} ({mural['mural_id']})**\n\n"
        f"- Location: {mural['location']}\n"
        f"- Surface: {mural['surface_type']}\n"
        f"- Recorded condition: {mural['current_condition']}\n"
        f"- Description: {mural.get('description') or 'Not provided'}"
    )


def _format_compatibility(mural: dict[str, Any], material_name: str) -> str:
    result = check_material_compatibility(mural["surface_type"], material_name)
    status = result.get("status", "unknown").upper()
    response = (
        f"**Compatibility result: {status}**\n\n"
        f"- Mural: {mural['mural_id']} ({mural['surface_type']})\n"
        f"- Material: {material_name}\n"
        f"- Rationale: {result.get('rationale', 'No rationale available.')}"
    )
    source = result.get("source_reference")
    response += f"\n- Source reference: {source or 'Not available'}"
    if status != "COMPATIBLE":
        response += "\n\nThis result does not confirm compatibility. Do not proceed on the basis of an unknown or incompatible result."
    response += "\n\n*This is a synthetic-data decision-support result, not conservation certification.*"
    return response


def _start_registration(state: dict[str, Any]) -> str:
    state["pending_action"] = "register_mural"
    state["pending_fields"] = {}
    return "I can register a mural. First, what unique mural ID should I use? (Example: M-104)"


def _start_treatment(state: dict[str, Any]) -> str:
    state["pending_action"] = "create_treatment"
    state["pending_fields"] = {}
    return "I can record a treatment proposal. Which mural ID is this for? (Example: M-101)"


def _handle_pending(message: str, state: dict[str, Any]) -> str:
    action = state.get("pending_action")
    fields = state.setdefault("pending_fields", {})
    value = message.strip()

    if action == "register_mural":
        sequence = [
            ("mural_id", "Mural ID", "Use the format M-104."),
            ("mural_name", "mural name", "Enter a short name."),
            ("location", "location", "Enter the city or site."),
            ("surface_type", "surface type", "Example: lime_plaster, sandstone or cement_plaster."),
            ("current_condition", "condition", "Choose good, moderate or poor."),
        ]
        key = sequence[len(fields)][0]
        if key == "mural_id" and not re.fullmatch(r"M-\d+", value, re.IGNORECASE):
            return "That mural ID format is invalid. Please use a format such as M-104."
        if key == "current_condition" and value.casefold() not in {"good", "moderate", "poor"}:
            return "Condition must be good, moderate or poor. Please enter one of those values."
        fields[key] = value.upper() if key == "mural_id" else value
        if len(fields) < len(sequence):
            next_label = sequence[len(fields)][1]
            hint = sequence[len(fields)][2]
            return f"What is the mural's {next_label}? {hint}"
        result = add_mural(
            fields["mural_id"], fields["mural_name"], fields["location"],
            fields["surface_type"], fields["current_condition"],
            "Registered through the MuralGuard AI conversational interface.",
        )
        state["pending_action"] = None
        state["pending_fields"] = {}
        if result.get("success"):
            state["last_mural_id"] = fields["mural_id"]
            return f"{result['message']}\n\nThe record has been saved to the project database."
        return result.get("message", "The mural could not be registered.")

    if action == "record_inspection":
        if "mural_id" not in fields:
            mural_id = _mural_id(value)
            if not mural_id:
                return "Please provide a mural ID in the format M-101."
            if not get_mural(mural_id):
                return f"I could not find {mural_id}. Please enter an existing mural ID."
            fields["mural_id"] = mural_id
            return "Enter the inspection observations."
        if "condition_observations" not in fields:
            fields["condition_observations"] = value
            return "Provide the inspection evidence reference (for example, SYNTHETIC-INSPECTION-104)."
        fields["evidence_reference"] = value
        result = add_inspection(fields["mural_id"], fields["condition_observations"], fields["evidence_reference"], "Demo Inspector")
        state["pending_action"] = None
        state["pending_fields"] = {}
        return result.get("message", "Inspection could not be recorded.")

    if action == "record_approval":
        if "treatment_id" not in fields:
            treatment_match = _treatment_id(value)
            if not treatment_match or not get_treatment(treatment_match):
                return "Please provide an existing treatment number, such as 1."
            fields["treatment_id"] = treatment_match
            return "Which approval type is this? Use conservation_specialist or project_authority."
        if "approval_type" not in fields:
            fields["approval_type"] = value
            return "What is the approval decision? Enter approved, pending or rejected."
        if "approval_status" not in fields:
            if value.casefold() not in {"approved", "pending", "rejected"}:
                return "Approval status must be approved, pending or rejected. Please enter one of those values."
            fields["approval_status"] = value.casefold()
            return "Provide the evidence reference for this approval. If no evidence exists, enter NONE."
        fields["evidence_reference"] = "" if value.casefold() == "none" else value
        result = create_approval(
            fields["treatment_id"], fields["approval_type"], "Demo Reviewer",
            fields["approval_status"], fields["evidence_reference"],
            "Recorded through the synthetic Phase I demonstration interface.",
        )
        state["pending_action"] = None
        state["pending_fields"] = {}
        return result.get("message", "Approval could not be recorded.")

    if action == "create_treatment":
        if "mural_id" not in fields:
            mural_id = _mural_id(value)
            if not mural_id:
                return "Please provide a mural ID in the format M-101."
            if not get_mural(mural_id):
                return f"I could not find {mural_id}. Please enter an existing mural ID."
            fields["mural_id"] = mural_id
            state["last_mural_id"] = mural_id
            return "Which registered material should be used? You can say a material such as limewash or acrylic_paint."
        if "material_name" not in fields:
            material_name = _find_material(value)
            if not material_name:
                available = ", ".join(item["material_name"] for item in list_materials()) or "No materials are registered yet"
                return f"I couldn't match that to a registered material. Available materials: {available}. Please enter one of those names."
            fields["material_name"] = material_name
            return "Briefly describe the proposed treatment (for example, surface consolidation)."
        fields["proposed_treatment"] = value
        result = create_treatment(
            fields["mural_id"], fields["material_name"], fields["proposed_treatment"],
        )
        state["pending_action"] = None
        state["pending_fields"] = {}
        if result.get("success"):
            state["last_treatment_id"] = result["treatment_id"]
            return (
                f"{result['message']}\n\n"
                "The proposal is recorded as pending validation. It has not been approved and must pass the configured workflow checks."
            )
        return result.get("message", "The treatment proposal could not be saved.")

    state["pending_action"] = None
    state["pending_fields"] = {}
    return "I lost the pending action. Please start again with 'register mural' or 'propose treatment'."


def handle_message(message: str, state: dict[str, Any] | None = None, session_id: str | None = None) -> tuple[str, dict[str, Any]]:
    """Process one user message and return (assistant_response, updated_state)."""
    state = state if isinstance(state, dict) else new_conversation_state()
    session_id = session_id or str(uuid.uuid4())
    user_message = (message or "").strip()
    if not user_message:
        return "Please enter a question or command.", state

    _save_message(session_id, "user", user_message)

    if state.get("pending_action"):
        response = _handle_pending(user_message, state)
        _save_message(session_id, "assistant", response)
        return response, state

    lowered = user_message.casefold()
    mural_id = _mural_id(user_message)
    if mural_id is None and state.get("last_mural_id") and any(
        phrase in lowered for phrase in ("it", "its", "that mural", "this mural")
    ):
        mural_id = state["last_mural_id"]

    treatment_id = _treatment_id(user_message)
    if treatment_id is None and state.get("last_treatment_id") and any(
        phrase in lowered for phrase in ("it", "its", "that treatment", "this treatment")
    ):
        treatment_id = state["last_treatment_id"]

    if any(term in lowered for term in ("help", "what can you do", "capabilities")):
        response = (
            "I can help with these Phase I tasks:\n\n"
            "- `list murals` – show registered murals\n"
            "- `show M-101` – retrieve a mural record\n"
            "- `check compatibility for M-101 using limewash` – check a documented rule\n"
            "- `register mural` – register a mural through guided questions\n"
            "- `propose treatment` – record a treatment proposal through guided questions\n"
            "- `record inspection` – add inspection observations and evidence\n"
            "- `record approval` – record a demonstration approval decision and evidence\n"
            "- `show approvals for treatment 1` – inspect approval records\n"
            "- `evaluate treatment 1` – check workflow eligibility\n\n"
            "All results use the project's synthetic database and configured rules."
        )
    elif "list mural" in lowered or "show all mural" in lowered:
        murals = list_murals()
        if not murals:
            response = "No murals are registered yet. Type 'register mural' to add one."
        else:
            response = "**Registered murals**\n\n" + "\n".join(
                f"- **{m['mural_id']} – {m['mural_name']}** ({m['location']}; {m['surface_type']}; condition: {m['current_condition']})"
                for m in murals
            )
    elif "register mural" in lowered or "add mural" in lowered:
        response = _start_registration(state)
    elif "record inspection" in lowered or "add inspection" in lowered:
        state["pending_action"] = "record_inspection"
        state["pending_fields"] = {}
        response = "Which mural was inspected? Please provide its ID, such as M-101."
    elif "record approval" in lowered or "add approval" in lowered:
        state["pending_action"] = "record_approval"
        state["pending_fields"] = {}
        response = "Which treatment should this approval relate to? Enter its treatment number."
    elif "propose treatment" in lowered or "create treatment" in lowered or "new treatment" in lowered:
        response = _start_treatment(state)
    elif "compatib" in lowered or "material check" in lowered:
        material_name = _find_material(user_message)
        if not mural_id:
            response = "Which mural should I check? Please provide its ID, such as M-101."
        elif not get_mural(mural_id):
            response = f"Mural {mural_id} was not found. Check the ID or type 'list murals'."
        elif not material_name:
            available = ", ".join(item["material_name"] for item in list_materials()) or "No materials are registered"
            response = f"Which registered material should I check? Available materials: {available}."
        else:
            response = _format_compatibility(get_mural(mural_id), material_name)
            state["last_mural_id"] = mural_id
    elif "approval" in lowered and ("show" in lowered or "list" in lowered or "status" in lowered):
        if not treatment_id:
            response = "Which treatment should I check? Please provide a treatment number, for example 'show approvals for treatment 1'."
        else:
            approvals = list_approvals(treatment_id)
            if not approvals:
                response = f"No approval records are currently recorded for treatment {treatment_id}."
            else:
                lines = [
                    f"- {a['approval_type']}: **{a['approval_status']}**; reviewer: {a.get('reviewer_name') or 'Not recorded'}; evidence: {a.get('evidence_reference') or 'Missing'}"
                    for a in approvals
                ]
                response = f"**Approval records for treatment {treatment_id}**\n\n" + "\n".join(lines)
            state["last_treatment_id"] = treatment_id
    elif "evaluate" in lowered or "eligib" in lowered or "can treatment" in lowered:
        if not treatment_id:
            response = "Which treatment should I evaluate? Please provide its number, for example 'evaluate treatment 1'."
        else:
            result = evaluate_treatment(treatment_id)
            if not result.get("success"):
                # Some domain services return structured blockers instead of a
                # top-level message for not-found results. Surface that detail
                # so the user receives an accurate recovery response.
                response = (
                    result.get("message")
                    or " ".join(result.get("blockers", []))
                    or "The treatment could not be evaluated."
                )
            elif result["eligible"]:
                response = (
                    f"**Treatment {treatment_id}: ELIGIBLE under the configured workflow checks.**\n\n"
                    "All configured prerequisites were found. This is not conservation certification or permission to begin physical work."
                )
            else:
                blockers = "\n".join(f"- {item}" for item in result.get("blockers", []))
                response = (
                    f"**Treatment {treatment_id}: BLOCKED.**\n\n"
                    "Resolve these prerequisites before proceeding:\n\n"
                    f"{blockers}\n\n"
                    "This is a workflow decision-support result, not conservation certification."
                )
            state["last_treatment_id"] = treatment_id
    elif "treatment" in lowered and ("show" in lowered or "details" in lowered or "status" in lowered):
        if not treatment_id:
            response = "Please provide a treatment number, for example 'show treatment 1'."
        else:
            treatment = get_treatment(treatment_id)
            if not treatment:
                response = f"Treatment {treatment_id} was not found."
            else:
                response = (
                    f"**Treatment {treatment_id}**\n\n"
                    f"- Mural: {treatment['mural_id']} – {treatment['mural_name']}\n"
                    f"- Material: {treatment['material_name']}\n"
                    f"- Proposal: {treatment['proposed_treatment']}\n"
                    f"- Workflow status: {treatment['status']}"
                )
            state["last_treatment_id"] = treatment_id
    elif mural_id:
        mural = get_mural(mural_id)
        response = _format_mural(mural) if mural else f"Mural {mural_id} was not found. Type 'list murals' to see available records."
        if mural:
            state["last_mural_id"] = mural_id
    else:
        response = (
            "I couldn't identify the task from that message. You can type `help` to see supported commands. "
            "For example: `list murals` or `show M-101`."
        )

    _save_message(session_id, "assistant", response)
    return response, state
