from .records import Reading


class CsvDecoder:
    def decode(self, source, line):
        fields = line.split(",")
        if len(fields) != 2:
            raise ValueError("expected two fields")
        external_id, raw_value = fields
        if not external_id.strip():
            raise ValueError("empty id")
        try:
            value = int(raw_value)
        except ValueError as exc:
            raise ValueError("invalid integer") from exc
        if value < 0:
            raise ValueError("negative value")
        return Reading(source, external_id.strip(), value)
