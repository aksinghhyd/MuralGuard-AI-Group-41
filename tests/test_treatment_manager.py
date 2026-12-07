import uuid
import pytest

from src.database import initialize_database, get_connection
from src.seed_data import seed_murals
from src.material_validator import add_material
from src.treatment_manager import create_treatment, get_treatment, evaluate_treatment
from src.approval_manager import create_approval


@pytest.fixture
def treatment_setup():
    initialize_database()
    seed_murals()
    material_name = f"Treatment Test Material {uuid.uuid4().hex[:8]}"
    assert add_material(material_name, "synthetic_test")["success"]
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO compatibility_rules (
                surface_type, material_id, compatibility_status, rationale, source_reference
            )
            SELECT 'lime_plaster', material_id, 'compatible',
                   'Synthetic test rule', 'TEST-SOURCE-TREATMENT'
            FROM materials WHERE material_name = ?
        """, (material_name,))
    created = create_treatment("M-101", material_name, "Test treatment", "Synthetic test")
    assert created["success"]
    with get_connection() as conn:
        conn.execute("""
            INSERT INTO inspections (
                mural_id, inspection_date, condition_observations, evidence_reference, inspector_name
            ) VALUES ('M-101', '2026-12-07', 'Synthetic inspection',
                      'TEST-INSPECTION-EVIDENCE', 'Synthetic Inspector')
        """)
    yield created["treatment_id"], material_name
    with get_connection() as conn:
        conn.execute("DELETE FROM approvals WHERE treatment_id = ?", (created["treatment_id"],))
        conn.execute("DELETE FROM treatments WHERE treatment_id = ?", (created["treatment_id"],))
        conn.execute("""
            DELETE FROM compatibility_rules
            WHERE material_id = (SELECT material_id FROM materials WHERE material_name = ?)
        """, (material_name,))
        conn.execute("DELETE FROM materials WHERE material_name = ?", (material_name,))
        conn.execute("""
            DELETE FROM inspections
            WHERE mural_id = 'M-101' AND evidence_reference = 'TEST-INSPECTION-EVIDENCE'
        """)


def add_required_approvals(treatment_id):
    for approval_type in ("conservation_specialist", "project_authority"):
        result = create_approval(
            treatment_id, approval_type, reviewer_name="Synthetic Reviewer",
            approval_status="approved",
            evidence_reference=f"TEST-{approval_type}-EVIDENCE"
        )
        assert result["success"]


def test_create_treatment(treatment_setup):
    treatment_id, _ = treatment_setup
    treatment = get_treatment(treatment_id)
    assert treatment is not None
    assert treatment["status"] == "pending_validation"


def test_unknown_treatment_returns_not_found():
    result = evaluate_treatment(99999999)
    assert result["success"] is False
    assert result["status"] == "not_found"


def test_treatment_blocked_when_approvals_missing(treatment_setup):
    treatment_id, _ = treatment_setup
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is False
    assert result["status"] == "blocked"
    assert any("approval" in item.lower() for item in result["blockers"])


def test_treatment_eligible_when_all_checks_pass(treatment_setup):
    treatment_id, _ = treatment_setup
    add_required_approvals(treatment_id)
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is True
    assert result["status"] == "eligible"
    assert result["blockers"] == []


def test_treatment_blocked_without_inspection_evidence(treatment_setup):
    treatment_id, _ = treatment_setup
    add_required_approvals(treatment_id)
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM inspections
            WHERE mural_id = 'M-101' AND evidence_reference = 'TEST-INSPECTION-EVIDENCE'
        """)
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is False
    assert any("inspection evidence" in item.lower() for item in result["blockers"])


def test_treatment_blocked_for_rejected_approval(treatment_setup):
    treatment_id, _ = treatment_setup
    add_required_approvals(treatment_id)
    create_approval(treatment_id, "conservation_specialist",
                    approval_status="rejected", comments="Synthetic rejection")
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is False
    assert result["status"] == "blocked"
    assert any("rejected" in item.lower() for item in result["blockers"])


def test_treatment_blocked_when_approval_evidence_missing(treatment_setup):
    treatment_id, _ = treatment_setup
    create_approval(treatment_id, "conservation_specialist",
                    approval_status="approved", evidence_reference="TEST-EVIDENCE")
    create_approval(treatment_id, "project_authority",
                    approval_status="approved", evidence_reference="")
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is False
    assert any("no evidence reference" in item.lower() for item in result["blockers"])


def test_treatment_blocked_for_incompatible_material(treatment_setup):
    treatment_id, material_name = treatment_setup
    with get_connection() as conn:
        material = conn.execute(
            "SELECT material_id FROM materials WHERE material_name = ?", (material_name,)
        ).fetchone()
        conn.execute("""
            UPDATE compatibility_rules SET compatibility_status = 'incompatible'
            WHERE surface_type = 'lime_plaster' AND material_id = ?
        """, (material["material_id"],))
    add_required_approvals(treatment_id)
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is False
    assert result["compatibility"]["status"] == "incompatible"


def test_treatment_blocked_when_compatibility_source_missing(treatment_setup):
    treatment_id, material_name = treatment_setup
    with get_connection() as conn:
        material = conn.execute(
            "SELECT material_id FROM materials WHERE material_name = ?", (material_name,)
        ).fetchone()
        conn.execute("""
            UPDATE compatibility_rules SET source_reference = ''
            WHERE surface_type = 'lime_plaster' AND material_id = ?
        """, (material["material_id"],))
    add_required_approvals(treatment_id)
    result = evaluate_treatment(treatment_id)
    assert result["eligible"] is False
    assert any("source reference" in item.lower() for item in result["blockers"])
