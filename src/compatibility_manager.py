import logging
import sqlite3

from src.database import get_connection

logger = logging.getLogger(__name__)


def add_compatibility_rule(
    surface_type, material_name, compatibility_status, rationale, source_reference=""
):
    """Register a documented compatible or incompatible rule."""

    allowed_statuses = {"compatible", "incompatible"}

    if compatibility_status not in allowed_statuses:
        logger.warning(
            "Compatibility rule rejected for '%s': invalid status '%s'",
            material_name,
            compatibility_status,
        )
        return {
            "success": False,
            "message": (
                "Invalid compatibility status. " "Use 'compatible' or 'incompatible'."
            ),
        }

    if not surface_type or not surface_type.strip():
        logger.warning("Compatibility rule rejected: surface type is required")
        return {"success": False, "message": "Surface type is required."}

    if not rationale or not rationale.strip():
        logger.warning("Compatibility rule rejected: rationale is required")
        return {"success": False, "message": "A rationale is required."}

    with get_connection() as conn:
        material = conn.execute(
            """
            SELECT material_id
            FROM materials
            WHERE material_name = ?
        """,
            (material_name,),
        ).fetchone()

        if material is None:
            logger.warning(
                "Compatibility rule rejected: material '%s' is not registered",
                material_name,
            )
            return {
                "success": False,
                "message": f"Material '{material_name}' was not found.",
            }

        try:
            conn.execute(
                """
                INSERT INTO compatibility_rules (
                    surface_type,
                    material_id,
                    compatibility_status,
                    rationale,
                    source_reference
                )
                VALUES (?, ?, ?, ?, ?)
            """,
                (
                    surface_type.strip(),
                    material["material_id"],
                    compatibility_status,
                    rationale.strip(),
                    source_reference,
                ),
            )

        except sqlite3.IntegrityError:
            logger.warning(
                "Compatibility rule already exists for surface '%s' and material '%s'",
                surface_type,
                material_name,
            )
            return {
                "success": False,
                "message": (
                    "A compatibility rule already exists for "
                    "this surface and material combination."
                ),
            }

    logger.info(
        "Registered '%s' compatibility for material '%s' on surface '%s'",
        compatibility_status,
        material_name,
        surface_type.strip(),
    )
    return {"success": True, "message": "Compatibility rule registered successfully."}


def check_material_compatibility(surface_type, material_name):
    """Return the documented compatibility result or ``unknown``."""

    if not surface_type or not material_name:
        logger.warning(
            "Compatibility check incomplete: surface type and material are required"
        )
        return {
            "status": "unknown",
            "rationale": "Surface type and material name are required.",
            "source_reference": None,
        }

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT
                m.material_name,
                m.material_category,
                cr.surface_type,
                cr.compatibility_status,
                cr.rationale,
                cr.source_reference
            FROM materials m
            LEFT JOIN compatibility_rules cr
                ON m.material_id = cr.material_id
                AND cr.surface_type = ?
            WHERE m.material_name = ?
        """,
            (surface_type.strip(), material_name.strip()),
        ).fetchone()

    if row is None:
        logger.info(
            "Compatibility is unknown: material '%s' is not registered",
            material_name,
        )
        return {
            "status": "unknown",
            "rationale": (
                f"Material '{material_name}' is not registered "
                "in the material catalogue."
            ),
            "source_reference": None,
        }

    if row["compatibility_status"] is None:
        logger.info(
            "Compatibility is unknown: no rule for material '%s' on surface '%s'",
            material_name,
            surface_type,
        )
        return {
            "status": "unknown",
            "rationale": (
                f"No documented compatibility rule exists for "
                f"'{material_name}' on '{surface_type}'."
            ),
            "source_reference": None,
        }

    logger.info(
        "Compatibility check for material '%s' on surface '%s': %s",
        row["material_name"],
        row["surface_type"],
        row["compatibility_status"],
    )
    return {
        "status": row["compatibility_status"],
        "material_name": row["material_name"],
        "material_category": row["material_category"],
        "surface_type": row["surface_type"],
        "rationale": row["rationale"],
        "source_reference": row["source_reference"],
    }
