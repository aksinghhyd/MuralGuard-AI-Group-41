from src.database import get_connection, initialize_database


def seed_murals():
    """Insert synthetic mural records for application testing."""

    initialize_database()

    murals = [
        (
            "M-101",
            "Heritage Village Mural",
            "Hyderabad",
            "lime_plaster",
            "moderate",
            "Synthetic record. Minor surface cracking and paint deterioration."
        ),
        (
            "M-102",
            "Community Heritage Wall",
            "Warangal",
            "sandstone",
            "good",
            "Synthetic record. Surface is generally stable with minor discoloration."
        ),
        (
            "M-103",
            "Historic Market Mural",
            "Secunderabad",
            "cement_plaster",
            "poor",
            "Synthetic record. Visible flaking and moisture-related deterioration."
        )
    ]

    with get_connection() as conn:
        conn.executemany("""
            INSERT OR IGNORE INTO murals (
                mural_id,
                mural_name,
                location,
                surface_type,
                current_condition,
                description
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, murals)

    print("Synthetic mural records inserted successfully.")


if __name__ == "__main__":
    seed_murals()