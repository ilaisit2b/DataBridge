from dataclasses import dataclass

@dataclass(frozen=True)
class ImportResult:
    status: str
    imported: int
    errors: tuple[tuple[int, str], ...] = ()

class ImportService:
    def __init__(self, decoder, store):
        self.decoder = decoder
        self.store = store

    def load(self, source, lines):
        count = 0
        errors = []
        for number, line in enumerate(lines, 1):
            try:
                reading = self.decoder.decode(source, line)
            except ValueError as exc:
                errors.append((number, str(exc)))
                continue
            self.store.save(reading)
            count += 1
        status = "SUCCESS"
        if errors:
            status = "PARTIAL" if count else "FAILED"
        return ImportResult(status, count, tuple(errors))
