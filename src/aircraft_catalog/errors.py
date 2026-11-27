class CatalogError(Exception):
    pass
class IncorrectEntityError(CatalogError):
    pass
class DuplicateIDError(CatalogError):
    pass
class ObjectNotFoundError(CatalogError):
    pass
class NotSupportedFormatVersionError(CatalogError):
    pass
class CorruptedFileError(CatalogError):
    pass