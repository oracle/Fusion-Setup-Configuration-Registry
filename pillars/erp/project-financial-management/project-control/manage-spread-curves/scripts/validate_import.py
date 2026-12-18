"""Offline checks for native Spread Curve packages and Data Loader captured data.

No network, source reopening, default injection, approval or Fusion submission.
The host must qualify current unfiltered export acquisition and live references.
"""

from __future__ import annotations

import argparse
from contextlib import nullcontext
import base64
import binascii
import csv
from datetime import date, datetime
import io
import json
from pathlib import Path
from artifact_io import PlanningEvidence, read_private_bytes, read_private_text
import re
import stat
import sys
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
import zipfile

TASK = "PJO_MANAGE_SPREAD_CURVES"
PARENT = "PJO_SPREAD_CURVE.csv"
TRANSLATION = "PJO_SPREAD_CURVE_TRANSLATION.csv"
LINK = "PJO_SPREAD_CURVE.Name"
META = "ASM_SETUP_CSV_METADATA.xml"
POINTS = tuple(f"Point{i}" for i in range(1, 11))
FIELDS = {
    PARENT: {
        "Name",
        "Description",
        "StartDate",
        "EndDate",
        "RoundingFactorCode",
        "SpreadCurveCode",
        *POINTS,
    },
    TRANSLATION: {LINK, "Name", "Description", "Language", "SourceLang"},
}
KEYS = {PARENT: ("Name",), TRANSLATION: (LINK, "Language")}
SCALE_PATH = "/fscmRestApi/resources/11.13.18.05/standardLookups/PJF_DISPLAY_FACTOR/child/lookupCodes"
LANGUAGE_PATH = "/fscmRestApi/resources/11.13.18.05/languagesLOV"
MAX_BYTES = 32 * 1024 * 1024


class ContractError(ValueError):
    """A local contract or shape error; messages omit source values."""

    def __init__(self, message, failure_class="input_validation"):
        super().__init__(message)
        self.failure_class = failure_class


def context_objects(context):
    """Untrusted JSON containers must be objects before attribute access."""
    if not isinstance(context, dict):
        raise ContractError("Context must be an object.")
    for key in ("request", "references"):
        if key in context and not isinstance(context[key], dict):
            raise ContractError("Context " + key + " must be an object.")
    if "operation" in context and (
        not isinstance(context["operation"], str)
        or context["operation"] not in {"create", "update"}
    ):
        raise ContractError("Context operation must be create or update.")
    if (
        "request" in context
        and "rows" in context["request"]
        and not isinstance(context["request"]["rows"], dict)
    ):
        raise ContractError("Requested rows must be an object.")
    request_operation = context.get("request", {}).get("operation")
    if request_operation is not None and (
        not isinstance(request_operation, str) or request_operation not in {"create", "update"}
        or "operation" in context and request_operation != context["operation"]
    ):
        raise ContractError("Original request operation must match the validation operation.")
    return context


def blocked_input(message):
    return {
        "status": "blocked",
        "taskCode": TASK,
        "issues": [
            {
                "code": "INPUT_SHAPE",
                "message": message,
                "failureClass": "input_validation",
                "blocking": True,
            }
        ],
        "changes": [],
        "serverValidation": "not_run",
    }


def origin(value):
    if not isinstance(value, str):
        raise ContractError("Environment must be the selected HTTPS origin.")
    url = urlsplit(value)
    try:
        port = url.port
    except ValueError as exc:
        raise ContractError("Invalid environment port.") from exc
    if (
        url.scheme != "https"
        or not url.hostname
        or url.username
        or url.password
        or url.path not in ("", "/")
        or url.query
        or url.fragment
    ):
        raise ContractError(
            "Environment must be an HTTPS origin without credentials, path or query."
        )
    return (
        "https://" + url.hostname.lower() + (f":{port}" if port and port != 443 else "")
    )


def parse_date(value):
    # Native exports use slash dates; ISO dates are accepted explicit inputs.
    if not isinstance(value, str) or not re.fullmatch(
        r"\d{4}[-/]\d{2}[-/]\d{2}", value
    ):
        raise ContractError("Dates require YYYY-MM-DD or native YYYY/MM/DD.")
    try:
        return date.fromisoformat(value.replace("/", "-"))
    except ValueError as exc:
        raise ContractError("Invalid calendar date.") from exc


def canonical_request_rows(rows, operation):
    """Copy original intent and apply only documented request-date normalization."""
    if (
        operation not in {"create", "update"}
        or not isinstance(rows, dict)
        or set(rows) - set(FIELDS)
    ):
        raise ContractError(
            "Request rows must use supported native members and operation."
        )
    delta = {}
    for member, values in rows.items():
        if not isinstance(values, list):
            raise ContractError("Requested native members require arrays of rows.")
        seen = set()
        delta[member] = []
        for row_index, row in enumerate(values, 1):
            if (
                not isinstance(row, dict)
                or set(row) - FIELDS[member]
                or any(not isinstance(value, str) for value in row.values())
            ):
                raise ContractError(
                    f"{member} row {row_index}: expected supported native string attributes."
                )
            key = tuple(row.get(field) for field in KEYS[member])
            if (
                any(not isinstance(value, str) or not value.strip() for value in key)
                or key in seen
            ):
                raise ContractError(
                    f"{member} row {row_index}: native identity must be present and unique."
                )
            seen.add(key)
            delta[member].append(dict(row))
    if not delta.get(PARENT):
        raise ContractError("At least one named parent request is required.")
    transforms = []
    for index, parent in enumerate(delta[PARENT], 1):
        for field in ("StartDate", "EndDate"):
            if field not in parent:
                continue
            if not parent[field]:
                if operation == "create" and field == "EndDate":
                    continue
                raise ContractError("Required or update dates cannot be blank.")
            try:
                normalized = parse_date(parent[field]).strftime("%Y/%m/%d")
            except ContractError as exc:
                raise ContractError(f"Parent row {index}: {exc}") from exc
            if normalized != parent[field]:
                transforms.append({
                    "member": PARENT, "parentRow": index, "attribute": field,
                    "transformation": "ISO date to native YYYY/MM/DD before capture",
                })
            parent[field] = normalized
    return delta, transforms


def _xml(data):
    try:
        text = data.decode("utf-8-sig")
    except UnicodeError as exc:
        raise ContractError(
            "Native metadata requires UTF-8 XML.", "catalog_mismatch"
        ) from exc
    if (
        len(data) > MAX_BYTES
        or "<!DOCTYPE" in text.upper()
        or "<!ENTITY" in text.upper()
    ):
        raise ContractError("Unsafe or oversized XML metadata.", "catalog_mismatch")
    try:
        return ET.fromstring(text)
    except ET.ParseError as exc:
        raise ContractError("Malformed XML metadata.", "catalog_mismatch") from exc


def read_members(members, *, environment, full_headers=False):
    """Parse captured member bytes; never open source labels or perform I/O."""
    if (
        set(members) != set(FIELDS) | {META}
        or sum(len(v) for v in members.values()) > MAX_BYTES
    ):
        raise ContractError(
            "Expected the two native CSV members and ASM metadata within 32 MiB.",
            "catalog_mismatch",
        )
    root = _xml(members[META])
    values = lambda tag: [
        (e.text or "").strip() for e in root.iter() if e.tag.rsplit("}", 1)[-1] == tag
    ]
    if values("ObjectShortName") != [TASK] or values("ObjectType") != ["TASK"]:
        raise ContractError(
            "Metadata must identify this exact setup task.", "catalog_mismatch"
        )
    if values("ProcessStatus") != ["COMPLETED"] or values("ProcessType") != ["EXPORT"]:
        raise ContractError(
            "Use metadata from a completed native export.", "catalog_mismatch"
        )
    target = origin(environment)
    env = values("ProcessEnv")
    if (
        len(env) != 1
        or env[0].casefold() != urlsplit(target).hostname.split(".")[0].casefold()
    ):
        raise ContractError(
            "Export environment does not match the selected origin.", "catalog_mismatch"
        )
    release = values("ProcessRelease")
    if len(release) != 1 or not release[0]:
        raise ContractError("Native export release is missing.", "catalog_mismatch")
    # A scoped export cannot be used as a complete collision/preservation baseline.
    scopes = [
        e
        for e in root.iter()
        if e.tag.rsplit("}", 1)[-1] == "MigrationProcessScopeValueCSVMetadata"
    ]
    if any(list(e) for e in scopes):
        raise ContractError(
            "Scoped export metadata cannot establish the complete task baseline.",
            "catalog_mismatch",
        )
    schema = {}
    for e in root.iter():
        if e.tag.rsplit("}", 1)[-1] != "MigrationProcessBusinessObjectCSVMetadataVORow":
            continue
        attrs = {x.tag.rsplit("}", 1)[-1]: x.text or "" for x in e}
        member = attrs.get("BusinessObjectShortName", "") + ".csv"
        if member not in FIELDS or member in schema:
            raise ContractError(
                "Unknown or duplicate metadata business object; review the changed native contract.",
                "catalog_mismatch",
            )
        names = attrs.get("XmlAttributeList", "").split(",")
        types = attrs.get("XmlAttributeTypeList", "").split(",")
        if len(names) != len(set(names)) or len(names) != len(types):
            raise ContractError(
                "Invalid metadata attribute/type lists.", "catalog_mismatch"
            )
        actual = set(names) | ({LINK} if member == TRANSLATION else set())
        if actual != FIELDS[member]:
            raise ContractError(
                "Native fields changed; review before preparing this task.",
                "catalog_mismatch",
            )
        expected_path = "/SpreadCurveVO/SpreadCurveVORow"
        if member == TRANSLATION:
            expected_path += "/SpreadCurveTranslation/SpreadCurveTranslationVORow"
        if attrs.get("XmlNodePath") != expected_path:
            raise ContractError(
                "Native parent/translation XML relationship changed.",
                "catalog_mismatch",
            )
        for field, kind in zip(names, types):
            expected_type = (
                "long"
                if field in POINTS
                else "date" if field in {"StartDate", "EndDate"} else "string"
            )
            if kind != expected_type:
                raise ContractError(
                    "Native attribute type changed; review before preparation.",
                    "catalog_mismatch",
                )
        schema[member] = actual
    if set(schema) != set(FIELDS):
        raise ContractError(
            "Metadata must describe both native business objects.", "catalog_mismatch"
        )
    tables, headers = {}, {}
    for member in FIELDS:
        try:
            reader = csv.reader(
                io.StringIO(members[member].decode("utf-8-sig"), newline=""),
                strict=True,
            )
            header = next(reader, [])
            if (
                not header
                or len(header) != len(set(header))
                or set(header) - schema[member]
                or not set(KEYS[member]) <= set(header)
                or full_headers
                and set(header) != schema[member]
            ):
                raise ContractError(
                    "Missing, duplicate or unsupported CSV headers.", "catalog_mismatch"
                )
            rows = []
            for cells in reader:
                if not cells:
                    continue  # Native header-only exports may include blank lines.
                if len(cells) != len(header):
                    raise ContractError(
                        "CSV row width differs from its header width.",
                        "catalog_mismatch",
                    )
                rows.append(dict(zip(header, cells)))
        except (UnicodeError, csv.Error) as exc:
            raise ContractError(
                "Malformed UTF-8 CSV content.", "catalog_mismatch"
            ) from exc
        headers[member], tables[member] = header, rows
    return {
        "headers": headers,
        "rows": tables,
        "metadata": members[META],
        "environment": target,
        "release": release[0],
    }


def read_package(content, *, environment, full_headers=False):
    if not isinstance(content, bytes) or len(content) > MAX_BYTES:
        raise ContractError(
            "Package must be ZIP bytes within 32 MiB.", "catalog_mismatch"
        )
    try:
        with zipfile.ZipFile(io.BytesIO(content)) as archive:
            entries = archive.infolist()
            names = [e.filename for e in entries]
            if (
                len(names) != len(set(names))
                or set(names) != set(FIELDS) | {META}
                or sum(e.file_size for e in entries) > MAX_BYTES
            ):
                raise ContractError(
                    "ZIP has missing, duplicate, nested, unknown or oversized members.",
                    "catalog_mismatch",
                )
            for entry in entries:
                if entry.flag_bits & 1 or stat.S_ISLNK(entry.external_attr >> 16):
                    raise ContractError(
                        "Encrypted members and symbolic links are unsupported.",
                        "catalog_mismatch",
                    )
            members = {e.filename: archive.read(e) for e in entries}
    except (zipfile.BadZipFile, RuntimeError, NotImplementedError, OSError) as exc:
        raise ContractError(
            "Malformed or unsupported ZIP archive.", "catalog_mismatch"
        ) from exc
    return read_members(members, environment=environment, full_headers=full_headers)


def captured_package(event, *, environment, full_headers=False):
    if not isinstance(event, dict) or not isinstance(event.get("nativeSources"), list):
        raise ContractError("Expected Data Loader captured nativeSources.")
    if event.get("state") not in (None, "awaiting_task_rules"):
        raise ContractError("Captured runtime source must be at awaiting_task_rules.")
    plan = event.get("taskValidation", {})
    if not isinstance(plan, dict):
        raise ContractError("Captured taskValidation must be an object.")
    if plan and plan.get("taskCode") != TASK:
        raise ContractError("Captured task context belongs to another task.")
    members, sources = {}, set()
    for item in event["nativeSources"]:
        if not isinstance(item, dict):
            raise ContractError("Malformed captured member.")
        if item.get("taskCode") not in (None, TASK):
            continue
        member = item.get("member")
        if member not in set(FIELDS) | {META} or member in members:
            raise ContractError(
                "Captured task needs exactly one flat native package; unknown or duplicate member."
            )
        if not isinstance(item.get("source"), str) or not item["source"]:
            raise ContractError("Captured source identity must be nonblank text.")
        sources.add(item["source"])
        try:
            if isinstance(item.get("text"), str) and "content" not in item:
                data = item["text"].encode("utf-8")
            elif (
                item.get("encoding") == "base64"
                and isinstance(item.get("content"), str)
                and "text" not in item
            ):
                data = base64.b64decode(item["content"], validate=True)
            else:
                raise ContractError(
                    "Captured member needs text or explicitly encoded base64 content."
                )
        except (UnicodeError, binascii.Error) as exc:
            raise ContractError("Invalid captured encoding.") from exc
        members[member] = data
    if len(sources) != 1:
        raise ContractError(
            "Multiple captured native source groups require separate task validation."
        )
    return read_members(members, environment=environment, full_headers=full_headers)


def index_baseline(package):
    """Check exact parent/child identities without assuming database collation."""
    parents, children, normalized = {}, {}, {}
    for row in package["rows"][PARENT]:
        name = row.get("Name", "")
        if not name.strip() or name in parents or name.strip().casefold() in normalized:
            raise ContractError(
                "Baseline parent identities are missing, duplicated or normalization-ambiguous."
            )
        parents[name] = row
        normalized[name.strip().casefold()] = name
    for row in package["rows"][TRANSLATION]:
        key = (row.get(LINK), row.get("Language"))
        if key[0] not in parents or not key[1] or key in children:
            raise ContractError(
                "Baseline has orphan or duplicate translation identities."
            )
        if not row.get("Name", "").strip() or not row.get("SourceLang", "").strip():
            raise ContractError("Baseline translation identity/text is incomplete.")
        children[key] = row
    return parents, children


def _reference_rows(evidence, *, environment, path):
    if not isinstance(evidence, dict) or origin(evidence.get("environment")) != origin(
        environment
    ):
        raise ContractError(
            "Reference evidence must identify the selected environment."
        )
    if (
        evidence.get("requestPath") != path
        or not isinstance(evidence.get("pages"), list)
        or not evidence["pages"]
    ):
        raise ContractError(
            "Reference evidence must retain the declared GET path and response pages."
        )
    if evidence.get("method", "GET") != "GET":
        raise ContractError("Reference evidence must describe a read-only GET.")
    query = evidence.get("query", {})
    if not isinstance(query, dict) or set(query) - {
        "fields",
        "onlyData",
        "limit",
        "offset",
    }:
        raise ContractError(
            "Reference evidence cannot add lookup, finder or effective/enabled filters."
        )
    rows, offset = [], 0
    for index, page in enumerate(evidence["pages"]):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise ContractError("Malformed reference response page.")
        items = page["items"]
        if (
            type(page.get("count")) is not int
            or page["count"] != len(items)
            or type(page.get("offset")) is not int
            or page["offset"] != offset
            or type(page.get("hasMore")) is not bool
            or type(page.get("limit")) is not int
            or page["limit"] <= 0
            or len(items) > page["limit"]
            or any(not isinstance(row, dict) for row in items)
        ):
            raise ContractError("Incomplete or inconsistent reference pagination.")
        if (
            page["hasMore"] != (index < len(evidence["pages"]) - 1)
            or page["hasMore"]
            and not items
        ):
            raise ContractError(
                "Reference pagination is truncated, repeated or has trailing pages."
            )
        rows.extend(items)
        offset += len(items)
    return rows


def normalize_request_rows(rows, operation, *, baseline=None, references=None,
                           environment=None, parent_description_language=None):
    """Map explicit business text intent to one existing TL key, without I/O.

    This never normalizes captured native input. The returned rows describe the
    native delta against which that input must be compared. A native parent
    Description change remains outside the qualified import contract.
    """
    delta, transformations = canonical_request_rows(rows, operation)
    issues = []

    def issue(code, message, *, technical=False, parent_row=None):
        item = dict(code=code, message=message, member=PARENT,
                    attribute="Description", blocking=True,
                    failureClass="catalog_mismatch" if technical else "input_validation")
        if parent_row is not None:
            item["parentRow"] = parent_row
        if technical:
            item.update(owner="implementation",
                        nextAction="Resolve missing, inconsistent or ambiguous same-target baseline and installed-language evidence through the declared readers; do not infer an import locale.")
        issues.append(item)

    if operation != "update":
        if parent_description_language is not None:
            issue("DESCRIPTION_LANGUAGE", "parentDescriptionLanguage applies only to an existing-parent Description update.")
        return delta, transformations, issues
    described = [(i, row) for i, row in enumerate(delta[PARENT], 1)
                 if "Description" in row]
    if not described:
        if parent_description_language is not None:
            issue("DESCRIPTION_LANGUAGE", "parentDescriptionLanguage requires a parent Description in the original request.")
        return delta, transformations, issues
    try:
        if baseline is None:
            raise ContractError("A complete current populated baseline is required for Description normalization.")
        if origin(baseline.get("environment")) != origin(environment):
            raise ContractError("Description normalization requires a baseline bound to the selected environment.")
        parents, children = index_baseline(baseline)
    except (ContractError, AttributeError, KeyError, TypeError) as exc:
        issue("DESCRIPTION_BASELINE", str(exc), technical=True)
        return delta, transformations, issues
    selected = [(i, row) for i, row in described
                if parent_description_language is not None
                or row.get("Description") != parents.get(row["Name"], {}).get("Description", "")]
    if not selected:
        # Preserve the supported unchanged native echo when no language choice
        # was supplied. It never authorizes a changed parent-native value.
        return delta, transformations, issues
    if parent_description_language is None:
        for index, _ in selected:
            issue("DESCRIPTION_LANGUAGE_REQUIRED", "Select parentDescriptionLanguage explicitly using an installed Fusion language code; changed parent text is prepared as an existing translation update.", parent_row=index)
        return delta, transformations, issues
    language = parent_description_language
    if not isinstance(language, str) or not language.strip() or len(language) > 4:
        issue("DESCRIPTION_LANGUAGE", "parentDescriptionLanguage must be an exact Fusion language code up to four characters.")
        return delta, transformations, issues
    try:
        refs = references if isinstance(references, dict) else {}
        languages = _reference_rows(refs.get("languages"), environment=environment,
                                    path=LANGUAGE_PATH)
        if any(not isinstance(row.get("LanguageCode"), str)
               or not row["LanguageCode"].strip() for row in languages):
            raise ContractError("Installed-language response contains an unavailable language identity.")
        matches = [row for row in languages if row.get("LanguageCode") == language]
        if not matches:
            issue("DESCRIPTION_LANGUAGE_NO_MATCH", "Selected Description language is absent from the complete installed-language response.")
        elif len(matches) != 1:
            issue("DESCRIPTION_LANGUAGE_AMBIGUOUS", "Selected Description language has multiple exact matches.", technical=True)
        elif not isinstance(matches[0].get("InstalledFlag"), str) or not matches[0]["InstalledFlag"].strip():
            raise ContractError("Selected language installation status is unavailable.")
        elif matches[0]["InstalledFlag"] not in {"B", "I"}:
            issue("DESCRIPTION_LANGUAGE_INELIGIBLE", "Selected Description language is not installed with B/I status.")
    except (ContractError, KeyError, TypeError) as exc:
        issue("DESCRIPTION_LANGUAGE_EVIDENCE", str(exc), technical=True)
    if issues:
        return delta, transformations, issues
    supplied = {(row[LINK], row["Language"]): row
                for row in delta.get(TRANSLATION, [])}
    for index, parent in selected:
        key = (parent["Name"], language)
        if key not in children:
            issue("DESCRIPTION_TRANSLATION_MISSING", "Selected parent/language must identify one existing translation; adding a language during update is held.", parent_row=index)
            continue
        child = supplied.get(key)
        if child is not None and "Description" in child and child["Description"] != parent["Description"]:
            issue("TEXT_ALIAS", "Parent Description and the selected existing translation specify conflicting descriptions.", parent_row=index)
            continue
        if child is None:
            child = {LINK: key[0], "Language": key[1]}
            delta.setdefault(TRANSLATION, []).append(child)
            supplied[key] = child
        child["Description"] = parent.pop("Description")
        transformations.append(dict(member=PARENT, parentRow=index,
                                    attribute="Description", targetMember=TRANSLATION,
                                    targetLanguage=language,
                                    transformation="Parent Description intent to the selected existing translation Description before capture"))
    return delta, transformations, issues


def _validate_single_package(
    package, *, operation, baseline=None, references=None, requested_rows=None
):
    """Return local findings; reference context is data, not proof of a live call."""
    if not isinstance(operation, str) or operation not in {"create", "update"}:
        return blocked_input("Operation must be create or update.")
    if references is not None and not isinstance(references, dict):
        return blocked_input("References must be an object.")
    issues = []
    refs = references if references is not None else {}

    def issue(code, message, member=None, attribute=None):
        item = {
            "code": code,
            "message": message,
            "failureClass": "input_validation",
            "blocking": True,
        }
        item.update(
            {k: v for k, v in {"member": member, "attribute": attribute}.items() if v}
        )
        if code in {"SCALE_EVIDENCE", "LANGUAGE_EVIDENCE"}:
            item.update(owner="implementation", nextAction="Acquire complete valid evidence through the declared reader; dependent membership checks are Not assessed.")
        if code == "LANGUAGE_AMBIGUOUS":
            item.update(failureClass="catalog_mismatch", owner="implementation",
                        nextAction="Resolve the duplicate exact language identities in the selected target evidence; do not choose an arbitrary match.")
        issues.append(item)

    if operation not in {"create", "update"}:
        issue(
            "OPERATION",
            "Only explicit custom create or unchanged-name update is supported.",
        )
    proposed = package["rows"]
    if len(proposed[PARENT]) != 1:
        issue("PARENT_COUNT", "Submit exactly one named custom parent per package.")
    parent = proposed[PARENT][0] if len(proposed[PARENT]) == 1 else {}
    name = parent.get("Name", "")
    if not isinstance(name, str) or not name.strip() or len(name) > 240:
        issue(
            "NAME",
            "Name must be nonblank text of at most 240 characters.",
            PARENT,
            "Name",
        )
    for member, rows in proposed.items():
        seen = set()
        for row in rows:
            key = tuple(row.get(field) for field in KEYS[member])
            if key in seen:
                issue("DUPLICATE_KEY", "Duplicate native row identity.", member)
            seen.add(key)
            for field, value in row.items():
                if not isinstance(value, str):
                    issue("VALUE_TYPE", "Native values must be strings.", member, field)
                elif re.search(
                    r"[\x00-\x08\x0b\x0c\x0e-\x1f\ud800-\udfff\ufffe\uffff]", value
                ):
                    issue(
                        "INVALID_XML_TEXT",
                        "Text contains characters not supported by native XML.",
                        member,
                        field,
                    )
                elif len(value.encode("utf-8")) > 4000:
                    issue(
                        "CSV_CELL_BYTES",
                        "Native CSV cells must not exceed 4000 UTF-8 bytes.",
                        member,
                        field,
                    )
                elif field in {"Name", "Description"} and len(value) > (
                    240 if field == "Name" else 2000
                ):
                    issue(
                        "TEXT_LENGTH", "Text exceeds its native length.", member, field
                    )
    retained = None
    baseline_children = {}
    try:
        if baseline is None:
            raise ContractError(
                "A selected current populated-export baseline is required for absence and preservation checks."
            )
        if (
            baseline["environment"] != package["environment"]
            or baseline["release"] != package["release"]
        ):
            raise ContractError(
                "Template/proposal and baseline must share environment and release."
            )
        parents, children = index_baseline(baseline)
        exact = parents.get(name)
        near = [
            n
            for n in parents
            if n != name and n.strip().casefold() == name.strip().casefold()
        ]
        if (
            near
            or operation == "create"
            and exact is not None
            or operation == "update"
            and exact is None
        ):
            raise ContractError(
                "Create requires absent exact/near identity; update requires one unchanged exact Name."
            )
        if operation == "update":
            retained = exact
            if retained.get("SpreadCurveCode", ""):
                raise ContractError(
                    "Seeded curve updates are outside the custom update scope."
                )
        baseline_children = {
            key: value for key, value in children.items() if key[0] == name
        }
        other_names = {n.strip().casefold() for n in parents if n != name}
        other_names |= {
            r.get("Name", "").strip().casefold()
            for (p, _), r in children.items()
            if p != name
        }
        if name.strip().casefold() in other_names:
            raise ContractError(
                "Parent name collides with another parent's translated name."
            )
        for row in proposed[TRANSLATION]:
            if row.get("Name", "").strip().casefold() in other_names:
                raise ContractError(
                    "Translated name collides with another parent's translated name."
                )
    except (ContractError, KeyError, TypeError) as exc:
        issue("BASELINE_IDENTITY", str(exc))
    effective = dict(retained or {})
    effective.update(parent)
    if effective.get("SpreadCurveCode", ""):
        issue(
            "SEEDED_IDENTITY",
            "Do not create or alter seeded classification.",
            PARENT,
            "SpreadCurveCode",
        )
    for field in ("StartDate", "RoundingFactorCode", *POINTS):
        if not effective.get(field, "").strip():
            issue(
                "REQUIRED",
                "Required effective value is missing or blank.",
                PARENT,
                field,
            )
    for field in POINTS:
        if field in effective and not re.fullmatch(r"\d+", effective[field]):
            issue("FACTOR", "Weights must be nonnegative whole numbers.", PARENT, field)
    if all(re.fullmatch(r"\d+", effective.get(field, "")) for field in POINTS):
        weights = [int(effective[f]) for f in POINTS]
        if any(value > 9223372036854775807 for value in weights):
            issue(
                "FACTOR_RANGE", "Weights exceed the native signed long range.", PARENT
            )
        if sum(weights) <= 0:
            issue(
                "TOTAL",
                "At least one positive weight is required; no total-100 rule applies.",
                PARENT,
            )
    try:
        for field in ("StartDate", "EndDate"):
            if effective.get(field) and not re.fullmatch(
                r"\d{4}/\d{2}/\d{2}", effective[field]
            ):
                raise ContractError(
                    "Native CSV dates require YYYY/MM/DD; normalize explicit ISO input before Data Loader capture."
                )
        start = parse_date(effective.get("StartDate"))
        if effective.get("EndDate") and parse_date(effective["EndDate"]) < start:
            issue("DATE_ORDER", "To Date must be on or after From Date.", PARENT)
    except ContractError as exc:
        issue("DATE", str(exc), PARENT)
    if len(effective.get("RoundingFactorCode", "")) > 30:
        issue("SCALE_LENGTH", "Amount Scale code exceeds 30 characters.", PARENT)
    if operation == "update" and retained:
        if "Description" in parent and parent["Description"] != retained.get("Description", ""):
            issue(
                "PARENT_DESCRIPTION_HELD",
                "Changed native parent Description is held because the import session language is not bound; prepare the original business request with an explicit parentDescriptionLanguage to target one existing translation instead.",
                PARENT,
                "Description",
            )
            issues[-1].update(
                failureClass="catalog_mismatch",
                owner="implementation",
                nextAction="Prepare a new native artifact from the original request using explicit parentDescriptionLanguage, or address one existing translation directly; preserve all unrelated translations.",
            )
        for field, value in parent.items():
            if value == "" and retained.get(field, "") != "":
                issue(
                    "CLEAR_HELD",
                    "Clearing an existing value is outside scope.",
                    PARENT,
                    field,
                )
        current_keys = {
            (row.get(LINK), row.get("Language")) for row in proposed[TRANSLATION]
        }
        if not current_keys <= set(baseline_children):
            issue(
                "TRANSLATION_PRESERVATION",
                "Only existing translation identities may be updated; new/removal relationships are held.",
                TRANSLATION,
            )
    translation_rows = []
    for row in proposed[TRANSLATION]:
        key = (row.get(LINK), row.get("Language"))
        child = dict(baseline_children.get(key, {})) if operation == "update" else {}
        child.update(row)
        translation_rows.append(child)
    lang_keys = {}
    for row in translation_rows:
        language, source_lang = row.get("Language", ""), row.get("SourceLang", "")
        if row.get(LINK) != name or not row.get("Name", "").strip():
            issue(
                "TRANSLATION_PARENT",
                "Translation needs this exact parent Name and nonblank translated Name.",
                TRANSLATION,
            )
        if (
            not language.strip()
            or len(language) > 4
            or not source_lang.strip()
            or len(source_lang) > 4
        ):
            issue(
                "LANGUAGE_SHAPE",
                "Language and SourceLang require explicit Fusion codes up to four characters.",
                TRANSLATION,
            )
        key = (name, language)
        lang_keys[language] = row
        if operation == "update" and key in baseline_children:
            if row.get("Name") != baseline_children[key]["Name"]:
                issue(
                    "TRANSLATED_RENAME",
                    "Changing a translated Name may change the natural key; rename is held.",
                    TRANSLATION,
                    "Name",
                )
            if source_lang != baseline_children[key]["SourceLang"]:
                issue(
                    "SOURCE_LANGUAGE",
                    "Retain the existing SourceLang relationship.",
                    TRANSLATION,
                )
            for field, value in row.items():
                if value == "" and baseline_children[key].get(field, "") != "":
                    issue(
                        "CLEAR_HELD",
                        "Translation clearing is held.",
                        TRANSLATION,
                        field,
                    )
    if "Description" in parent:
        for row in proposed[TRANSLATION]:
            if "Description" in row and row["Description"] != parent["Description"]:
                issue(
                    "TEXT_ALIAS",
                    "Conflicting parent and translated descriptions require an established locale contract; do not submit conflicting aliases.",
                    TRANSLATION,
                    "Description",
                )
    if operation == "create":
        for row in translation_rows:
            if row.get("Language") == row.get("SourceLang") and (
                row.get("Name") != name
                or row.get("Description", "") != effective.get("Description", "")
            ):
                issue(
                    "SOURCE_TEXT_ALIAS",
                    "A supplied self-source translation must align with the parent Name and Description.",
                    TRANSLATION,
                )
            source = lang_keys.get(row.get("SourceLang"))
            if not source or source.get("Language") != source.get("SourceLang"):
                issue(
                    "SOURCE_LANGUAGE",
                    "Each SourceLang must identify a supplied self-source row for this parent.",
                    TRANSLATION,
                )
    if (
        operation == "create"
        or retained
        and effective.get("RoundingFactorCode") != retained.get("RoundingFactorCode")
    ):
        try:
            scales = _reference_rows(
                refs.get("amountScale"),
                environment=package["environment"],
                path=SCALE_PATH,
            )
            matches = [
                row
                for row in scales
                if row.get("LookupCode") == effective.get("RoundingFactorCode")
            ]
            if not matches:
                issue("SCALE_NO_MATCH", "No exact code exists in the complete Amount Scale response.", PARENT, "RoundingFactorCode")
            elif len(matches) > 1:
                issue("SCALE_AMBIGUOUS", "Multiple exact Amount Scale codes require resolution.", PARENT, "RoundingFactorCode")
            elif not isinstance(matches[0].get("Meaning"), str):
                raise ContractError("Amount Scale response is missing its required meaning.")
        except (ContractError, TypeError, KeyError) as exc:
            issue("SCALE_EVIDENCE", str(exc), PARENT, "RoundingFactorCode")
    if translation_rows:
        try:
            langs = _reference_rows(
                refs.get("languages"),
                environment=package["environment"],
                path=LANGUAGE_PATH,
            )
            for code in {
                row.get(field)
                for row in translation_rows
                for field in ("Language", "SourceLang")
            }:
                matches = [row for row in langs if row.get("LanguageCode") == code]
                if not matches:
                    issue("LANGUAGE_NO_MATCH", "Language code is absent from the complete response.", TRANSLATION)
                elif len(matches) > 1:
                    issue("LANGUAGE_AMBIGUOUS", "Multiple exact language codes require resolution.", TRANSLATION)
                elif "InstalledFlag" not in matches[0]:
                    raise ContractError("Language installation status is unavailable; eligibility is not assessed.")
                elif matches[0]["InstalledFlag"] not in {"B", "I"}:
                    issue("LANGUAGE_INELIGIBLE", "Resolved language is not installed with B/I status.", TRANSLATION)
        except (ContractError, TypeError, KeyError) as exc:
            issue("LANGUAGE_EVIDENCE", str(exc), TRANSLATION)
    comparison = "deferred: native source defines supplied values; original user delta was not provided"
    if requested_rows is not None:
        comparison = "not checked: operation or baseline identity unresolved"
        try:
            requested, _ = canonical_request_rows(requested_rows, operation)
            if requested[PARENT][0]["Name"] != name:
                raise ContractError(
                    "Original intent and proposal must identify the same exact parent Name."
                )
            if operation == "create":
                expected_parent = {field: "" for field in FIELDS[PARENT]}
                expected_parent.update(requested[PARENT][0])
                if {
                    field: parent.get(field, "") for field in FIELDS[PARENT]
                } != expected_parent:
                    raise ContractError(
                        "Proposed create values differ from the original request."
                    )
                wanted = {
                    tuple(row[field] for field in KEYS[TRANSLATION]): row
                    for row in requested.get(TRANSLATION, [])
                }
                actual = {
                    tuple(row.get(field) for field in KEYS[TRANSLATION]): row
                    for row in proposed[TRANSLATION]
                }
                if set(wanted) != set(actual):
                    raise ContractError(
                        "Submitted create translations must match the exact requested identities."
                    )
                for key, row in wanted.items():
                    expected = {field: "" for field in FIELDS[TRANSLATION]}
                    expected.update(row)
                    if {
                        field: actual[key].get(field, "")
                        for field in FIELDS[TRANSLATION]
                    } != expected:
                        raise ContractError(
                            "Proposed create translation differs from the original request."
                        )
                comparison = "checked against supplied request"
            elif operation == "update" and retained:
                expected_parent = dict(retained)
                expected_parent.update(requested[PARENT][0])
                if effective != expected_parent:
                    raise ContractError(
                        "Proposed parent differs from the requested delta plus preserved baseline."
                    )
                wanted = {key: dict(value) for key, value in baseline_children.items()}
                for row in requested.get(TRANSLATION, []):
                    key = (row.get(LINK), row.get("Language"))
                    if key not in wanted:
                        raise ContractError(
                            "New translation identities are outside update scope."
                        )
                    wanted[key].update(row)
                requested_keys = {
                    (row.get(LINK), row.get("Language"))
                    for row in requested.get(TRANSLATION, [])
                }
                if requested_keys != {
                    (row.get(LINK), row.get("Language"))
                    for row in proposed[TRANSLATION]
                }:
                    raise ContractError(
                        "Submitted translation rows must correspond exactly to the declared update delta."
                    )
                for row in translation_rows:
                    key = (row.get(LINK), row.get("Language"))
                    effective_child = dict(baseline_children.get(key, {}))
                    effective_child.update(row)
                    if effective_child != wanted.get(key):
                        raise ContractError(
                            "Proposed translation differs from the requested delta plus preserved baseline."
                        )
                comparison = "checked against supplied request"
        except (ContractError, AttributeError, TypeError, KeyError) as exc:
            comparison = "failed against supplied request"
            issue(
                "PRESERVATION" if operation == "update" else "REQUEST_INTENT", str(exc)
            )
    return {
        "status": "blocked" if issues else "locally_valid",
        "taskCode": TASK,
        "operation": operation,
        "issues": issues,
        "changes": [],
        "localChecks": "native shape, effective fields, unchanged identity and supplied reference-page consistency",
        "requestedDeltaComparison": comparison,
        "textAliasNote": "Parent Description is a locale-sensitive translation view. Explicit parentDescriptionLanguage maps original parent text intent to one existing translation before capture; native changed parent text remains held. Readback compares exact TL state and constrains the parent alias to baseline-compatible expected translation text.",
        "workflowOwnedChecks": [
            "Current complete unfiltered populated baseline acquisition and freshness for every baseline, including empty exports",
            "Authentic current target reference reads, privileges and target release compatibility",
            "Core retained preflight, final-archive task evaluation and public Task Hook preview/approval/archive verification",
            "Fusion acceptance, row errors and independent post-execution business readback",
        ],
        "serverValidation": "not_run",
    }


def batch_issues(rows, operation):
    """Cross-parent constraints; never coerce identities or complete sparse rows."""
    issues = []

    def add(code, message, member, row):
        issues.append(dict(code=code, message=message, member=member, row=row,
                           failureClass="input_validation", blocking=True))

    parents = rows.get(PARENT, [])
    names = {row["Name"] for row in parents}
    locations = {}
    for index, row in enumerate(parents, 1):
        locations.setdefault(row["Name"].strip().casefold(), []).append(
            (row["Name"], PARENT, index))
    for index, row in enumerate(rows.get(TRANSLATION, []), 1):
        owner = row[LINK]
        if owner not in names:
            add("BATCH_ORPHAN", "Translation must reference an exact submitted parent Name.",
                TRANSLATION, index)
        if row.get("Name"):
            locations.setdefault(row["Name"].strip().casefold(), []).append(
                (owner, TRANSLATION, index))
    for entries in locations.values():
        if len({owner for owner, _, _ in entries}) > 1:
            for _, member, index in entries:
                add("BATCH_NAME_COLLISION", "Names or translated names collide across submitted parents.",
                    member, index)
    if operation == "update":
        for member, values in rows.items():
            if len({frozenset(row) for row in values}) > 1:
                add("BATCH_COLUMN_MASK", "Update rows in one CSV must use identical columns; split differing masks into separate packages.",
                    member, 0)
            for index, row in enumerate(values, 1):
                if any(value == "" for value in row.values()):
                    add("CLEAR_HELD", "Explicit blank updates are held; omit unchanged columns or rows.",
                        member, index)
    return issues


def parent_rows(rows, name):
    """Select a curve without changing child order or synthesizing relationships."""
    return {PARENT: [row for row in rows[PARENT] if row["Name"] == name],
            TRANSLATION: [row for row in rows.get(TRANSLATION, []) if row[LINK] == name]}


def validate_package(package, *, operation, baseline=None, references=None, requested_rows=None,
                     parent_description_language=None):
    """Validate every curve and batch relationship before a whole-package handoff."""
    if not isinstance(operation, str) or operation not in {"create", "update"}:
        return blocked_input("Operation must be create or update.")
    if references is not None and not isinstance(references, dict):
        return blocked_input("References must be an object.")
    try:
        rows = package["rows"]
        # Validate the containers and identities without normalizing captured values.
        canonical_request_rows(rows, operation)
        original, transformations, normalization_issues = None, [], []
        if requested_rows is not None:
            original, transformations, normalization_issues = normalize_request_rows(
                requested_rows, operation, baseline=baseline, references=references,
                environment=package["environment"],
                parent_description_language=parent_description_language)
        elif parent_description_language is not None:
            raise ContractError("An original request is required for Description normalization.")
    except (ContractError, KeyError, TypeError, ValueError) as exc:
        return blocked_input(str(exc))
    issues = normalization_issues + batch_issues(rows, operation)
    if original is not None:
        issues.extend(batch_issues(original, operation))
        if {r["Name"] for r in rows[PARENT]} != {r["Name"] for r in original[PARENT]}:
            issues.append(dict(code="REQUEST_INTENT", message="Submitted parent identities must match the original request exactly.",
                               failureClass="input_validation", blocking=True))
    if operation == "update" and original is not None:
        for member in (PARENT, TRANSLATION):
            wanted = {tuple(row.get(k) for k in KEYS[member]): row for row in original.get(member, [])}
            for index, row in enumerate(rows.get(member, []), 1):
                key = tuple(row.get(k) for k in KEYS[member])
                if key in wanted and set(row) != set(wanted[key]):
                    issues.append(dict(code="REQUEST_INTENT", message="Update columns must match the original sparse request exactly.",
                                       member=member, row=index, failureClass="input_validation", blocking=True))
    # Preserve the existing one-curve result contract and diagnostics.
    if len(rows[PARENT]) == 1 and not issues:
        result = _validate_single_package(package, operation=operation, baseline=baseline,
                                         references=references, requested_rows=original)
        result["transformations"] = transformations
        return result
    results = []
    shared = {}
    for index, parent in enumerate(rows[PARENT], 1):
        selected = parent_rows(rows, parent["Name"])
        result = _validate_single_package(
            {**package, "rows": selected}, operation=operation, baseline=baseline,
            references=references,
            requested_rows=parent_rows(original, parent["Name"]) if original is not None
                           and any(r["Name"] == parent["Name"] for r in original[PARENT]) else None)
        results.append(dict(parentRow=index, status=result["status"],
                            requestedDeltaComparison=result["requestedDeltaComparison"]))
        for finding in result["issues"]:
            finding = {**finding, "parentRow": index}
            if finding["code"] in {"SCALE_EVIDENCE", "LANGUAGE_EVIDENCE"}:
                # Shared evidence failures are one cause with all affected parent rows.
                key = (finding["code"], finding["message"])
                if key in shared:
                    shared[key]["parentRows"].append(index)
                    continue
                finding.pop("parentRow")
                finding["parentRows"] = [index]
                finding["dependentChecks"] = "Not assessed: required reference evidence is unavailable or unresolved"
                shared[key] = finding
            issues.append(finding)
    unique = {}
    for finding in issues:
        key = json.dumps(finding, sort_keys=True)
        unique.setdefault(key, finding)
    issues = list(unique.values())
    return dict(status="blocked" if issues else "locally_valid", taskCode=TASK,
                operation=operation, parentCount=len(rows[PARENT]), curveResults=results,
                issues=issues, changes=[], transformations=transformations, serverValidation="not_run",
                requestedDeltaComparison=("deferred: original user delta was not provided" if original is None
                    else "failed against supplied request" if any(i["code"] in {"REQUEST_INTENT", "PRESERVATION"} for i in issues)
                    else "checked against supplied request" if all(r["requestedDeltaComparison"].startswith("checked") for r in results)
                    else "not checked: operation or baseline identity unresolved"),
                workflowOwnedChecks=["Current complete target baseline and authentic reference evidence",
                                     "Core retained preflight, final-archive evaluation and public Task Hook preview/approval/archive verification",
                                     "Fusion acceptance, row errors and independent populated-export readback"])


def validate_archive(
    content,
    *,
    operation,
    environment,
    baseline=None,
    references=None,
    requested_rows=None,
    parent_description_language=None,
):
    try:
        package = read_package(content, environment=environment)
        retained = (
            read_package(baseline, environment=environment, full_headers=True)
            if baseline is not None
            else None
        )
        return validate_package(
            package,
            operation=operation,
            baseline=retained,
            references=references,
            requested_rows=requested_rows,
            parent_description_language=parent_description_language,
        )
    except (ContractError, TypeError, ValueError, OverflowError) as exc:
        return {
            "status": "blocked",
            "taskCode": TASK,
            "issues": [
                {
                    "code": "PACKAGE",
                    "message": str(exc) if isinstance(exc,ContractError) else "PLANNING_INPUT_OR_ARTIFACT_FAILURE",
                    "failureClass": getattr(exc, "failure_class", "catalog_mismatch"),
                    "blocking": True,
                }
            ],
            "changes": [],
            "serverValidation": "not_run",
        }


def validate_captured(event, context):
    """Validate a legacy offline fixture; current Core does not supply this event."""
    try:
        context_objects(context)
        if (
            not isinstance(event, dict)
            or event.get("state") != "awaiting_task_rules"
            or not isinstance(event.get("taskValidation"), dict)
            or event["taskValidation"].get("taskCode") != TASK
        ):
            raise ContractError(
                "Runtime capture requires awaiting_task_rules and this exact taskValidation.taskCode."
            )
        environment = context["environment"]
        package = captured_package(event, environment=environment)
        retained = captured_package(
            context["baseline"], environment=environment, full_headers=True
        )
        request = context.get("request", {})
        result = validate_package(
            package,
            operation=context["operation"],
            baseline=retained,
            references=context.get("references"),
            requested_rows=request.get("rows"),
            parent_description_language=request.get("parentDescriptionLanguage"),
        )
        return result
    except (ContractError, KeyError, TypeError, ValueError, OverflowError) as exc:
        return {
            "status": "blocked",
            "taskCode": TASK,
            "issues": [
                {
                    "code": "CAPTURED_CONTEXT",
                    "message": str(exc),
                    "failureClass": getattr(exc, "failure_class", "input_validation"),
                    "blocking": True,
                }
            ],
            "changes": [],
            "serverValidation": "not_run",
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--archive", type=Path)
    group.add_argument(
        "--captured-session",
        help="Legacy offline fixture only, or - for stdin; current Core does not supply this event. Execution uses --archive.",
    )
    parser.add_argument(
        "--context",
        type=Path,
        help="Qualified request/reference evidence for final-archive evaluation before preview",
    )
    parser.add_argument("--operation", choices=["create", "update"])
    parser.add_argument("--environment")
    parser.add_argument(
        "--baseline", type=Path, help="Offline independent populated native export only"
    )
    parser.add_argument("--project-root", type=Path)
    args = parser.parse_args()
    try:
        with (nullcontext(None) if args.captured_session == "-" and not any([args.archive,args.context,args.baseline]) else PlanningEvidence(args.project_root, "PJO_MANAGE_SPREAD_CURVES")) as evidence:
            snapshots = evidence.snapshot({'archive': args.archive, 'baseline': args.baseline, 'context': args.context, 'captured_session': args.captured_session if args.captured_session != '-' else None}) if evidence else {}
            if args.captured_session:
                if args.baseline or args.context:
                    raise ContractError(
                        "Captured runtime validation uses embedded baseline/reference context; no disk sidecar reads."
                    )
                text = (
                    sys.stdin.read()
                    if args.captured_session == "-"
                    else snapshots['captured_session'].decode('utf-8')
                )
                payload = json.loads(text)
                if not isinstance(payload, dict):
                    raise ContractError("Captured envelope must be an object.")
                result = validate_captured(payload["event"], payload["context"])
            else:
                context = json.loads(snapshots['context'].decode('utf-8')) if args.context else {}
                context_objects(context)
                selected_operation = args.operation or context.get("operation")
                if context.get("request", {}).get("operation", selected_operation) != selected_operation:
                    raise ContractError("Original request operation must match the validation operation.")
                result = validate_archive(
                    snapshots['archive'],
                    operation=args.operation or context.get("operation"),
                    environment=args.environment or context.get("environment"),
                    baseline=snapshots['baseline'] if args.baseline else None,
                    references=context.get("references"),
                    requested_rows=context.get("request", {}).get("rows"),
                    parent_description_language=context.get("request", {}).get("parentDescriptionLanguage"),
                )
    except (
        OSError,
        json.JSONDecodeError,
        KeyError,
        ContractError,
        TypeError,
        ValueError,
    ) as exc:
        result = {
            "status": "blocked",
            "issues": [
                {
                    "code": "INPUT",
                    "message": str(exc),
                    "failureClass": (
                        "artifact_persistence"
                        if isinstance(exc, OSError)
                        else getattr(exc, "failure_class", "input_validation")
                    ),
                    "blocking": True,
                }
            ],
            "serverValidation": "not_run",
        }
    print(json.dumps(result, indent=2))
    return 1 if result["status"] == "blocked" else 0


if __name__ == "__main__":
    raise SystemExit(main())
