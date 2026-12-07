from src.database import initialize_database, get_table_names


def test_database_tables_created():
    initialize_database()

    expected_tables = {
        "murals",
        "inspections",
        "materials",
        "compatibility_rules",
        "treatments",
        "approvals",
        "conversation_history"
    }

    actual_tables = set(get_table_names())

    assert expected_tables.issubset(actual_tables)


if __name__ == "__main__":
    test_database_tables_created()
    print("Database verification passed.")
