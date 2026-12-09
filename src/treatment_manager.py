import re
from collections.abc import Iterable

from src.database import get_connection
from src.material_validator import check_material_compatibility
from src.approval_manager import list_approvals

# Configurable demonstration roles, not real-world regulatory requirements.
DEFAULT_REQUIRED_APPROVAL_TYPES = (
    "conservation_specialist",
    "project_authority",
)

# These are execution states. Eligibility evaluation must not overwrite them.
PROTECTED_EXECUTION_STATUSES = {"in_progress", "completed"}


def _clean_text(value):
    """Return trimmed text, or an empty string for None/non-string values."""
    return value.strip() if isinstance(value, str) else ""


def _normalize_approval_type(value):
    """Normalize approval labels to a stable snake_case comparison key."""
    if not isinstance(value, str):
        return ""
    normalized = re.sub(r"[\s-]+", "_", value.strip().lower())
    normalized = re.sub(r"[^a-z0-9_]+", "", normalized)
    return re.sub(r"_+", "_", normalized).strip("_")


def _validate_required_approval_types(required_approval_types):
    """Validate and normalize the configured mandatory approval types."""
    if required_approval_types is None:
        values = DEFAULT_REQUIRED_APPROVAL_TYPES
    elif isinstance(required_approval_types, str) or not isinstance(
        required_approval_types, Iterable
    ):
        return None, "Required approval types must be supplied as a list or tuple."
    else:
        values = required_approval_types

    normalized = []
    for value in values:
        approval_type = _normalize_approval_type(value)
        if not approval_type:
            return None, "Required approval types cannot contain blank or invalid values."
        if approval_type not in normalized:
            normalized.append(approval_type)

    return tuple(normalized), None


def create_treatment(mural_id, material_name, proposed_treatment, treatment_description=""):
    """Create a proposed treatment in pending_validation status."""
    mural_id = _clean_text(mural_id)
    material_name = _clean_text(material_name)
    proposed_treatment = _clean_text(proposed_treatment)
    treatment_description = _clean_text(treatment_description)

    if not mural_id:
        return {"success": False, "message": "Mural ID is required."}
    if not material_name:
        return {"success": False, "message": "Material name is required."}
    if not proposed_treatment:
        return {"success": False, "message": "Proposed treatment is required."}

    with get_connection() as conn:
        mural = conn.execute(
            "SELECT mural_id FROM murals WHERE mural_id = ?", (mural_id,)
        ).fetchone()
        if mural is None:
            return {"success": False, "message": f"Mural '{mural_id}' was not found."}

        material = conn.execute(
            "SELECT material_id FROM materials WHERE material_name = ?",
            (material_name,),
        ).fetchone()
        if material is None:
            return {
                "success": False,
                "message": f"Material '{material_name}' is not registered.",
            }

        cursor = conn.execute(
            """
            INSERT INTO treatments (
                mural_id, material_id, proposed_treatment,
                treatment_description, status
            ) VALUES (?, ?, ?, ?, 'pending_validation')
            """,
            (mural_id, material["material_id"], proposed_treatment, treatment_description),
        )
        treatment_id = cursor.lastrowid

    return {
        "success": True,
        "treatment_id": treatment_id,
        "status": "pending_validation",
        "message": f"Treatment {treatment_id} created and is pending validation.",
    }


def get_treatment(treatment_id):
    """Retrieve a treatment with its mural and material details."""
    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT t.*, m.mural_name, m.location, m.surface_type,
                   mat.material_name, mat.material_category
            FROM treatments t
            JOIN murals m ON m.mural_id = t.mural_id
            JOIN materials mat ON mat.material_id = t.material_id
            WHERE t.treatment_id = ?
            """,
            (treatment_id,),
        ).fetchone()

    return dict(row) if row else None


def _get_latest_approvals(treatment_id):
    """Return all approval rows and the latest row for each normalized type.

    `updated_at` is the primary ordering key. `approval_id` breaks ties when
    SQLite timestamps have the same one-second resolution.
    """
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT *
            FROM approvals
            WHERE treatment_id = ?
            ORDER BY COALESCE(datetime(updated_at), '0001-01-01 00:00:00') ASC,
                     approval_id ASC
            """,
            (treatment_id,),
        ).fetchall()

    approvals = [dict(row) for row in rows]
    latest_by_type = {}
    for approval in approvals:
        key = _normalize_approval_type(approval.get("approval_type"))
        if key:
            # Rows are ascending by timestamp/id, so later rows replace earlier ones.
            latest_by_type[key] = approval

    return approvals, latest_by_type


def evaluate_treatment(
    treatment_id,
    required_approval_types=None,
    require_inspection_evidence=True,
):
    """Evaluate configured workflow prerequisites for a proposed treatment.

    The returned `status` is the current eligibility result (`eligible` or
    `blocked`). The database treatment `status` remains an execution/workflow
    state. In-progress and completed treatments are never overwritten by this
    evaluation. This deterministic check is not conservation certification.
    """
    required_types, validation_error = _validate_required_approval_types(
        required_approval_types
    )
    if validation_error:
        return {
            "success": False,
            "eligible": False,
            "status": "invalid_configuration",
            "blockers": [validation_error],
            "message": validation_error,
        }

    treatment = get_treatment(treatment_id)
    if treatment is None:
        return {
            "success": False,
            "eligible": False,
            "status": "not_found",
            "blockers": [f"Treatment '{treatment_id}' was not found."],
            "message": f"Treatment '{treatment_id}' was not found.",
        }

    blockers = []
    compatibility = check_material_compatibility(
        treatment["surface_type"], treatment["material_name"]
    )

    if compatibility.get("status") != "compatible":
        blockers.append(
            "Material compatibility is not confirmed: "
            f"{compatibility.get('status', 'unknown')}."
        )
    elif not _clean_text(compatibility.get("source_reference")):
        blockers.append("The compatibility rule has no supporting source reference.")

    inspection = None
    if require_inspection_evidence:
        with get_connection() as conn:
            inspection = conn.execute(
                """
                SELECT inspection_id, inspection_date,
                       condition_observations, evidence_reference
                FROM inspections
                WHERE mural_id = ?
                  AND evidence_reference IS NOT NULL
                  AND TRIM(evidence_reference) <> ''
                ORDER BY inspection_date DESC, inspection_id DESC
                LIMIT 1
                """,
                (treatment["mural_id"],),
            ).fetchone()
        if inspection is None:
            blockers.append("Required inspection evidence is missing.")

    approvals, latest_by_type = _get_latest_approvals(treatment_id)

    for approval_type in required_types:
        latest = latest_by_type.get(approval_type)
        if latest is None:
            blockers.append(
                f"Required approval '{approval_type}' has not been recorded."
            )
            continue

        approval_status = _clean_text(latest.get("approval_status")).lower()
        if approval_status == "rejected":
            blockers.append(f"Required approval '{approval_type}' was rejected.")
        elif approval_status != "approved":
            blockers.append(f"Required approval '{approval_type}' is pending.")
        elif not _clean_text(latest.get("evidence_reference")):
            blockers.append(
                f"Approved decision '{approval_type}' has no evidence reference."
            )

    # A latest rejected decision for any recorded approval type remains a blocker,
    # preserving the original workflow's conservative rejection behaviour.
    for approval_type, latest in latest_by_type.items():
        if _clean_text(latest.get("approval_status")).lower() == "rejected":
            display_type = _clean_text(latest.get("approval_type")) or approval_type
            message = f"Approval '{display_type}' was rejected."
            if message not in blockers:
                blockers.append(message)

    eligible = not blockers
    eligibility_status = "eligible" if eligible else "blocked"
    current_execution_status = treatment["status"]
    status_updated = current_execution_status not in PROTECTED_EXECUTION_STATUSES

    if status_updated:
        with get_connection() as conn:
            conn.execute(
                "UPDATE treatments SET status = ? WHERE treatment_id = ?",
                (eligibility_status, treatment_id),
            )
        resulting_treatment_status = eligibility_status
    else:
        resulting_treatment_status = current_execution_status

    if eligible:
        message = "Treatment is eligible under the configured workflow checks."
    else:
        message = (
            "Treatment is blocked. Resolve the listed prerequisites before proceeding."
        )

    if not status_updated:
        message += (
            f" Existing execution status '{current_execution_status}' was preserved."
        )

    return {
        "success": True,
        "treatment_id": treatment_id,
        "eligible": eligible,
        "status": eligibility_status,
        "eligibility_status": eligibility_status,
        "treatment_status": resulting_treatment_status,
        "status_updated": status_updated,
        "blockers": blockers,
        "compatibility": compatibility,
        "inspection_evidence_found": inspection is not None,
        "approvals": approvals,
        "latest_approvals": list(latest_by_type.values()),
        "required_approval_types": list(required_types),
        "message": message,
    }
