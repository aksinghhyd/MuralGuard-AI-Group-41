import uuid
import pytest

from src.database import get_connection, initialize_database
from src.seed_data import seed_murals
from src.mural_manager import (
    add_mural,
    get_mural,
    list_murals,
    update_mural_condition
)


@pytest.fixture(autouse=True)
def prepare_data():
    """Initialize the database and insert synthetic mural records."""

    initialize_database()
    seed_murals()


def test_get_existing_mural():
    mural = get_mural("M-101")

    assert mural is not None
    assert mural["mural_name"] == "Heritage Village Mural"


def test_get_non_existing_mural():
    mural = get_mural("M-999")

    assert mural is None


def test_list_murals():
    murals = list_murals()

    assert len(murals) >= 3


def test_add_new_mural():
    """Verify that a new mural can be registered and retrieved."""

    test_mural_id = f"M-TEST-{uuid.uuid4().hex[:8]}"

    result = add_mural(
        test_mural_id,
        "Test Mural",
        "Hyderabad",
        "lime_plaster",
        "good",
        "Synthetic test record"
    )

    assert result["success"] is True

    mural = get_mural(test_mural_id)

    assert mural is not None
    assert mural["mural_id"] == test_mural_id
    assert mural["mural_name"] == "Test Mural"

    # Remove the temporary test record.
    with get_connection() as conn:
        conn.execute(
            "DELETE FROM murals WHERE mural_id = ?",
            (test_mural_id,)
        )

    assert get_mural(test_mural_id) is None


def test_update_mural_condition():
    result = update_mural_condition("M-102", "moderate")

    assert result["success"] is True
    assert get_mural("M-102")["current_condition"] == "moderate"


def test_invalid_condition():
    with pytest.raises(ValueError):
        update_mural_condition("M-101", "unknown")