"""Inspection record management for the MuralGuard AI prototype."""

from datetime import date

from src.database import get_connection


def add_inspection(mural_id, condition_observations, evidence_reference, inspector_name=""):
    """Save an inspection record with an evidence reference."""
    mural_id = mural_id.strip() if isinstance(mural_id, str) else ""
    condition_observations = condition_observations.strip() if isinstance(condition_observations, str) else ""
    evidence_reference = evidence_reference.strip() if isinstance(evidence_reference, str) else ""
    inspector_name = inspector_name.strip() if isinstance(inspector_name, str) else ""

    if not mural_id:
        return {"success": False, "message": "Mural ID is required."}
    if not condition_observations:
        return {"success": False, "message": "Inspection observations are required."}
    if not evidence_reference:
        return {"success": False, "message": "An inspection evidence reference is required."}

    with get_connection() as conn:
        mural = conn.execute("SELECT mural_id FROM murals WHERE mural_id = ?", (mural_id,)).fetchone()
        if mural is None:
            return {"success": False, "message": f"Mural '{mural_id}' was not found."}
        cursor = conn.execute(
            "INSERT INTO inspections (mural_id, inspection_date, condition_observations, evidence_reference, inspector_name) "
            "VALUES (?, ?, ?, ?, ?)",
            (mural_id, date.today().isoformat(), condition_observations, evidence_reference, inspector_name),
        )
        inspection_id = cursor.lastrowid

    return {"success": True, "inspection_id": inspection_id, "message": f"Inspection {inspection_id} recorded for mural {mural_id}."}
