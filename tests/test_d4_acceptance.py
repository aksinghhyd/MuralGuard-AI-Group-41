"""D4 acceptance tests for MuralGuard AI Phase I.

These tests use an isolated temporary SQLite database and synthetic records.
They verify core scenarios and conversational edge cases without changing
or relying on the user's persistent demo database.
"""

import pytest

from src import database
from src.approval_manager import create_approval
from src.conversation_manager import handle_message, new_conversation_state
from src.seed_data import seed_murals
from src.treatment_manager import create_treatment, evaluate_treatment


@pytest.fixture
def d4_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "d4_test.db")
    database.initialize_database()
    seed_murals()
    return tmp_path / "d4_test.db"


def send(text, state, session="d4-session"):
    return handle_message(text, state, session)


def test_d4_scenario_01_retrieve_mural_record(d4_db):
    response, state = send("show M-101", new_conversation_state())
    assert "Heritage Village Mural" in response
    assert "lime_plaster" in response
    assert state["last_mural_id"] == "M-101"


def test_d4_scenario_02_list_murals(d4_db):
    response, _ = send("list murals", new_conversation_state())
    assert all(mural_id in response for mural_id in ("M-101", "M-102", "M-103"))


def test_d4_scenario_03_compatible_material_check(d4_db):
    response, _ = send(
        "check compatibility for M-101 using limewash", new_conversation_state()
    )
    assert "COMPATIBLE" in response
    assert "SYNTHETIC-REF-COMP-001" in response
    assert "not conservation certification" in response


def test_d4_scenario_04_incompatible_material_check(d4_db):
    response, _ = send(
        "check compatibility for M-101 using acrylic_paint", new_conversation_state()
    )
    assert "INCOMPATIBLE" in response
    assert "Do not proceed" in response


def test_d4_scenario_05_register_mural_across_turns(d4_db):
    state = new_conversation_state()
    prompts = ["register mural", "M-104", "Test Mural", "Hyderabad", "lime_plaster", "good"]
    for prompt in prompts:
        response, state = send(prompt, state, "d4-register")
    assert "registered successfully" in response
    follow_up, state = send("show M-104", state, "d4-register")
    assert "Test Mural" in follow_up


def test_d4_scenario_06_create_treatment_and_keep_pending_status(d4_db):
    state = new_conversation_state()
    for prompt in ("propose treatment", "M-101", "limewash", "surface consolidation"):
        response, state = send(prompt, state, "d4-treatment")
    assert "pending validation" in response.casefold()
    treatment_id = state["last_treatment_id"]
    from src.treatment_manager import get_treatment
    saved = get_treatment(treatment_id)
    assert saved["status"] == "pending_validation"


def test_d4_scenario_07_evaluation_blocks_missing_prerequisites(d4_db):
    created = create_treatment("M-101", "limewash", "surface consolidation")
    response, _ = send(
        f"evaluate treatment {created['treatment_id']}", new_conversation_state(), "d4-blocked"
    )
    assert "BLOCKED" in response
    assert "inspection evidence" in response.casefold()
    assert "approval" in response.casefold()


def test_d4_scenario_08_context_retained_without_repeating_mural_id(d4_db):
    state = new_conversation_state()
    first, state = send("show M-101", state, "d4-context")
    follow_up, state = send("tell me about its condition", state, "d4-context")
    assert "Heritage Village Mural" in first
    assert "moderate" in follow_up.casefold()


def test_d4_edge_01_invalid_registration_condition_recovers(d4_db):
    state = new_conversation_state()
    for prompt in ("register mural", "M-105", "Edge Test", "Hyderabad", "lime_plaster"):
        _, state = send(prompt, state, "d4-invalid-condition")
    response, state = send("excellent", state, "d4-invalid-condition")
    assert "good, moderate or poor" in response
    assert state["pending_action"] == "register_mural"
    from src.mural_manager import get_mural
    assert get_mural("M-105") is None


def test_d4_edge_02_unknown_treatment_does_not_claim_success(d4_db):
    response, _ = send("evaluate treatment 987654", new_conversation_state(), "d4-unknown-treatment")
    assert "not found" in response.casefold()
    assert "ELIGIBLE" not in response


def test_d4_edge_03_empty_message_is_handled_without_crash(d4_db):
    response, state = send("   ", new_conversation_state(), "d4-empty")
    assert "enter a question or command" in response.casefold()
    assert state["pending_action"] is None


def test_d4_edge_04_unknown_mural_does_not_create_record(d4_db):
    response, state = send("show M-999", new_conversation_state(), "d4-unknown-mural")
    assert "not found" in response.casefold()
    assert state["last_mural_id"] is None


def test_d4_edge_05_invalid_approval_status_does_not_create_approval(d4_db):
    treatment = create_treatment("M-101", "limewash", "surface consolidation")
    state = new_conversation_state()
    for prompt in ("record approval", str(treatment["treatment_id"]), "conservation_specialist"):
        _, state = send(prompt, state, "d4-invalid-approval")
    response, state = send("maybe", state, "d4-invalid-approval")
    assert "approved, pending or rejected" in response
    assert state["pending_action"] == "record_approval"
    assert create_approval(treatment["treatment_id"], "temporary_probe", approval_status="approved")["success"]
    # Only the explicit probe approval above exists; the invalid chat input did not create one.
    from src.approval_manager import list_approvals
    assert len(list_approvals(treatment["treatment_id"])) == 1
