import json
from dataclasses import asdict

from .catalog import Catalog
from .errors import (
    CorruptedFileError,
    DuplicateIDError,
    IncorrectEntityError,
    NotSupportedFormatVersionError,
)
from .models import AircraftPart


def save_catalog(catalog: Catalog, path: str) -> None:
    items = []
    for part in catalog:
        item = asdict(part)
        item["weight_grams"] = item.pop("mass_grams")
        items.append(item)

    data = {"format_version": 2, "items": items}
    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, indent=2, ensure_ascii=False)


def load_catalog(path: str) -> Catalog:
    try:
        with open(path, "r", encoding="utf-8") as file:
            data = json.load(file)
    except ValueError:
        raise CorruptedFileError("Не удалось прочитать JSON")

    if not isinstance(data, dict):
        raise CorruptedFileError("В корне JSON должен быть объект")

    version = data.get("format_version")
    if type(version) is not int:
        raise CorruptedFileError("format_version должен быть целым числом")
    if version not in (1, 2):
        raise NotSupportedFormatVersionError(f"Неизвестная версия: {version}")

    items = data.get("items")
    if not isinstance(items, list):
        raise CorruptedFileError("items должен быть списком")

    catalog = Catalog()
    for item in items:
        if not isinstance(item, dict):
            raise CorruptedFileError("Запись в items должна быть объектом")

        fields = item.copy()
        if version == 2:
            if "weight_grams" not in fields or "mass_grams" in fields:
                raise CorruptedFileError("В версии 2 ожидается поле weight_grams")
            fields["mass_grams"] = fields.pop("weight_grams")

        try:
            catalog.add(AircraftPart(**fields))
        except (TypeError, IncorrectEntityError, DuplicateIDError):
            raise CorruptedFileError("Некорректная запись в items")

    catalog._last_change = None
    return catalog