from dataclasses import dataclass

from .errors import IncorrectEntityError


@dataclass(frozen=True)
class AircraftPart:
    id: str
    name: str
    category: str
    manufacture_year: int
    manufacturer: str
    mass_grams: int

    def __post_init__(self):
        if not isinstance(self.id, str):
            raise IncorrectEntityError("ID must be a string")
        if not isinstance(self.name, str):
            raise IncorrectEntityError("Name must be a string")
        if not isinstance(self.category, str):
            raise IncorrectEntityError("Category must be a string")
        if type(self.manufacture_year) is not int:
            raise IncorrectEntityError("Manufacture year must be a integer")
        if not isinstance(self.manufacturer, str):
            raise IncorrectEntityError("Manufacturer must be a string")
        if type(self.mass_grams) is not int:
            raise IncorrectEntityError("Mass grams must be a integer")

        if self.name.strip() == "":
            raise IncorrectEntityError("Name cannot be an empty string")
        if self.category.strip() == "":
            raise IncorrectEntityError("Category cannot be an empty string")
        if self.manufacture_year <= 0:
            raise IncorrectEntityError("Manufacture year must be greater than 0")
        if self.manufacturer.strip() == "":
            raise IncorrectEntityError("Manufacturer cannot be an empty string")
        if self.mass_grams <= 0:
            raise IncorrectEntityError("Mass grams must be greater than 0")
        if self.id.strip() == "":
            raise IncorrectEntityError("ID cannot be an empty string")