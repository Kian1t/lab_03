import json
from dataclasses import FrozenInstanceError, asdict

import pytest

from aircraft_catalog.catalog import Catalog
from aircraft_catalog.models import AircraftPart
from aircraft_catalog.storage import load_catalog, save_catalog


def test_part_is_immutable():
    part = AircraftPart("A", "Болт", "Шасси", 2024, "AeroParts", 50)

    with pytest.raises(FrozenInstanceError):
        part.id = "B"

    with pytest.raises(FrozenInstanceError):
        part.category = "Крыло"


def test_undo_add_updates_category_index():
    catalog = Catalog()
    part = AircraftPart("A", "Болт", "Шасси", 2024, "AeroParts", 50)
    catalog.add(part)
    assert catalog.find_by_category("Шасси") == [part]

    assert catalog.undo()
    assert "A" not in catalog
    assert catalog.find_by_category("Шасси") == []
    assert not catalog.undo()


def test_undo_remove_restores_order_and_index():
    catalog = Catalog()
    first = AircraftPart("A", "Болт", "Шасси", 2024, "AeroParts", 50)
    middle = AircraftPart("B", "Гайка", "Шасси", 2024, "AeroParts", 20)
    last = AircraftPart("C", "Шайба", "Шасси", 2024, "AeroParts", 10)

    for part in (first, middle, last):
        catalog.add(part)

    catalog.remove("B")
    assert catalog.find_by_category("Шасси") == [first, last]

    assert catalog.undo()
    assert list(catalog) == [first, middle, last]
    assert catalog.find_by_category("Шасси") == [first, middle, last]
    assert not catalog.undo()


def test_migrate_v1_to_v2(tmp_path):
    part = AircraftPart("A", "Болт", "Шасси", 2024, "AeroParts", 50)
    old_path = tmp_path / "v1.json"
    new_path = tmp_path / "v2.json"

    old_data = {"format_version": 1, "items": [asdict(part)]}
    old_path.write_text(json.dumps(old_data), encoding="utf-8")

    catalog = load_catalog(str(old_path))
    assert list(catalog) == [part]
    assert not catalog.undo()

    save_catalog(catalog, str(new_path))

    new_data = json.loads(new_path.read_text(encoding="utf-8"))
    assert new_data["format_version"] == 2
    assert new_data["items"][0]["weight_grams"] == 50
    assert "mass_grams" not in new_data["items"][0]
    assert list(load_catalog(str(new_path))) == [part]