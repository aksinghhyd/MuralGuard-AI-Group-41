import sqlite3

from src.database import get_connection


def add_material(material_name, material_category, description="", properties=""):
    """Register a new conservation material."""

    if not material_name or not material_name.strip():
        return {"success": False, "message": "Material name is required."}

    if not material_category or not material_category.strip():
        return {"success": False, "message": "Material category is required."}

    try:
        with get_connection() as conn:
            cursor = conn.execute(
                """
                INSERT INTO materials (
                    material_name,
                    material_category,
                    description,
                    properties
                )
                VALUES (?, ?, ?, ?)
            """,
                (
                    material_name.strip(),
                    material_category.strip(),
                    description,
                    properties,
                ),
            )

            material_id = cursor.lastrowid

        return {
            "success": True,
            "material_id": material_id,
            "message": f"Material '{material_name}' registered successfully.",
        }

    except sqlite3.IntegrityError:
        return {
            "success": False,
            "message": f"Material '{material_name}' already exists.",
        }


def get_material(material_name):
    """Retrieve a material by its name."""

    with get_connection() as conn:
        row = conn.execute(
            """
            SELECT *
            FROM materials
            WHERE material_name = ?
        """,
            (material_name,),
        ).fetchone()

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
