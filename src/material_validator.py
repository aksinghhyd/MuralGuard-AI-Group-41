
import sqlite3

from src.database import get_connection


# --------------------------------------------------
# MATERIAL MANAGEMENT
# --------------------------------------------------

def add_material(
    material_name,
    material_category,
    description="",
    properties=""
):
    """Register a new conservation material."""

    if not material_name or not material_name.strip():
        return {
            "success": False,
            "message": "Material name is required."
        }

    if not material_category or not material_category.strip():
        return {
            "success": False,
            "message": "Material category is required."
        }

    try:
        with get_connection() as conn:
            cursor = conn.execute("""
                INSERT INTO materials (
                    material_name,
                    material_category,
                    description,
                    properties
                )
                VALUES (?, ?, ?, ?)
            """, (
                material_name.strip(),
                material_category.strip(),
                description,
                properties
            ))

            material_id = cursor.lastrowid

        return {
            "success": True,
            "material_id": material_id,
            "message": f"Material '{material_name}' registered successfully."
        }

    except sqlite3.IntegrityError:
        return {
            "success": False,
            "message": f"Material '{material_name}' already exists."
        }


def get_material(material_name):
    """Retrieve a material by its name."""

    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM materials
            WHERE material_name = ?
        """, (material_name,)).fetchone()

    return dict(row) if row else None


def list_materials():
    """Return all registered materials."""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM materials
            ORDER BY material_name
        """).fetchall()

    return [dict(row) for row in rows]


# --------------------------------------------------
# COMPATIBILITY RULE MANAGEMENT
# --------------------------------------------------

def add_compatibility_rule(
    surface_type,
    material_name,
    compatibility_status,
    rationale,
    source_reference=""
):
    """
    Register a compatibility rule.

    Allowed statuses:
    - compatible
    - incompatible

    Unknown is not stored as a rule.
    It is returned by the validator when no rule exists.
    """

    allowed_statuses = {"compatible", "incompatible"}

    if compatibility_status not in allowed_statuses:
        return {
            "success": False,
            "message": (
                "Invalid compatibility status. "
                "Use 'compatible' or 'incompatible'."
            )
        }

    if not surface_type or not surface_type.strip():
        return {
            "success": False,
            "message": "Surface type is required."
        }

    if not rationale or not rationale.strip():
        return {
            "success": False,
            "message": "A rationale is required."
        }

    with get_connection() as conn:

        material = conn.execute("""
            SELECT material_id
            FROM materials
            WHERE material_name = ?
        """, (material_name,)).fetchone()

        if material is None:
            return {
                "success": False,
                "message": f"Material '{material_name}' was not found."
            }

        try:
            conn.execute("""
                INSERT INTO compatibility_rules (
                    surface_type,
                    material_id,
                    compatibility_status,
                    rationale,
                    source_reference
                )
                VALUES (?, ?, ?, ?, ?)
            """, (
                surface_type.strip(),
                material["material_id"],
                compatibility_status,
                rationale.strip(),
                source_reference
            ))

        except sqlite3.IntegrityError:
            return {
                "success": False,
                "message": (
                    "A compatibility rule already exists for "
                    "this surface and material combination."
                )
            }

    return {
        "success": True,
        "message": "Compatibility rule registered successfully."
    }


# --------------------------------------------------
# MATERIAL COMPATIBILITY VALIDATION
# --------------------------------------------------

def check_material_compatibility(surface_type, material_name):
    """
    Check whether a material has a documented compatibility
    rule for the specified mural surface.

    Returns:
    - compatible
    - incompatible
    - unknown
    """

    if not surface_type or not material_name:
        return {
            "status": "unknown",
            "rationale": "Surface type and material name are required.",
            "source_reference": None
        }

    with get_connection() as conn:

        row = conn.execute("""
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
        """, (
            surface_type.strip(),
            material_name.strip()
        )).fetchone()

    if row is None:
        return {
            "status": "unknown",
            "rationale": (
                f"Material '{material_name}' is not registered "
                "in the material catalogue."
            ),
            "source_reference": None
        }

    if row["compatibility_status"] is None:
        return {
            "status": "unknown",
            "rationale": (
                f"No documented compatibility rule exists for "
                f"'{material_name}' on '{surface_type}'."
            ),
            "source_reference": None
        }

    return {
        "status": row["compatibility_status"],
        "material_name": row["material_name"],
        "material_category": row["material_category"],
        "surface_type": row["surface_type"],
        "rationale": row["rationale"],
        "source_reference": row["source_reference"]
    }
