import json

import pytest

from aircraft_catalog.catalog import Catalog
from aircraft_catalog.errors import (
    CorruptedFileError,
    DuplicateIDError,
    IncorrectEntityError,
    NotSupportedFormatVersionError,
    ObjectNotFoundError,
)
from aircraft_catalog.models import AircraftPart
from aircraft_catalog.storage import load_catalog, save_catalog


def test_create_part():
    part = AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 50)
    assert part.mass_grams == 50


def test_invalid_part():
    with pytest.raises(IncorrectEntityError):
        AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 0)


def test_add_get_remove():
    catalog = Catalog()
    part = AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 50)

    catalog.add(part)
    assert catalog.get("AP-001") == part
    assert "AP-001" in catalog
    assert len(catalog) == 1

    catalog.remove("AP-001")
    assert len(catalog) == 0

    with pytest.raises(ObjectNotFoundError):
        catalog.remove("AP-001")


def test_duplicate_id():
    catalog = Catalog()
    part = AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 50)

    catalog.add(part)

    with pytest.raises(DuplicateIDError):
        catalog.add(part)


def test_search_and_order():
    catalog = Catalog()
    bearing = AircraftPart("AP-002", "Подшипник", "Шасси", 2024, "AeroParts", 350)
    bolt = AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 50)

    catalog.add(bearing)
    catalog.add(bolt)

    assert catalog.find_by_name("БОЛТ") == [bolt]
    assert catalog.find_by_category("Шасси") == [bearing, bolt]
    assert list(catalog) == [bearing, bolt]


def test_save_and_load(tmp_path):
    path = str(tmp_path / "parts.json")
    catalog = Catalog()
    part = AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 50)
    catalog.add(part)

    save_catalog(catalog, path)
    loaded = load_catalog(path)

    assert list(loaded) == [part]


def test_invalid_json(tmp_path):
    path = tmp_path / "parts.json"
    path.write_text("{", encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        load_catalog(str(path))


def test_unknown_version(tmp_path):
    path = tmp_path / "parts.json"
    path.write_text('{"format_version": 99, "items": []}', encoding="utf-8")

    with pytest.raises(NotSupportedFormatVersionError):
        load_catalog(str(path))


def test_failed_load_keeps_old_catalog(tmp_path):
    catalog = Catalog()
    old_part = AircraftPart("AP-001", "Болт", "Шасси", 2024, "AeroParts", 50)
    catalog.add(old_part)

    data = {
        "format_version": 1,
        "items": [
            {
                "id": "AP-002",
                "name": "Подшипник",
                "category": "Шасси",
                "manufacture_year": 2024,
                "manufacturer": "AeroParts",
                "mass_grams": 350,
            },
            {},
        ],
    }
    path = tmp_path / "parts.json"
    path.write_text(json.dumps(data), encoding="utf-8")

    with pytest.raises(CorruptedFileError):
        catalog = load_catalog(str(path))

    assert list(catalog) == [old_part]