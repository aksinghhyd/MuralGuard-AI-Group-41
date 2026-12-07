from src.database import get_connection
from src.material_validator import check_material_compatibility

# Configurable demonstration roles, not real-world regulatory requirements.
DEFAULT_REQUIRED_APPROVAL_TYPES = ("conservation_specialist", "project_authority")


def create_treatment(mural_id, material_name, proposed_treatment, treatment_description=""):
    """Create a proposed treatment in pending_validation status."""
    if not mural_id or not str(mural_id).strip():
        return {"success": False, "message": "Mural ID is required."}
    if not material_name or not material_name.strip():
        return {"success": False, "message": "Material name is required."}
    if not proposed_treatment or not proposed_treatment.strip():
        return {"success": False, "message": "Proposed treatment is required."}

    with get_connection() as conn:
        mural = conn.execute(
            "SELECT mural_id FROM murals WHERE mural_id = ?", (mural_id.strip(),)
        ).fetchone()
        if mural is None:
            return {"success": False, "message": f"Mural '{mural_id}' was not found."}

        material = conn.execute(
            "SELECT material_id FROM materials WHERE material_name = ?", (material_name.strip(),)
        ).fetchone()
        if material is None:
            return {"success": False, "message": f"Material '{material_name}' is not registered."}

        cursor = conn.execute("""
            INSERT INTO treatments (
                mural_id, material_id, proposed_treatment,
                treatment_description, status
            ) VALUES (?, ?, ?, ?, 'pending_validation')
        """, (mural_id.strip(), material["material_id"], proposed_treatment.strip(),
              treatment_description.strip()))
        treatment_id = cursor.lastrowid

    return {"success": True, "treatment_id": treatment_id,
            "status": "pending_validation",
            "message": f"Treatment {treatment_id} created and is pending validation."}


def get_treatment(treatment_id):
    """Retrieve a treatment with its mural and material details."""
    with get_connection() as conn:
        row = conn.execute("""
            SELECT t.*, m.mural_name, m.location, m.surface_type,
                   mat.material_name, mat.material_category
            FROM treatments t
            JOIN murals m ON m.mural_id = t.mural_id
            JOIN materials mat ON mat.material_id = t.material_id
            WHERE t.treatment_id = ?
        """, (treatment_id,)).fetchone()
    return dict(row) if row else None


def evaluate_treatment(treatment_id, required_approval_types=None,
                       require_inspection_evidence=True):
    """
    Evaluate configured workflow prerequisites.
    This deterministic result is not a real-world conservation certification.
    """
    required_types = tuple(required_approval_types) if required_approval_types is not None else DEFAULT_REQUIRED_APPROVAL_TYPES
    treatment = get_treatment(treatment_id)
    if treatment is None:
        return {"success": False, "eligible": False, "status": "not_found",
                "blockers": [f"Treatment '{treatment_id}' was not found."]}

    blockers = []
    compatibility = check_material_compatibility(
        treatment["surface_type"], treatment["material_name"]
    )
    if compatibility["status"] != "compatible":
        blockers.append(
            "Material compatibility is not confirmed: "
            f"{compatibility.get('status', 'unknown')}."
        )
    elif not compatibility.get("source_reference"):
        blockers.append("The compatibility rule has no supporting source reference.")

    inspection = None
    if require_inspection_evidence:
        with get_connection() as conn:
            inspection = conn.execute("""
                SELECT inspection_id, inspection_date, condition_observations, evidence_reference
                FROM inspections
                WHERE mural_id = ?
                  AND evidence_reference IS NOT NULL
                  AND TRIM(evidence_reference) <> ''
                ORDER BY inspection_date DESC, inspection_id DESC
                LIMIT 1
            """, (treatment["mural_id"],)).fetchone()
        if inspection is None:
            blockers.append("Required inspection evidence is missing.")

    from src.approval_manager import list_approvals
    approvals = list_approvals(treatment_id)

    for approval_type in required_types:
        matching = [a for a in approvals if a["approval_type"] == approval_type]
        if not matching:
            blockers.append(f"Required approval '{approval_type}' has not been recorded.")
            continue
        latest = matching[-1]
        if latest["approval_status"] == "rejected":
            blockers.append(f"Required approval '{approval_type}' was rejected.")
        elif latest["approval_status"] != "approved":
            blockers.append(f"Required approval '{approval_type}' is pending.")
        elif not (latest["evidence_reference"] or "").strip():
            blockers.append(f"Approved decision '{approval_type}' has no evidence reference.")

    for approval in approvals:
        if approval["approval_status"] == "rejected":
            message = f"Approval '{approval['approval_type']}' was rejected."
            if message not in blockers:
                blockers.append(message)

    eligible = not blockers
    status = "eligible" if eligible else "blocked"
    with get_connection() as conn:
        conn.execute("UPDATE treatments SET status = ? WHERE treatment_id = ?",
                     (status, treatment_id))

    return {
        "success": True, "treatment_id": treatment_id,
        "eligible": eligible, "status": status, "blockers": blockers,
        "compatibility": compatibility,
        "inspection_evidence_found": inspection is not None,
        "approvals": approvals,
        "required_approval_types": list(required_types),
        "message": ("Treatment is eligible under the configured workflow checks."
                    if eligible else
                    "Treatment is blocked. Resolve the listed prerequisites before proceeding.")
    }
