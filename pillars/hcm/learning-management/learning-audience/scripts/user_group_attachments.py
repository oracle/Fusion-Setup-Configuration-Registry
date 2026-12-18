"""Read explicitly registered private person-list attachments; never call Fusion."""
from __future__ import annotations

import csv
import hashlib
import io
from pathlib import Path

from person_resolution import normalize_reference

MAX_ATTACHMENT_BYTES = 10 * 1024 * 1024
MAX_TOTAL_BYTES = 50 * 1024 * 1024
MAX_ATTACHMENTS = 100
HEADERS = {"person_number": "Person Number", "email": "Work Email"}


class AttachmentRegistry:
    """Bind exact basenames only to caller-supplied files, with bounded reads."""

    def __init__(self, paths=None):
        from user_group_intake import private_path

        self.paths = {}
        self.cache = {}
        self.total_bytes = 0
        registered_bytes = 0
        folded_names = set()
        for index, value in enumerate(paths if paths is not None else (), 1):
            if index > MAX_ATTACHMENTS:
                raise ValueError("Register at most 100 list attachments per workbook.")
            path = Path(value).expanduser()
            if path.is_symlink():
                raise ValueError("Use regular private attachment files, not symbolic links.")
            name = path.name
            if name.casefold() in folded_names:
                raise ValueError("Attachment filenames are ambiguous; give each registered file a unique basename.")
            if path.suffix.casefold() not in {".txt", ".csv", ".xlsx"}:
                raise ValueError("List attachments must be TXT, CSV, or XLSX files.")
            path = private_path(path)
            if not path.is_file():
                raise ValueError("Every registered attachment must be an existing regular private file.")
            size = path.stat().st_size
            if size > MAX_ATTACHMENT_BYTES:
                raise ValueError("Attachment exceeds the local 10 MiB file limit; split it into smaller files.")
            registered_bytes += size
            if registered_bytes > MAX_TOTAL_BYTES:
                raise ValueError("Attachments exceed the local 50 MiB combined file limit; split the intake.")
            folded_names.add(name.casefold())
            self.paths[name] = path

    def _load(self, name):
        if name not in self.paths:
            raise ValueError("No registered attachment matches that exact filename; attach the file in chat and register its path.")
        if name not in self.cache:
            path = self.paths[name]
            if path.is_symlink() or not path.is_file():
                raise ValueError("The registered attachment is no longer a regular private file.")
            with path.open("rb") as stream:
                data = stream.read(MAX_ATTACHMENT_BYTES + 1)
            if len(data) > MAX_ATTACHMENT_BYTES:
                raise ValueError("Attachment exceeds the local 10 MiB file limit; split it into smaller files.")
            if self.total_bytes + len(data) > MAX_TOTAL_BYTES:
                raise ValueError("Attachments exceed the local 50 MiB combined file limit; split the intake.")
            self.total_bytes += len(data)
            self.cache[name] = data
        return self.cache[name]

    @staticmethod
    def _records(data, suffix, kind):
        if suffix == ".xlsx":
            # Reuse the intake's ZIP/XML checks and core reader. Import lazily
            # because the workbook adapter calls this registry during intake.
            from user_group_spreadsheet import _read

            sheet = _read(data, list_attachment=True).sheets[0]
            if not sheet.rows or sheet.rows[0] != (HEADERS[kind],):
                raise ValueError(f"XLSX attachment requires exactly one column headed {HEADERS[kind]}.")
            if tuple(sheet.row_numbers) != tuple(range(1, len(sheet.rows) + 1)):
                raise ValueError("Empty attachment rows are not allowed.")
            for row, cells in zip(sheet.row_numbers[1:], sheet.rows[1:]):
                yield cells[0], {"sheet": sheet.title, "row": row}
            return
        try:
            decoded = data.decode("utf-8-sig")
        except UnicodeDecodeError as error:
            raise ValueError("TXT and CSV attachments must use UTF-8 encoding.") from error
        if suffix == ".txt":
            # Universal newline handling accepts a final newline and retains
            # empty physical lines inside the file for explicit correction.
            for line, value in enumerate(io.StringIO(decoded, newline=None), 1):
                yield value.rstrip("\r\n"), {"line": line}
            return
        reader = csv.reader(io.StringIO(decoded, newline=""), strict=True)
        try:
            if next(reader, None) != [HEADERS[kind]]:
                raise ValueError(f"CSV attachment requires exactly one column headed {HEADERS[kind]}.")
            while True:
                row = reader.line_num + 1
                cells = next(reader, None)
                if cells is None:
                    break
                if len(cells) != 1:
                    raise ValueError(f"CSV attachment row {row}: enter exactly one nonblank value in one column.")
                yield cells[0], {"row": row}
        except csv.Error as error:
            raise ValueError("Malformed CSV attachment; use a single-column UTF-8 CSV file.") from error

    def people(self, reference, kind, *, sheet_row, remaining):
        """Return typed references and immutable source locations, keeping duplicates."""
        prefix = f"Members row {sheet_row}"
        if kind not in HEADERS:
            raise ValueError(f"{prefix}: attachments require Person number list or Person work email list.")
        name = reference[5:]
        if (not reference.startswith("file:") or not name or name != name.strip()
                or any(char in name for char in "/\\,;:")
                or any(ord(char) < 32 or ord(char) == 127 for char in name)
                or name in {".", ".."}):
            raise ValueError(f"{prefix}: use file:<exact filename> alone, without paths or inline values.")
        try:
            data = self._load(name)
            digest = hashlib.sha256(data).hexdigest()
            entries = []
            for value, location in self._records(data, Path(name).suffix.casefold(), kind):
                position = ", ".join(f"{key} {value}" for key, value in location.items())
                if len(entries) >= remaining:
                    raise ValueError("the workbook exceeds the local processing limit of 10,000 expanded list references; split the intake.")
                if not value.strip():
                    raise ValueError(f"{position}: empty attachment entries are not allowed.")
                try:
                    person = normalize_reference({"kind": kind, "value": value.strip()})
                except ValueError as error:
                    raise ValueError(f"{position}: invalid {HEADERS[kind]}; enter one valid value per row.") from error
                entries.append({"person": person,
                                "attachment": {"filename": name, "sha256": digest, **location}})
            if not entries:
                raise ValueError("attachment contains no person values.")
            return entries
        except ValueError as error:
            raise ValueError(f"{prefix}, attachment {name}: {error}") from error
