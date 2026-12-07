from src.database import get_connection


def add_mural(
    mural_id,
    mural_name,
    location,
    surface_type,
    current_condition,
    description=""
):
    """Register a new mural."""

    with get_connection() as conn:
        conn.execute("""
            INSERT INTO murals (
                mural_id,
                mural_name,
                location,
                surface_type,
                current_condition,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            mural_id,
            mural_name,
            location,
            surface_type,
            current_condition,
            description
        ))

    return {
        "success": True,
        "message": f"Mural {mural_id} registered successfully."
    }


def get_mural(mural_id):
    """Retrieve a mural using its unique ID."""

    with get_connection() as conn:
        mural = conn.execute("""
            SELECT *
            FROM murals
            WHERE mural_id = ?
        """, (mural_id,)).fetchone()

    return dict(mural) if mural else None


def list_murals():
    """Retrieve all registered murals."""

    with get_connection() as conn:
        murals = conn.execute("""
            SELECT *
            FROM murals
            ORDER BY mural_id
        """).fetchall()

    return [dict(mural) for mural in murals]


def update_mural_condition(mural_id, new_condition):
    """Update the recorded condition of a mural."""

    allowed_conditions = {"good", "moderate", "poor"}

    if new_condition not in allowed_conditions:
        raise ValueError("Invalid mural condition.")

    with get_connection() as conn:
        cursor = conn.execute("""
            UPDATE murals
            SET current_condition = ?
            WHERE mural_id = ?
        """, (new_condition, mural_id))

    if cursor.rowcount == 0:
        return {
            "success": False,
            "message": f"Mural {mural_id} was not found."
        }

    return {
        "success": True,
        "message": f"Condition updated for mural {mural_id}."
    }