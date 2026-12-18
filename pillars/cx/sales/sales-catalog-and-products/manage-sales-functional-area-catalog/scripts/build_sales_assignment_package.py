#!/usr/bin/env python3
"""Create a staged FSM package that changes only the Sales catalog assignment."""

import argparse
import codecs
from contextlib import closing, contextmanager
import csv
import io
import os
import stat
import struct
import uuid
import zipfile
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
PROJECTS_ROOT = REPOSITORY_ROOT / "project"
ASSIGNMENT_MEMBER = "EGP_DEFAULT_CATALOG_FUNCTIONAL_AREA.csv"
METADATA_MEMBER = "ASM_SETUP_CSV_METADATA.xml"
MAX_ARCHIVE_BYTES = 64 * 1024 * 1024
MAX_ARCHIVE_ENTRIES = 256
MAX_MEMBER_BYTES = 16 * 1024 * 1024
MAX_TOTAL_EXPANDED_BYTES = 48 * 1024 * 1024
MAX_CSV_ROWS = 100_000  # Includes the header and blank records.
MAX_CSV_COLUMNS = 256
MAX_CSV_CELLS = 1_000_000
MAX_CSV_FIELD_CHARS = 65_536  # Includes CSV quoting/escaping characters.
READ_CHUNK_BYTES = 64 * 1024

HEADER_ONLY_MEMBERS = (
    "ORA_EGP_VALID_CATALOG_CATEGORY.csv",
    "EGP_CATEGORY.csv",
    "EGP_CATALOG.csv",
)


def project_root_for(value: Path) -> Path:
    root = value.resolve(strict=True)
    if not root.is_dir() or root.parent != PROJECTS_ROOT.resolve() or value.is_symlink():
        raise ValueError("project-root must be an existing non-symlink project/{project_id} directory")
    return root


def project_relative(value: Path, supplied_root: Path, root: Path) -> Path:
    # Keep the spelling below the project root so links cannot disappear in resolve().
    absolute = value.absolute()
    for prefix in (supplied_root.absolute(), root):
        if absolute.is_relative_to(prefix):
            relative = absolute.relative_to(prefix)
            if relative.parts and ".." not in relative.parts:
                return relative
    raise ValueError("file must be inside project-root without parent traversal")


@contextmanager
def open_parent(root: Path, relative: Path, *, create: bool):
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    directory = os.open(root, flags)
    try:
        for part in relative.parent.parts:
            if create:
                try:
                    os.mkdir(part, dir_fd=directory)
                except FileExistsError:
                    pass
            try:
                child = os.open(part, flags, dir_fd=directory)
            except OSError as exc:
                raise ValueError("path parent must be an accessible non-symlink directory") from exc
            os.close(directory)
            directory = child
        yield directory
    finally:
        os.close(directory)


def check_output(directory: int, name: str, replace: bool, baseline_stat) -> None:
    try:
        existing = os.stat(name, dir_fd=directory, follow_symlinks=False)
    except FileNotFoundError:
        return
    if not stat.S_ISREG(existing.st_mode) or os.path.samestat(existing, baseline_stat):
        raise ValueError("output must be a regular non-symlink file distinct from the baseline")
    if not replace:
        raise ValueError("output already exists; require --replace-after-confirmation")


def csv_bytes(rows: list[list[str]]) -> bytes:
    stream = io.StringIO(newline="")
    csv.writer(stream, lineterminator="\n").writerows(rows)
    return stream.getvalue().encode("utf-8")


def check_archive_directory(stream) -> None:
    """Count central records before ZipFile allocates its member list.

    Use the same bounded EOCD/ZIP64 decoder as core/data-loader processing_limits.
    Count actual records as well as advertised entries to reject forged counts.
    """
    stream.seek(0, 2)
    if stream.tell() > MAX_ARCHIVE_BYTES:
        raise ValueError("baseline exceeds archive byte limit")
    end = zipfile._EndRecData(stream)
    if end is None:
        raise ValueError("baseline is not a ZIP archive")
    if end[zipfile._ECD_ENTRIES_TOTAL] > MAX_ARCHIVE_ENTRIES:
        raise ValueError("baseline exceeds archive entry limit")
    size = end[zipfile._ECD_SIZE]
    stop = end[zipfile._ECD_LOCATION]
    if end[zipfile._ECD_SIGNATURE] == zipfile.stringEndArchive64:
        stop -= zipfile.sizeEndCentDir64 + zipfile.sizeEndCentDir64Locator
    start = stop - size
    if start < 0:
        raise ValueError("invalid baseline central directory")
    stream.seek(start)
    count = 0
    while stream.tell() < stop:
        header = stream.read(46)
        if len(header) != 46 or header[:4] != b"PK\x01\x02":
            raise ValueError("invalid baseline central directory")
        count += 1
        if count > MAX_ARCHIVE_ENTRIES:
            raise ValueError("baseline exceeds archive entry limit")
        stream.seek(sum(struct.unpack_from("<HHH", header, 28)), 1)
    if stream.tell() != stop:
        raise ValueError("invalid baseline central directory")
    stream.seek(0)


def validate_members(source: zipfile.ZipFile) -> None:
    infos = source.infolist()
    if len(infos) > MAX_ARCHIVE_ENTRIES:
        raise ValueError("baseline exceeds archive entry limit")
    required = HEADER_ONLY_MEMBERS + (ASSIGNMENT_MEMBER, METADATA_MEMBER)
    for name in required:
        matches = [info for info in infos if info.filename == name]
        if len(matches) != 1:
            raise ValueError(f"baseline is missing required member or has duplicates: {name}")
    total = 0
    for info in infos:
        if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED) or info.flag_bits & 1:
            raise ValueError(f"unsupported baseline compression or encryption: {info.filename}")
        if info.file_size > MAX_MEMBER_BYTES:
            raise ValueError(f"baseline member exceeds expanded byte limit: {info.filename}")
        total += info.file_size
        if total > MAX_TOTAL_EXPANDED_BYTES:
            raise ValueError("baseline exceeds total expanded byte limit")


def member_chunks(source: zipfile.ZipFile, member: str, budget: list[int]):
    consumed = 0
    with source.open(member) as stream:
        while True:
            remaining = min(MAX_MEMBER_BYTES - consumed, MAX_TOTAL_EXPANDED_BYTES - budget[0])
            chunk = stream.read(min(READ_CHUNK_BYTES, remaining + 1))
            if not chunk:
                return
            if len(chunk) > remaining:
                raise ValueError(f"baseline member exceeds expanded byte limit: {member}")
            budget[0] += len(chunk)
            consumed += len(chunk)
            yield chunk


def read_member(source: zipfile.ZipFile, member: str, budget: list[int]) -> bytes:
    return b"".join(member_chunks(source, member, budget))


def check_csv_shape(text, member: str) -> None:
    """Bound record/cell allocations before handing content to the CSV parser.

    Count raw field characters, recognizing quoted delimiters, escaped quotes,
    and embedded newlines. The parser subsequently rejects malformed quoting.
    """
    rows, cells, columns, field_chars = 1, 1, 1, 0
    quoted = False
    chars = iter(text)
    char = next(chars, None)
    while char is not None:
        following = next(chars, None)
        if char == '"' and (quoted or field_chars == 0):
            if quoted and following == '"':
                field_chars += 2
                following = next(chars, None)
            else:
                quoted = not quoted
                field_chars += 1
        elif not quoted and char == ',':
            columns += 1
            cells += 1
            field_chars = 0
        elif not quoted and char in '\r\n':
            if char == '\r' and following == '\n':
                following = next(chars, None)
            if following is not None:
                rows += 1
                cells += 1
            columns, field_chars = 1, 0
        else:
            field_chars += 1
        if (rows > MAX_CSV_ROWS or columns > MAX_CSV_COLUMNS or
                cells > MAX_CSV_CELLS or field_chars > MAX_CSV_FIELD_CHARS):
            raise ValueError(f"baseline CSV exceeds row, column, cell or field limit: {member}")
        char = following


def bounded_csv_text(chunks, member: str) -> str:
    """Validate decoded chunks before retaining the complete CSV text."""
    stream = io.StringIO(newline="")
    decoder = codecs.getincrementaldecoder("utf-8-sig")()

    def characters():
        for chunk in chunks:
            part = decoder.decode(chunk)
            yield from part
            stream.write(part)
        tail = decoder.decode(b"", final=True)
        yield from tail
        stream.write(tail)

    check_csv_shape(characters(), member)
    return stream.getvalue()


def read_header(source: zipfile.ZipFile, member: str, budget: list[int]) -> list[str]:
    """Read one logical CSV record from the validated export, ignoring its data rows."""
    def header_chunks():
        prefix = bytearray()
        quoted = False
        field_start = True
        after_quote = False
        # A quote in an unquoted field is literal. Inside a quoted field the next
        # quote either closes it or, when doubled, represents a literal quote.
        with closing(member_chunks(source, member, budget)) as chunks:
            for chunk in chunks:
                for byte in chunk:
                    if not quoted and byte in (10, 13):
                        break
                    yield bytes((byte,))
                    if len(prefix) < 3:
                        prefix.append(byte)
                    if len(prefix) == 3 and prefix == codecs.BOM_UTF8:
                        field_start = True
                        prefix.append(0)
                        continue
                    if byte == 34 and (field_start or quoted or after_quote):
                        quoted = not quoted
                        after_quote = not quoted
                        field_start = False
                    else:
                        after_quote = False
                        field_start = not quoted and byte == 44
                else:
                    continue
                break

    with closing(header_chunks()) as chunks:
        text = bounded_csv_text(chunks, member)
    try:
        header = next(csv.reader(io.StringIO(text, newline=""), strict=True), None)
    except csv.Error as exc:
        raise ValueError(f"invalid baseline CSV header: {member}: {exc}") from exc
    if not header:
        raise ValueError(f"baseline member {member} has no CSV header")
    return header


def read_csv(source: zipfile.ZipFile, member: str, budget: list[int]):
    with closing(member_chunks(source, member, budget)) as chunks:
        text = bounded_csv_text(chunks, member)
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    try:
        header = next(reader, None)
        if not header:
            raise ValueError(f"baseline member {member} has no CSV header")
        yield header
        yield from reader
    except csv.Error as exc:
        raise ValueError(f"invalid baseline CSV: {member}: {exc}") from exc


def package_rows(source: zipfile.ZipFile, catalog_code: str) -> tuple[list[list[str]], dict[str, list[list[str]]], bytes]:
    validate_members(source)
    budget = [0]
    assignment_rows = read_csv(source, ASSIGNMENT_MEMBER, budget)
    header = next(assignment_rows)
    try:
        functional_area_id_index = header.index("FunctionalAreaId")
        catalog_code_index = header.index("CatalogCode")
    except ValueError as exc:
        raise ValueError("Sales assignment CSV is missing required columns") from exc
    if header.count("FunctionalAreaId") != 1 or header.count("CatalogCode") != 1:
        raise ValueError("Sales assignment CSV has ambiguous columns")
    assignment = None
    for row in assignment_rows:
        if not row:
            continue
        if len(row) <= functional_area_id_index or not row[functional_area_id_index].strip():
            raise ValueError("baseline assignment row is missing its functional area ID")
        if row[functional_area_id_index].strip() == "38":
            if len(row) != len(header):
                raise ValueError("baseline Sales assignment row does not match the exported header")
            if assignment is not None:
                raise ValueError("baseline contains duplicate Sales assignment rows")
            assignment = row
    if assignment is None:
        assignment = [""] * len(header)
        assignment[functional_area_id_index] = "38"
    assignment[catalog_code_index] = catalog_code
    headers = {member: [read_header(source, member, budget)] for member in HEADER_ONLY_MEMBERS}
    return [header, assignment], headers, read_member(source, METADATA_MEMBER, budget)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--baseline", required=True, type=Path)
    parser.add_argument("--catalog-code", required=True)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--replace-after-confirmation", action="store_true")
    args = parser.parse_args()
    catalog_code = args.catalog_code.strip()
    if not catalog_code:
        raise ValueError("catalog-code must be nonblank")
    root = project_root_for(args.project_root)
    baseline = project_relative(args.baseline, args.project_root, root)
    output = project_relative(args.output, args.project_root, root)
    if baseline == output:
        raise ValueError("baseline and output must be different files")

    with open_parent(root, baseline, create=False) as directory:
        try:
            fd = os.open(baseline.name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=directory)
        except OSError as exc:
            raise ValueError("baseline must be an accessible non-symlink file") from exc
        with os.fdopen(fd, "rb") as baseline_stream:
            baseline_stat = os.fstat(fd)
            if not stat.S_ISREG(baseline_stat.st_mode):
                raise ValueError("baseline must be a regular file")
            check_archive_directory(baseline_stream)
            with zipfile.ZipFile(baseline_stream) as source:
                assignment_rows, headers, metadata = package_rows(source, catalog_code)

    with open_parent(root, output, create=True) as directory:
        check_output(directory, output.name, args.replace_after_confirmation, baseline_stat)
        temporary = f".assignment-{uuid.uuid4().hex}.tmp"
        fd = os.open(temporary, os.O_RDWR | os.O_CREAT | os.O_EXCL, 0o600, dir_fd=directory)
        try:
            with os.fdopen(fd, "w+b") as handle:
                with zipfile.ZipFile(handle, "w", zipfile.ZIP_DEFLATED) as destination:
                    for member in HEADER_ONLY_MEMBERS:
                        destination.writestr(member, csv_bytes(headers[member]))
                    destination.writestr(ASSIGNMENT_MEMBER, csv_bytes(assignment_rows))
                    destination.writestr(METADATA_MEMBER, metadata)
                with zipfile.ZipFile(handle) as staged:
                    if set(staged.namelist()) != set(HEADER_ONLY_MEMBERS + (ASSIGNMENT_MEMBER, METADATA_MEMBER)):
                        raise ValueError("staged package has an unexpected member set")
            if args.replace_after_confirmation:
                check_output(directory, output.name, True, baseline_stat)
                os.replace(temporary, output.name, src_dir_fd=directory, dst_dir_fd=directory)
                temporary = None
            else:
                # Publish only if the destination is still absent.
                os.link(temporary, output.name, src_dir_fd=directory, dst_dir_fd=directory)
        finally:
            if temporary is not None:
                os.unlink(temporary, dir_fd=directory)
    print(root / output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
