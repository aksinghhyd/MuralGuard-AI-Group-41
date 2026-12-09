"""Idempotent synthetic demonstration data for MuralGuard AI Phase I."""

from src.database import get_connection, initialize_database


def seed_murals():
    """Insert synthetic murals, materials, rules and inspection evidence."""
    initialize_database()

    murals = [
        ("M-101", "Heritage Village Mural", "Hyderabad", "lime_plaster", "moderate",
         "Synthetic record. Minor surface cracking and paint deterioration."),
        ("M-102", "Community Heritage Wall", "Warangal", "sandstone", "good",
         "Synthetic record. Surface is generally stable with minor discoloration."),
        ("M-103", "Historic Market Mural", "Secunderabad", "cement_plaster", "poor",
         "Synthetic record. Visible flaking and moisture-related deterioration."),
    ]
    materials = [
        ("limewash", "mineral coating", "Synthetic demonstration material", "water-based mineral finish"),
        ("acrylic_paint", "polymer coating", "Synthetic demonstration material", "polymer-based coating"),
        ("lime_mortar", "mortar", "Synthetic demonstration material", "lime-based repair mortar"),
    ]

    with get_connection() as conn:
        conn.executemany(
            "INSERT OR IGNORE INTO murals (mural_id, mural_name, location, surface_type, current_condition, description) VALUES (?, ?, ?, ?, ?, ?)",
            murals,
        )
        conn.executemany(
            "INSERT OR IGNORE INTO materials (material_name, material_category, description, properties) VALUES (?, ?, ?, ?)",
            materials,
        )
        material_ids = {
            row["material_name"]: row["material_id"]
            for row in conn.execute("SELECT material_id, material_name FROM materials").fetchall()
        }
        rules = [
            ("lime_plaster", material_ids["limewash"], "compatible", "Synthetic rule for demonstration only", "SYNTHETIC-REF-COMP-001"),
            ("lime_plaster", material_ids["acrylic_paint"], "incompatible", "Synthetic rule for demonstration only", "SYNTHETIC-REF-COMP-002"),
            ("sandstone", material_ids["lime_mortar"], "compatible", "Synthetic rule for demonstration only", "SYNTHETIC-REF-COMP-003"),
        ]
        conn.executemany(
            "INSERT OR IGNORE INTO compatibility_rules (surface_type, material_id, compatibility_status, rationale, source_reference) VALUES (?, ?, ?, ?, ?)",
            rules,
        )

    print("Synthetic mural, material and compatibility data are ready. Add inspection evidence through the chat workflow.")


if __name__ == "__main__":
    seed_murals()
