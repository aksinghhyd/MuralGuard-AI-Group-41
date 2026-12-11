
import sqlite3
from pathlib import Path

# --------------------------------------------------
# DATABASE CONFIGURATION
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[1]
# Create the data directory before SQLite opens the database file.
DATA_DIR = PROJECT_ROOT / "data"
DATABASE_PATH = DATA_DIR / "muralguard.db"


def get_connection():
    """
    Establish a connection to the SQLite database.
    Foreign key enforcement is enabled for each connection.
    """

    DATA_DIR.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    # SQLite requires foreign-key enforcement to be enabled for each connection.
    connection.execute("PRAGMA foreign_keys = ON")

    return connection


# --------------------------------------------------
# DATABASE TABLE CREATION
# --------------------------------------------------

def initialize_database():
    """
    Create all MuralGuard AI database tables
    if they do not already exist.
    """

    with get_connection() as conn:

        # 1. MURALS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS murals (
                mural_id TEXT PRIMARY KEY,
                mural_name TEXT NOT NULL,
                location TEXT NOT NULL,
                surface_type TEXT NOT NULL,
                current_condition TEXT NOT NULL,
                description TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # 2. INSPECTIONS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS inspections (
                inspection_id INTEGER PRIMARY KEY AUTOINCREMENT,
                mural_id TEXT NOT NULL,
                inspection_date TEXT NOT NULL,
                condition_observations TEXT NOT NULL,
                evidence_reference TEXT,
                inspector_name TEXT,
                FOREIGN KEY (mural_id)
                    REFERENCES murals(mural_id)
            )
        """)

        # 3. MATERIALS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS materials (
                material_id INTEGER PRIMARY KEY AUTOINCREMENT,
                material_name TEXT NOT NULL UNIQUE,
                material_category TEXT NOT NULL,
                description TEXT,
                properties TEXT
            )
        """)

        # 4. COMPATIBILITY RULES
        conn.execute("""
            CREATE TABLE IF NOT EXISTS compatibility_rules (
                rule_id INTEGER PRIMARY KEY AUTOINCREMENT,
                surface_type TEXT NOT NULL,
                material_id INTEGER NOT NULL,
                compatibility_status TEXT NOT NULL
                    CHECK (
                        compatibility_status IN (
                            'compatible',
                            'incompatible'
                        )
                    ),
                rationale TEXT NOT NULL,
                source_reference TEXT,
                UNIQUE (surface_type, material_id),
                FOREIGN KEY (material_id)
                    REFERENCES materials(material_id)
            )
        """)

        # 5. TREATMENTS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS treatments (
                treatment_id INTEGER PRIMARY KEY AUTOINCREMENT,
                mural_id TEXT NOT NULL,
                material_id INTEGER NOT NULL,
                proposed_treatment TEXT NOT NULL,
                treatment_description TEXT,
                status TEXT NOT NULL DEFAULT 'pending_validation'
                    CHECK (
                        status IN (
                            'pending_validation',
                            'blocked',
                            'eligible',
                            'in_progress',
                            'completed'
                        )
                    ),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (mural_id)
                    REFERENCES murals(mural_id),
                FOREIGN KEY (material_id)
                    REFERENCES materials(material_id)
            )
        """)

        # 6. APPROVALS
        conn.execute("""
            CREATE TABLE IF NOT EXISTS approvals (
                approval_id INTEGER PRIMARY KEY AUTOINCREMENT,
                treatment_id INTEGER NOT NULL,
                approval_type TEXT NOT NULL,
                reviewer_name TEXT,
                approval_status TEXT NOT NULL DEFAULT 'pending'
                    CHECK (
                        approval_status IN (
                            'pending',
                            'approved',
                            'rejected'
                        )
                    ),
                evidence_reference TEXT,
                comments TEXT,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (treatment_id)
                    REFERENCES treatments(treatment_id)
            )
        """)

        # 7. CONVERSATION HISTORY
        conn.execute("""
            CREATE TABLE IF NOT EXISTS conversation_history (
                message_id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL
                    CHECK (role IN ('user', 'assistant', 'system')),
                message TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

    print("MuralGuard AI database initialized successfully.")
    print(f"Database location: {DATABASE_PATH}")


# --------------------------------------------------
# DATABASE VERIFICATION
# --------------------------------------------------

def get_table_names():
    """Return the names of all application tables."""

    with get_connection() as conn:
        rows = conn.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

    return [row["name"] for row in rows]


if __name__ == "__main__":
    initialize_database()

    print("\nTables created:")
    for table in get_table_names():
        print(f"- {table}")
