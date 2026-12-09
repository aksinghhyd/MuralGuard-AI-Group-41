import pytest

from src import database
from src.conversation_manager import (
    get_chat_history,
    handle_message,
    new_conversation_state,
)
from src.seed_data import seed_murals
from src.material_validator import add_material
from src.treatment_manager import create_treatment


@pytest.fixture
def chat_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DATA_DIR", tmp_path)
    monkeypatch.setattr(database, "DATABASE_PATH", tmp_path / "test_muralguard.db")
    database.initialize_database()
    seed_murals()
    return tmp_path / "test_muralguard.db"


def test_help_lists_supported_functions(chat_db):
    response, state = handle_message("help", new_conversation_state(), "s1")
    assert "list murals" in response
    assert "propose treatment" in response
    assert state["pending_action"] is None


def test_list_murals_returns_seeded_records(chat_db):
    response, _ = handle_message("list murals", new_conversation_state(), "s2")
    assert "M-101" in response
    assert "M-103" in response


def test_show_mural_details(chat_db):
    response, state = handle_message("show M-101", new_conversation_state(), "s3")
    assert "Heritage Village Mural" in response
    assert "lime_plaster" in response
    assert state["last_mural_id"] == "M-101"


def test_compatibility_uses_rule_engine(chat_db):
    response, _ = handle_message(
        "check compatibility for M-101 using limewash",
        new_conversation_state(), "s4",
    )
    assert "COMPATIBLE" in response
    assert "SYNTHETIC-REF-COMP-001" in response


def test_incompatible_material_is_not_presented_as_approved(chat_db):
    response, _ = handle_message(
        "check compatibility for M-101 using acrylic_paint",
        new_conversation_state(), "s5",
    )
    assert "INCOMPATIBLE" in response
    assert "Do not proceed" in response


def test_unknown_compatibility_is_reported(chat_db):
    add_material("unknown_coating", "coating")
    response, _ = handle_message(
        "check compatibility for M-101 using unknown_coating",
        new_conversation_state(), "s6",
    )
    assert "UNKNOWN" in response
    assert "No documented compatibility rule" in response


def test_register_mural_multi_turn(chat_db):
    state = new_conversation_state()
    prompts = ["register mural", "M-104", "Test Mural", "Hyderabad", "lime_plaster", "good"]
    responses = []
    for prompt in prompts:
        response, state = handle_message(prompt, state, "s7")
        responses.append(response)
    assert "registered successfully" in responses[-1]
    assert "M-104" in handle_message("show M-104", state, "s7")[0]


def test_register_mural_rejects_invalid_condition(chat_db):
    state = new_conversation_state()
    for prompt in ["register mural", "M-105", "Another Mural", "Hyderabad", "lime_plaster"]:
        _, state = handle_message(prompt, state, "s8")
    response, state = handle_message("excellent", state, "s8")
    assert "good, moderate or poor" in response
    assert state["pending_action"] == "register_mural"


def test_create_treatment_multi_turn(chat_db):
    state = new_conversation_state()
    prompts = ["propose treatment", "M-101", "limewash", "surface consolidation"]
    responses = []
    for prompt in prompts:
        response, state = handle_message(prompt, state, "s9")
        responses.append(response)
    assert "pending validation" in responses[-1]
    assert state["last_treatment_id"] == 1


def test_treatment_eligibility_reports_missing_approvals(chat_db):
    created = create_treatment("M-101", "limewash", "surface consolidation")
    response, _ = handle_message(
        f"evaluate treatment {created['treatment_id']}",
        new_conversation_state(), "s10",
    )
    assert "BLOCKED" in response
    assert "Required approval" in response


def test_unknown_mural_is_handled_gracefully(chat_db):
    response, _ = handle_message("show M-999", new_conversation_state(), "s11")
    assert "not found" in response


def test_unsupported_request_returns_helpful_recovery(chat_db):
    response, _ = handle_message("make me a sandwich", new_conversation_state(), "s12")
    assert "couldn't identify" in response
    assert "help" in response


def test_chat_history_is_persisted(chat_db):
    handle_message("list murals", new_conversation_state(), "history-session")
    history = get_chat_history("history-session")
    assert [item["role"] for item in history] == ["user", "assistant"]
    assert "M-101" in history[1]["message"]


def test_record_inspection_multi_turn(chat_db):
    state = new_conversation_state()
    prompts = ["record inspection", "M-101", "Minor surface cracking observed", "SYNTHETIC-INSPECTION-TEST-101"]
    for prompt in prompts:
        response, state = handle_message(prompt, state, "s13")
    assert "Inspection" in response
    assert "recorded" in response


def test_record_approval_multi_turn(chat_db):
    treatment = create_treatment("M-101", "limewash", "surface consolidation")
    state = new_conversation_state()
    prompts = ["record approval", str(treatment["treatment_id"]), "conservation_specialist", "approved", "SYNTHETIC-APPROVAL-REF"]
    for prompt in prompts:
        response, state = handle_message(prompt, state, "s14")
    assert "created successfully" in response


def test_approval_status_query(chat_db):
    treatment = create_treatment("M-101", "limewash", "surface consolidation")
    from src.approval_manager import create_approval
    create_approval(treatment["treatment_id"], "conservation_specialist", approval_status="approved", evidence_reference="SYNTHETIC-APPROVAL")
    response, _ = handle_message(f"show approvals for treatment {treatment['treatment_id']}", new_conversation_state(), "s15")
    assert "conservation_specialist" in response
    assert "approved" in response


def test_multi_turn_mural_context_understands_its_reference(chat_db):
    state = new_conversation_state()
    first, state = handle_message("show M-101", state, "s16")
    follow_up, state = handle_message("tell me about its condition", state, "s16")
    assert "Heritage Village Mural" in first
    assert "moderate" in follow_up


def test_unrelated_request_is_not_misrouted_to_previous_mural(chat_db):
    state = new_conversation_state()
    _, state = handle_message("show M-101", state, "s17")
    response, _ = handle_message("make me a sandwich", state, "s17")
    assert "couldn't identify" in response
