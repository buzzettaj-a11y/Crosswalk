"""The Calculate the ZIP step's lookup (P-PREP-5, M11 question 1): the same backend Process places addresses with, asked for
the ZIP of one address. Exact matches only: a ZIP comes back only from a High answer, never from a near or street-only
match, so a value that isn't the building's real ZIP is never written (B-06)."""
from wholecount.engine.addresskey import split_house_street


class BackendZipResolver:
    def __init__(self, backend):
        self.backend = backend

    def zip_for(self, street, borough_or_city):
        house, name = split_house_street(street or "")
        if not house:
            return None
        result = self.backend.lookup(house, name, borough_or_city or "")
        if result.confidence != "high" or not result.zip5:
            return None
        return result.zip5


def zip_resolver(backend):
    """A resolver for this backend, or None when nothing places addresses, so the step says no lookup is available."""
    if backend is None or getattr(backend, "name", "none") == "none":
        return None
    return BackendZipResolver(backend)
