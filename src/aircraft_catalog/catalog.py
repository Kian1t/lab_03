from collections.abc import Iterator

from .errors import DuplicateIDError, ObjectNotFoundError
from .models import AircraftPart


class Catalog:
    """Каталог деталей. Обход идёт в порядке добавления."""

    def __init__(self):
        self._items: dict[str, AircraftPart] = {}
        self._category_index: dict[str, list[str]] = {}
        self._last_change: tuple[AircraftPart, int | None] | None = None

    def add(self, part: AircraftPart) -> None:
        if part.id in self._items:
            raise DuplicateIDError(f"{part.id} already exists in catalog")

        self._items[part.id] = part
        if part.category not in self._category_index:
            self._category_index[part.category] = []
        self._category_index[part.category].append(part.id)
        self._last_change = (part, None)

    def get(self, item_id: str) -> AircraftPart:
        if item_id not in self._items:
            raise ObjectNotFoundError(f"{item_id} not found in catalog")
        return self._items[item_id]

    def remove(self, item_id: str) -> AircraftPart:
        part = self.get(item_id)
        position = list(self._items).index(item_id)

        del self._items[item_id]
        category_ids = self._category_index[part.category]
        category_ids.remove(item_id)
        if not category_ids:
            del self._category_index[part.category]

        self._last_change = (part, position)
        return part

    def undo(self) -> bool:
        """Отменяет последнее добавление или удаление."""
        if self._last_change is None:
            return False

        part, position = self._last_change

        if position is None:
            self.remove(part.id)
        else:
            entries = list(self._items.items())
            entries.insert(position, (part.id, part))
            self._items = dict(entries)

            self._category_index.clear()
            for item in self._items.values():
                if item.category not in self._category_index:
                    self._category_index[item.category] = []
                self._category_index[item.category].append(item.id)

        self._last_change = None
        return True

    def find_by_category(self, category: str) -> list[AircraftPart]:
        result = []
        for item_id in self._category_index.get(category, []):
            result.append(self._items[item_id])
        return result

    def find_by_name(self, name: str) -> list[AircraftPart]:
        result = []
        for part in self._items.values():
            if part.name.lower() == name.lower():
                result.append(part)
        return result

    def __len__(self) -> int:
        return len(self._items)

    def __iter__(self) -> Iterator[AircraftPart]:
        return iter(self._items.values())

    def __contains__(self, item_id: str) -> bool:
        return item_id in self._items