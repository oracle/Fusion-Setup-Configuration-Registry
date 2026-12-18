"""Read and write the native Manage Issue Types task package."""

import csv
from dataclasses import dataclass
import hashlib
import io
from pathlib import Path, PurePosixPath
import re
import stat
from xml.etree import ElementTree
from zipfile import BadZipFile, ZIP_DEFLATED, ZipFile, ZipInfo


TASK_CODE = "PJE_MANAGE_ISSUE_TYPES"
METADATA_FILE = "ASM_SETUP_CSV_METADATA.xml"
BASE_OBJECT = "PJE_PROJECT_ISSUE_TYPE"
TRANSLATION_OBJECT = "PJE_PROJECT_ISSUE_TYPE_TRANSLATION"
BASE_FILE = f"{BASE_OBJECT}.csv"
TRANSLATION_FILE = f"{TRANSLATION_OBJECT}.csv"
PARENT_NAME = f"{BASE_OBJECT}.Name"
HEADERS = {
    BASE_FILE: ("Name", "Description", "EndDateActive", "StartDateActive", "EnterpriseId"),
    TRANSLATION_FILE: (PARENT_NAME, "Description", "Language", "Name", "SourceLang"),
}
OBJECT_LAYOUT = (
    (BASE_OBJECT, "/IssueTypeVO/IssueTypeVORow", "1",
     "Description,EndDateActive,Name,StartDateActive,EnterpriseId", "string,date,string,date,long"),
    (TRANSLATION_OBJECT, "/IssueTypeVO/IssueTypeVORow/IssueTypeTranslation/IssueTypeTranslationVORow", "1",
     "Description,Language,Name,SourceLang", "string,string,string,string"),
)
MAX_CSV_BYTES = 10_000_000
MAX_METADATA_BYTES = 1_048_576
MAX_ZIP_BYTES = 2 * MAX_CSV_BYTES + 2 * MAX_METADATA_BYTES
INVALID_XML_TEXT = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]")


@dataclass
class IssueTypePackage:
    metadata: bytes
    environment: str
    release: str
    base: list[dict[str, str]]
    translations: list[dict[str, str]]
    sha256: str


def read_metadata(raw: bytes) -> tuple[str, str]:
    xml = raw.decode("utf-8")
    if "<!DOCTYPE" in xml:
        raise ValueError("The metadata must not declare a document type.")
    root = ElementTree.fromstring(xml)
    rows = root.findall("MigrationProcessCSVMetadataVORow")
    if root.tag != "MigrationProcessCSVMetadataVO" or len(rows) != 1:
        raise ValueError("Expected one native FSM process metadata record.")
    row = rows[0]
    identity = {
        "ObjectShortName": TASK_CODE,
        "ObjectType": "TASK",
        "ProcessType": "EXPORT",
        "ProcessStatus": "COMPLETED",
    }
    for field, expected in identity.items():
        if [element.text for element in row.findall(field)] != [expected]:
            raise ValueError(f"Expected {field} {expected} in the FSM metadata.")

    nodes = row.findall(
        "MigrationProcessBusinessObjectCSVMetadata1/MigrationProcessBusinessObjectCSVMetadataVORow"
    )
    fields = ("BusinessObjectShortName", "XmlNodePath", "NodeSequence", "XmlAttributeList", "XmlAttributeTypeList")
    layout = tuple(tuple(node.findtext(field) for field in fields) for node in nodes)
    if layout != OBJECT_LAYOUT:
        raise ValueError("The metadata must describe the native issue type and nested translation mappings.")
    if any(len(row.findall(field)) > 1 for field in ("ProcessEnv", "ProcessRelease")):
        raise ValueError("The metadata has more than one environment or release.")
    if any(len(scope) or (scope.text or "").strip()
           for scope in row.findall("MigrationProcessScopeValueCSVMetadata")):
        raise ValueError("Use a native task export without scope filters.")
    return row.findtext("ProcessEnv", ""), row.findtext("ProcessRelease", "")


def read_csv(raw: bytes, filename: str) -> list[dict[str, str]]:
    header = HEADERS[filename]
    rows = csv.reader(io.StringIO(raw.decode("utf-8"), newline=""), strict=True)
    if next(rows, None) != list(header):
        raise ValueError(f"{filename} does not have the expected header order.")
    records = []
    for row_number, row in enumerate(rows, 2):
        if len(row) != len(header):
            raise ValueError(f"{filename} record {row_number} has the wrong number of fields.")
        records.append(dict(zip(header, row)))
    return records


def macos_metadata(filename: str) -> bool:
    parts = PurePosixPath(filename).parts
    return bool(parts and parts[0].casefold() in {"_macosx", "__macosx"}
                and ".." not in parts and "\\" not in filename)


def read_package(path: Path, *, ignore_macos_metadata: bool = False) -> IssueTypePackage:
    """Read bounded ZIP bytes once, with no extraction."""
    try:
        if not path.is_file():
            raise OSError("Expected a regular ZIP file")
        with path.open("rb") as source:
            raw = source.read(MAX_ZIP_BYTES + 1)
        if len(raw) > MAX_ZIP_BYTES:
            raise ValueError("The native task ZIP exceeds the permitted file size.")
        with ZipFile(io.BytesIO(raw)) as archive:
            members = []
            ignored_bytes = 0
            for item in archive.infolist():
                if ignore_macos_metadata and macos_metadata(item.filename):
                    mode = stat.S_IFMT(item.external_attr >> 16)
                    ignored_bytes += item.file_size
                    if mode not in (0, stat.S_IFREG, stat.S_IFDIR) or ignored_bytes > MAX_METADATA_BYTES:
                        raise ValueError("Unexpected file type or size in the macOS ZIP metadata.")
                    continue
                members.append(item)
            expected = {*HEADERS, METADATA_FILE}
            if len(members) != len(expected) or {item.filename for item in members} != expected:
                raise ValueError("Expected only the native metadata and two CSV files at the ZIP root.")
            for item in members:
                limit = MAX_METADATA_BYTES if item.filename == METADATA_FILE else MAX_CSV_BYTES
                if stat.S_IFMT(item.external_attr >> 16) not in (0, stat.S_IFREG) or item.file_size > limit:
                    raise ValueError(f"{item.filename} must be a regular file within its size limit.")
            metadata = archive.read(METADATA_FILE)
            environment, release = read_metadata(metadata)
            base = read_csv(archive.read(BASE_FILE), BASE_FILE)
            translations = read_csv(archive.read(TRANSLATION_FILE), TRANSLATION_FILE)
    except (OSError, BadZipFile, RuntimeError, NotImplementedError) as exc:
        raise ValueError("Could not read the native FSM ZIP.") from exc
    except (UnicodeError, ElementTree.ParseError, csv.Error) as exc:
        raise ValueError("The native FSM ZIP contains invalid UTF-8, XML or CSV.") from exc
    return IssueTypePackage(metadata, environment, release, base, translations, hashlib.sha256(raw).hexdigest())


def build_package(metadata: bytes, base: list[dict[str, str]], translations: list[dict[str, str]]) -> bytes:
    output = io.BytesIO()
    with ZipFile(output, "w", compression=ZIP_DEFLATED) as archive:
        for filename, records in ((BASE_FILE, base), (TRANSLATION_FILE, translations)):
            csv_text = io.StringIO(newline="")
            writer = csv.DictWriter(
                csv_text, fieldnames=HEADERS[filename], quoting=csv.QUOTE_ALL, lineterminator="\n",
            )
            writer.writeheader()
            writer.writerows(records)
            content = csv_text.getvalue().encode("utf-8")
            if len(content) > MAX_CSV_BYTES:
                raise ValueError(f"{filename} exceeds the native CSV size limit.")
            try:
                read_csv(content, filename)
            except csv.Error as exc:
                raise ValueError(
                    f"{filename} cannot be parsed by the local CSV reader "
                    f"(field limit: {csv.field_size_limit()} characters)."
                ) from exc
            archive.writestr(ZipInfo(filename), content, compress_type=ZIP_DEFLATED)
        archive.writestr(ZipInfo(METADATA_FILE), metadata, compress_type=ZIP_DEFLATED)
    return output.getvalue()
