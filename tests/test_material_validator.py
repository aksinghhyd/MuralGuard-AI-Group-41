
import uuid

import pytest

from src.database import initialize_database, get_connection
from src.material_validator import (
    add_material,
    get_material,
    list_materials,
    add_compatibility_rule,
    check_material_compatibility
)


@pytest.fixture
def test_material():
    """Create a temporary material and remove it after testing."""

    initialize_database()

    material_name = f"Test Material {uuid.uuid4().hex[:8]}"

    result = add_material(
        material_name,
        "test_category",
        "Synthetic test material",
        "Test properties"
    )

    assert result["success"] is True

    yield material_name

    with get_connection() as conn:
        conn.execute("""
            DELETE FROM compatibility_rules
            WHERE material_id = (
                SELECT material_id
                FROM materials
                WHERE material_name = ?
            )
        """, (material_name,))

        conn.execute("""
            DELETE FROM materials
            WHERE material_name = ?
        """, (material_name,))


def test_add_material(test_material):
    material = get_material(test_material)

    assert material is not None
    assert material["material_name"] == test_material


def test_list_materials(test_material):
    materials = list_materials()

    names = [item["material_name"] for item in materials]

    assert test_material in names


def test_duplicate_material_rejected(test_material):
    result = add_material(
        test_material,
        "test_category"
    )

    assert result["success"] is False


def test_compatible_material_rule(test_material):
    result = add_compatibility_rule(
        "test_surface",
        test_material,
        "compatible",
        "Synthetic test evidence",
        "TEST-REF-001"
    )

    assert result["success"] is True

    validation = check_material_compatibility(
        "test_surface",
        test_material
    )

    assert validation["status"] == "compatible"
    assert validation["source_reference"] == "TEST-REF-001"


def test_incompatible_material_rule(test_material):
    add_compatibility_rule(
        "test_surface",
        test_material,
        "incompatible",
        "Synthetic incompatibility test",
        "TEST-REF-002"
    )

    validation = check_material_compatibility(
        "test_surface",
        test_material
    )

    assert validation["status"] == "incompatible"


def test_unknown_compatibility(test_material):
    validation = check_material_compatibility(
        "unknown_surface",
        test_material
    )

    assert validation["status"] == "unknown"


def test_unregistered_material():
    validation = check_material_compatibility(
        "lime_plaster",
        "Material That Does Not Exist"
    )

    assert validation["status"] == "unknown"


def test_invalid_compatibility_status(test_material):
    result = add_compatibility_rule(
        "test_surface",
        test_material,
        "unknown",
        "Invalid test rule"
    )

    assert result["success"] is False
