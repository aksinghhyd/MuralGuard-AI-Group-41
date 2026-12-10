import uuid
import pytest

from src.database import initialize_database, get_connection
from src.seed_data import seed_murals
from src.material_validator import add_material
from src.treatment_manager import create_treatment
from src.approval_manager import create_approval, update_approval, list_approvals


@pytest.fixture
def treatment_record():
    # Start with a clean database and only the data this test needs.
    initialize_database()
    seed_murals()
    material_name = f"Approval Test Material {uuid.uuid4().hex[:8]}"
    assert add_material(material_name, "synthetic_test")["success"]
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO compatibility_rules (
                surface_type, material_id, compatibility_status, rationale, source_reference
            )
            SELECT 'lime_plaster', material_id, 'compatible',
                   'Synthetic test rule', 'TEST-SOURCE-APPROVAL'
            FROM materials WHERE material_name = ?
        """, (material_name,))
    created = create_treatment("M-101", material_name, "Test treatment", "Synthetic test")
    assert created["success"]
    yield created["treatment_id"]
    # Remove the test records so they do not affect later tests.
    with get_connection() as conn:
        conn.execute("DELETE FROM approvals WHERE treatment_id = ?", (created["treatment_id"],))
        conn.execute("DELETE FROM treatments WHERE treatment_id = ?", (created["treatment_id"],))
        conn.execute("""
            DELETE FROM compatibility_rules
            WHERE material_id = (SELECT material_id FROM materials WHERE material_name = ?)
        """, (material_name,))
        conn.execute("DELETE FROM materials WHERE material_name = ?", (material_name,))


def test_create_approval(treatment_record):
    # A normal approval request should create a record.
    result = create_approval(treatment_record, "conservation_specialist")
    assert result["success"] is True
    assert result["approval_id"] is not None


def test_invalid_approval_status_rejected(treatment_record):
    # Unknown approval statuses should be rejected.
    result = create_approval(treatment_record, "conservation_specialist", approval_status="maybe")
    assert result["success"] is False


def test_update_approval(treatment_record):
    # Updating an approval should save both the status and its evidence.
    created = create_approval(treatment_record, "conservation_specialist")
    updated = update_approval(created["approval_id"], "approved",
                              reviewer_name="Synthetic Reviewer",
                              evidence_reference="TEST-APPROVAL-EVIDENCE",
                              comments="Synthetic approval")
    assert updated["success"] is True
    records = list_approvals(treatment_record)
    assert records[0]["approval_status"] == "approved"
    assert records[0]["evidence_reference"] == "TEST-APPROVAL-EVIDENCE"


def test_list_approvals(treatment_record):
    # One created approval should appear in the treatment's approval list.
    create_approval(treatment_record, "conservation_specialist")
    assert len(list_approvals(treatment_record)) == 1
