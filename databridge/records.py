from dataclasses import dataclass

@dataclass(frozen=True)
class Reading:
    source: str
    external_id: str
    value: int

class ReadingConflict(Exception):
    pass


class ReadingStore:
    def __init__(self):
        self._rows = {}

    def save(self, reading):
        key = (reading.source, reading.external_id)
        previous = self._rows.get(key)
        if previous is None:
            self._rows[key] = reading
            return True
        if previous.value != reading.value:
            raise ReadingConflict("value conflict")
        return False

    def all(self):
        return list(self._rows.values())
