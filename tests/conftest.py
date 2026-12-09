import pytest
from pathlib import Path

import src.database as database


@pytest.fixture(autouse=True)
def isolate_test_database(tmp_path, monkeypatch):
    """
    Give every test its own temporary SQLite database.

    This prevents tests from changing the application's
    persistent database or depending on previous test runs.
    """

    test_data_dir = tmp_path / "data"
    test_database_path = test_data_dir / "test_muralguard.db"

    monkeypatch.setattr(database, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(database, "DATABASE_PATH", test_database_path)

    # Create a fresh schema for this test.
    database.initialize_database()

    yield
