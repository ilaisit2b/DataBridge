from dataclasses import dataclass

from .records import ReadingConflict

@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int
    errors: tuple[tuple[int, str], ...] = ()
    duplicates: int = 0

class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        count = duplicates = 0
        errors = []
        for number, line in enumerate(lines, 1):
            try:
                reading = self.decoder.decode(source, line)
            except ValueError as exc:
                errors.append((number, str(exc)))
                continue
            try:
                if self.store.save(reading):
                    count += 1
                else:
                    duplicates += 1
            except ReadingConflict as exc:
                errors.append((number, str(exc)))
        status = "SUCCESS"
        if errors:
            status = "PARTIAL" if count + duplicates else "FAILED"
        return ImportResult(status, count, tuple(errors), duplicates)
