from src.database import get_connection

# Keep approval statuses aligned with the treatment eligibility workflow.
ALLOWED_APPROVAL_STATUSES = {"pending", "approved", "rejected"}


def create_approval(treatment_id, approval_type, reviewer_name="",
                    approval_status="pending", evidence_reference="", comments=""):
    """Create an approval record for a treatment."""
    # Normalize only the human-entered approval fields at the API boundary.
    if not approval_type or not approval_type.strip():
        return {"success": False, "message": "Approval type is required."}
    if approval_status not in ALLOWED_APPROVAL_STATUSES:
        return {"success": False, "message": "Invalid approval status. Use pending, approved or rejected."}

    with get_connection() as conn:
        treatment = conn.execute(
            "SELECT treatment_id FROM treatments WHERE treatment_id = ?", (treatment_id,)
        ).fetchone()
        if treatment is None:
            return {"success": False, "message": f"Treatment {treatment_id} was not found."}

        cursor = conn.execute("""
            INSERT INTO approvals (
                treatment_id, approval_type, reviewer_name,
                approval_status, evidence_reference, comments
            ) VALUES (?, ?, ?, ?, ?, ?)
        """, (treatment_id, approval_type.strip(), reviewer_name.strip(),
              approval_status, evidence_reference.strip(), comments.strip()))
        approval_id = cursor.lastrowid

    return {"success": True, "approval_id": approval_id,
            "message": f"Approval record '{approval_type}' created successfully."}


def update_approval(approval_id, approval_status, reviewer_name=None,
                    evidence_reference=None, comments=None):
    """Update an approval decision and supporting details."""
    if approval_status not in ALLOWED_APPROVAL_STATUSES:
        return {"success": False, "message": "Invalid approval status. Use pending, approved or rejected."}

    # Load the existing row before applying partial updates.
    with get_connection() as conn:
        existing = conn.execute(
            "SELECT * FROM approvals WHERE approval_id = ?", (approval_id,)
        ).fetchone()
        if existing is None:
            return {"success": False, "message": f"Approval {approval_id} was not found."}

        conn.execute("""
            UPDATE approvals
            SET approval_status = ?, reviewer_name = ?,
                evidence_reference = ?, comments = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE approval_id = ?
        """, (
            approval_status,
            existing["reviewer_name"] if reviewer_name is None else reviewer_name,
            existing["evidence_reference"] if evidence_reference is None else evidence_reference,
            existing["comments"] if comments is None else comments,
            approval_id
        ))

    return {"success": True, "message": f"Approval {approval_id} updated to '{approval_status}'."}


def list_approvals(treatment_id):
    """List approval records for a treatment."""
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT * FROM approvals
            WHERE treatment_id = ?
            ORDER BY approval_id
        """, (treatment_id,)).fetchall()
    return [dict(row) for row in rows]
