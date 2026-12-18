"""Read Payables task CSV archives and qualify an FSM data export."""

import csv
import hashlib
import io
import re
from typing import NamedTuple
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile


TASK_CODE = "AP_MANAGE_PAYABLES_LOOKUPS"
TYPE_CSV = "ORA_FINANCIALS_GENERIC_LOOKUP_TYPE.csv"
CODE_CSV = "FUN_APP_GENERIC_LOOKUP.csv"
TYPE_TRANSLATION = "ORA_FINANCIALS_GENERIC_LOOKUP_TYPE_TRANSLATION.csv"
CODE_TRANSLATION = "FUN_APP_GENERIC_LOOKUP_TRANSLATION.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
CSV_MEMBERS = {TYPE_CSV, CODE_CSV, TYPE_TRANSLATION, CODE_TRANSLATION}
PARENT_MEMBERS = {TYPE_CSV, TYPE_TRANSLATION}
CODE_KEY_COLUMNS = ("LookupType", "ViewApplicationId", "LookupCode", "SetCode")
TRANSLATION_PARENT_KEY_COLUMNS = tuple(
    f"{CODE_CSV.removesuffix('.csv')}.{column}" for column in CODE_KEY_COLUMNS
)
TRANSLATION_KEY_COLUMNS = (*CODE_KEY_COLUMNS[:-1], TRANSLATION_PARENT_KEY_COLUMNS[-1], "Language")
LANGUAGE_CODE = re.compile(r"[A-Z0-9]{1,8}")


class CodeExport(NamedTuple):
    updaters: dict
    sha256: str
    translations: dict
    base_text: dict


def blank_key_columns(row, columns):
    return [column for column in columns if not row.get(column, "").strip()]


def _archive(content):
    """Read the four root CSVs in the observed Payables task layout."""
    with ZipFile(io.BytesIO(content)) as package:
        names = package.namelist()
        expected = CSV_MEMBERS | {METADATA}
        present = set(names)
        missing = expected - present
        if missing:
            raise ValueError(f"The ZIP is missing required files: {', '.join(sorted(missing))}.")
        if present - expected or len(names) != len(present):
            raise ValueError("The ZIP contains duplicate or unexpected files. Rebuild it from the Payables template.")
        members = {}
        for name in sorted(CSV_MEMBERS):
            with package.open(name) as entry, io.TextIOWrapper(entry, encoding="utf-8-sig", newline="") as stream:
                reader = csv.reader(stream, strict=True)
                header = next(reader, [])
                if not header or len(header) != len(set(header)) or any(not column for column in header):
                    raise ValueError(f"{name} has missing or duplicate column headings.")
                rows = []
                for values in reader:
                    # Keep malformed records for reporting rather than silently treating a blank record as absent.
                    rows.append(dict(zip(header, values)) if len(values) == len(header) else None)
                members[name] = (header, rows)
        return members, package.read(METADATA)


def _metadata_identity(content, *, completed_export=False):
    """Read the unique process identity in the native task metadata."""
    try:
        root = ElementTree.fromstring(content)
    except ElementTree.ParseError as exc:
        raise ValueError("I couldn't read the import details in the ZIP. Get a fresh Payables template or export.") from exc
    records = root.findall("MigrationProcessCSVMetadataVORow")
    if root.tag != "MigrationProcessCSVMetadataVO" or len(records) != 1:
        raise ValueError((
            "The ZIP does not identify exactly one import or export process. Get a fresh Payables template or "
            "export."
        ))
    fields = ("ObjectType", "ObjectShortName", "ProcessEnv", "ProcessRelease")
    if completed_export:
        fields += ("ProcessType", "ProcessStatus")
    identity = {}
    for field in fields:
        nodes = records[0].findall(field)
        value = nodes[0].text if len(nodes) == 1 and not len(nodes[0]) else None
        if not value or not value.strip() or value.strip() != value:
            raise ValueError((
                f"The ZIP is missing a single valid {field} value in its import or export details. Get a "
                "fresh Payables file."
            ))
        identity[field] = value
    if identity["ObjectType"] != "TASK" or identity["ObjectShortName"] != TASK_CODE:
        raise ValueError("The ZIP is not for the Manage Payables Lookups task. Use a file exported from that task.")
    if completed_export and (identity["ProcessType"], identity["ProcessStatus"]) != ("EXPORT", "COMPLETED"):
        raise ValueError("Use a Manage Payables Lookups data export that completed successfully.")
    return identity


def _translation_rows(header, rows):
    """Index complete translation rows by exact code, view and set."""
    columns = (set(TRANSLATION_KEY_COLUMNS) | set(TRANSLATION_PARENT_KEY_COLUMNS)
               | {"Meaning", "Description", "SourceLang"})
    if not columns.issubset(header) or any(row is None for row in rows):
        return {}
    translations = {}
    invalid = set()
    for row in rows:
        if blank_key_columns(row, TRANSLATION_KEY_COLUMNS[:-1]):
            return {}
        *identity, language = (row[column] for column in TRANSLATION_KEY_COLUMNS)
        identity = tuple(identity)
        parent_key = tuple(row[column] for column in TRANSLATION_PARENT_KEY_COLUMNS)
        saved = translations.setdefault(identity, {})
        if (identity != parent_key or not LANGUAGE_CODE.fullmatch(language) or language in saved
                or not row["Meaning"].strip() or not LANGUAGE_CODE.fullmatch(row["SourceLang"])):
            invalid.update((identity, parent_key))
        saved[language] = row
    return {key: values for key, values in translations.items() if key not in invalid}


def exported_text_source_language(export, key, fields):
    """Find the unique self-sourced translation that matches the exported base text."""
    base = export.base_text.get(key, {})
    required = set(fields) | {"Meaning"}
    if not base.get("Meaning") or any(base.get(field) is None for field in required):
        return None
    candidates = [
        language for language, row in export.translations.get(key, {}).items()
        if row["SourceLang"] == language and all(row.get(field) == base[field] for field in required)
    ]
    return candidates[0] if len(candidates) == 1 else None


def text_translation_rows(export, key, language, change):
    """Apply reviewed source-language text and copy every other saved row unchanged."""
    fields = change.keys() & {"Meaning", "Description"}
    if not language or exported_text_source_language(export, key, fields) != language:
        raise ValueError("I couldn't verify that the selected language matches the source of the exported lookup text.")
    saved = export.translations[key]
    text = {
        field: "" if value is None else value
        for field, value in change.items()
        if field in ("Meaning", "Description")
    }
    return {**saved, language: {**saved[language], **text}}


def read_code_export(content, target_context):
    """Index exact keys from the original export, including duplicate rows."""
    try:
        members, metadata = _archive(content)
    except (BadZipFile, UnicodeError, csv.Error, ValueError, OSError, RuntimeError) as exc:
        raise ValueError("I couldn't open the Manage Payables Lookups data export. Download it again and retry.") from exc
    identity = _metadata_identity(metadata, completed_export=True)
    target = target_context if isinstance(target_context, dict) else {}
    if (identity["ProcessEnv"] != target.get("environment")
            or identity["ProcessRelease"] != target.get("release")
            or identity["ProcessRelease"].casefold() == "unknown"):
        raise ValueError((
            "The FSM data export must match the verified Fusion environment and release. Get a fresh export "
            "from the selected environment."
        ))
    header, rows = members[CODE_CSV]
    missing_columns = [name for name in (*CODE_KEY_COLUMNS, "LastUpdatedBy") if name not in header]
    if missing_columns:
        raise ValueError(f"The lookup-code CSV in the export is missing these columns: {', '.join(missing_columns)}. "
                         "Get a fresh Manage Payables Lookups data export.")
    if any(row is None for row in rows):
        raise ValueError((
            "The lookup-code CSV in the export is incomplete. Get a fresh Manage Payables Lookups data "
            "export."
        ))
    index = {}
    base_text = {}
    for record, row in enumerate(rows, 1):
        missing = blank_key_columns(row, CODE_KEY_COLUMNS)
        if missing:
            raise ValueError(f"The FSM export has a blank key in {CODE_CSV} data row {record} "
                             f"(header excluded). Missing column values: {', '.join(missing)}.")
        key = tuple(row[field] for field in CODE_KEY_COLUMNS)
        index.setdefault(key, []).append(row["LastUpdatedBy"])
        base_text[key] = {field: row.get(field) for field in ("Meaning", "Description")}
    return CodeExport(index, hashlib.sha256(content).hexdigest(),
                      _translation_rows(*members[CODE_TRANSLATION]), base_text)
