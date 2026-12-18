#!/usr/bin/env python3
"""Build a validated, credential-free FACPQ setup-task import package."""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import re
import stat
import sys
import tempfile
import urllib.parse
import zipfile
from contextlib import closing
from pathlib import Path
from typing import Any
from xml.parsers import expat


CONFIG = "ORA_ZCA_SALES_TRANS_INTEG_CONFIG.csv"
DETAILS = "ORA_ZCA_SO_SETUP_REF_DETAILS.csv"
REVENUE = "ORA_ZCA_SO_SETUP_DSBL_REV_FLD.csv"
OBJECT_MAP = "ORA_ZCA_SO_SETUP_OBJECT_MAP_VO.csv"
ATTRIBUTE_MAP = "ORA_ZCA_SO_OBJECT_MAP_ATTR_SETUP.csv"
REFERENCE = "ORA_ZCA_SALES_TRANS_INTEG_CONFIG.SetupRefCode"
EXPECTED_CONSUMER = (
    "cx.sales.integrations.manage-oracle-cx-sales-to-oracle-cpq-cloud-integration"
)
ACTIONS = {
    "ZCA_CREATE_TRANSACTION": "CreateQuoteUrl",
    "ZCA_EDIT_TRANSACTION": "EditQuoteUrl",
    "ZCA_COPY_TRANSACTION": "CopyQuoteUrl",
    "ZCA_CREATE_TRANSACTION_VERSION": "CreateVersionUrl",
    "ZCA_GET_PROPOSAL": "GetProposalUrl",
}
SENSITIVE_FIELD = re.compile(
    r"username|password|secret|token|credential|authorization|cookie", re.IGNORECASE
)
CREDENTIAL_ASSIGNMENT = re.compile(
    # Do not restart a failed match inside a long dotted/hyphenated field.
    r"(?<![\w.-])(?P<quote>['\"])?(?(quote)[^\S\r\n]*)"
    r"(?P<field>[\w.-]+)(?(quote)[^\S\r\n]*(?P=quote))"
    r"\s*[:=][^\S\r\n]*"
)
RETAINED_FORMATS = {".csv", ".json", ".xml", ".rels", ".txt"}
MAX_VALIDATION_DEPTH = 64
MAX_INSPECTION_FACTOR = 8
XML_MARKUP = re.compile(r"<(?=[^\s\d=]|$)")
JSON_MARKUP = re.compile(r'\{\s*"|\[\s*(?:["{\[]|true\b|false\b|null\b|[-\d])')
URI_USERINFO = re.compile(r"//[^\s/?#<>\"']*@")
VARIABLE_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
REST_VERSION = re.compile(r"^v[0-9]+$")
POSITIVE_ID = re.compile(r"^[1-9][0-9]*$")
PLACEHOLDER_URL = "https://ThisURLMustBeChanged.com"
PLACEHOLDER_HOSTS = {"thisurlmustbechanged.com"}
REPOSITORY_ROOT = Path(__file__).resolve().parents[6]
PROJECTS_ROOT = REPOSITORY_ROOT / "project"
MAX_COMPRESSION_RATIO = 200

# Use Core's public local-processing interfaces for immutable snapshots,
# complete ZIP validation, bounded member reads, CSV limits and worker timeouts.
CORE_LOADER_SCRIPTS = REPOSITORY_ROOT / "core/data-loader/scripts"
if str(CORE_LOADER_SCRIPTS) not in sys.path:
    sys.path.insert(0, str(CORE_LOADER_SCRIPTS))
import processing_limits as processing


class PackageBuilderError(ValueError):
    """Input, safety, or package-contract failure."""


def validate_baseline_members(members: list[zipfile.ZipInfo]) -> None:
    """Require unambiguous portable member names in the FACPQ task baseline."""
    destinations: dict[tuple[str, ...], bool] = {}
    for member in members:
        name = member.orig_filename
        path = name[:-1] if name.endswith("/") else name
        parts = path.split("/")
        if (
            not path
            or "\\" in name
            or any(ord(character) < 32 or ord(character) == 127 for character in name)
            or any(part in {"", ".", ".."} or ":" in part for part in parts)
            or name != member.filename
        ):
            raise PackageBuilderError("FACPQ baseline contains an unsafe member path.")
        kind = stat.S_IFMT(member.external_attr >> 16)
        if kind not in {0, stat.S_IFREG, stat.S_IFDIR} or (
            kind and (kind == stat.S_IFDIR) != member.is_dir()
        ):
            raise PackageBuilderError(
                "FACPQ baseline members must be regular files or directories."
            )
        key = tuple(part.casefold() for part in parts)
        if key in destinations:
            raise PackageBuilderError("FACPQ baseline contains duplicate member paths.")
        destinations[key] = member.is_dir()
    ordered = sorted(destinations)
    for parent, child in zip(ordered, ordered[1:]):
        if not destinations[parent] and child[:len(parent)] == parent:
            raise PackageBuilderError("FACPQ baseline contains conflicting file and directory paths.")


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    for name in (
        "baseline-zip",
        "manifest",
        "action-contract",
        "setup-ref-code",
        "name",
        "description",
        "fusion-environment",
        "output-zip",
        "preview-output",
    ):
        parser.add_argument(f"--{name}", required=True)
    parser.add_argument("--active", choices=("Y", "N"), default="Y")
    parser.add_argument("--default", choices=("Y", "N"), default="Y")
    parser.add_argument(
        "--revenue-policy", choices=("unrestricted", "restricted"), required=True
    )
    parser.add_argument(
        "--reconciliation-option",
        choices=("ORA_ROOTS", "ORA_PARTS"),
        required=True,
    )
    parser.add_argument(
        "--mapping-policy",
        choices=("preserve-baseline", "leave-empty"),
        default="preserve-baseline",
    )
    parser.add_argument("--deactivate-existing", action="store_true")
    parser.add_argument("--create-if-missing", action="store_true")
    parser.add_argument(
        "--existing-endpoints-file",
        help=(
            "Optional JSON object mapping existing SetupRefCode values to exact "
            "same-target endpoint origins when the baseline contains portable sentinels."
        ),
    )
    parser.add_argument(
        "--overwrite-output",
        action="store_true",
        help="Replace existing package and preview files only after explicit approval.",
    )
    return parser.parse_args(argv)


def csv_read(raw: bytes, label: str) -> tuple[list[str], list[dict[str, str]]]:
    with closing(processing.csv_rows(raw, label)) as reader:
        fields = next(reader, None)
        if not fields or any(not field for field in fields):
            raise PackageBuilderError(f"{label} has no complete CSV header.")
        if len(set(fields)) != len(fields):
            raise PackageBuilderError(f"{label} has duplicate CSV columns.")
        rows = []
        for values in reader:
            if not values:
                continue
            if len(values) != len(fields):
                raise PackageBuilderError(f"{label} has a row that does not match its header.")
            rows.append(dict(zip(fields, values)))
    return fields, rows


def csv_write(fields: list[str], rows: list[dict[str, str]]) -> bytes:
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode("utf-8")


def load_json_object(
    path_value: str, label: str, *, source_digests: dict[Path, str] | None = None
) -> tuple[Path, dict[str, Any]]:
    path = Path(path_value).expanduser().resolve()
    if not path.is_file():
        raise PackageBuilderError(f"{label} does not exist.")
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise PackageBuilderError(f"{label} contains duplicate JSON keys.")
            result[key] = value
        return result
    try:
        content = processing.read_source(path)
        text = content.decode("utf-8-sig")
        validate_json_nesting(text)
        payload = json.loads(text, object_pairs_hook=unique_object)
    except PackageBuilderError:
        raise
    except (OSError, UnicodeError, ValueError, RecursionError):
        raise PackageBuilderError(f"{label} must be a readable JSON object.") from None
    if not isinstance(payload, dict):
        raise PackageBuilderError(f"{label} must be a JSON object.")
    if source_digests is not None:
        source_digests[path] = hashlib.sha256(content).hexdigest()
    return path, payload


def normalize_origin(value: object, label: str) -> str:
    candidate = str(value or "").strip().rstrip("/")
    parsed = urllib.parse.urlsplit(candidate)
    if (
        parsed.scheme.lower() != "https"
        or not parsed.hostname
        or parsed.username
        or parsed.password
        or parsed.path not in {"", "/"}
        or parsed.query
        or parsed.fragment
        or parsed.hostname.lower() in PLACEHOLDER_HOSTS
    ):
        raise PackageBuilderError(
            f"{label} must be one non-placeholder HTTPS origin without credentials or a path."
        )
    port = f":{parsed.port}" if parsed.port else ""
    return f"https://{parsed.hostname}{port}"


def integration_endpoint_from_manifest(params: dict[str, object]) -> str:
    """Return a host-only endpoint when manifest host and endpoint agree."""
    host = normalize_origin(params.get("faHostUrl"), "faHostUrl")
    try:
        endpoint = normalize_origin(
            params.get("facpqEndpointUrl"), "facpqEndpointUrl"
        )
    except PackageBuilderError as exc:
        raise PackageBuilderError(
            "Integration endpoint must exactly equal the Fusion host URL and must not include /cpq."
        ) from exc
    if endpoint != host:
        raise PackageBuilderError(
            "Integration endpoint must exactly equal the Fusion host URL and must not include /cpq."
        )
    return endpoint


def project_path(value: str, overwrite: bool = False) -> Path:
    path = Path(value).expanduser()
    if ".." in path.parts:
        raise PackageBuilderError("Output must not contain parent-directory traversal.")
    if PROJECTS_ROOT.is_symlink():
        raise PackageBuilderError("Project workspace root must not be a symbolic link.")
    path = path.absolute()
    projects_root = PROJECTS_ROOT.resolve()
    try:
        relative = path.relative_to(projects_root)
    except ValueError as exc:
        raise PackageBuilderError(
            "Output must be inside this repository's project/{project_id} workspace."
        ) from exc
    if (
        len(relative.parts) < 3
        or relative.parts[0] == "_template"
        or relative.parts[1] not in {"artifacts", "exports", "baselines", "decisions", "blueprints"}
    ):
        raise PackageBuilderError(
            "Output must name an artifact in a non-template project/{project_id} workspace."
        )
    current = projects_root
    for part in relative.parts:
        current = current / part
        if current.is_symlink():
            raise PackageBuilderError("Output must not use symbolic links.")
    project_root = projects_root / relative.parts[0]
    state_path = project_root / "state" / "project-state.json"
    if (project_root / "state").is_symlink() or state_path.is_symlink():
        raise PackageBuilderError("Project initialization evidence must not use symbolic links.")
    if not state_path.is_file():
        raise PackageBuilderError(
            "Project workspace is not initialized."
        )
    if path.exists():
        if not path.is_file():
            raise PackageBuilderError("Output must be a file path.")
        if not overwrite:
            raise PackageBuilderError(
                "Output already exists; use --overwrite-output only after explicit approval."
            )
    return path


def validate_manifest(
    manifest: dict[str, Any], fusion_environment: str
) -> dict[str, str]:
    if manifest.get("status") != "ready" or manifest.get("completeness") != "complete":
        raise PackageBuilderError(
            "Metadata manifest must have status ready and completeness complete."
        )
    boundaries = manifest.get("boundaries")
    if (
        not isinstance(boundaries, dict)
        or boundaries.get("facpq_mutations") is not False
        or boundaries.get("allowed_facpq_methods") != ["GET"]
        or boundaries.get("bm_cpq_supported") is not False
        or boundaries.get("consumer") != EXPECTED_CONSUMER
    ):
        raise PackageBuilderError(
            "Metadata manifest must declare the GET-only FACPQ consumer boundary."
        )
    params = manifest.get("parameters")
    if not isinstance(params, dict):
        raise PackageBuilderError("Metadata manifest must contain a parameters object.")
    required = (
        "faHostUrl",
        "facpqEndpointUrl",
        "restFrameworkVersion",
        "processName",
        "documentName",
        "documentId",
        "copyActionId",
        "versionActionId",
    )
    missing = [field for field in required if not str(params.get(field) or "").strip()]
    if missing:
        raise PackageBuilderError(
            "Metadata manifest is missing: " + ", ".join(missing) + "."
        )
    host = normalize_origin(params["faHostUrl"], "faHostUrl")
    endpoint = normalize_origin(params["facpqEndpointUrl"], "facpqEndpointUrl")
    environment = normalize_origin(fusion_environment, "fusion-environment")
    if endpoint != host or environment != host:
        raise PackageBuilderError(
            "fusion-environment, faHostUrl, and facpqEndpointUrl must identify the same Fusion origin."
        )
    rest_version = str(params["restFrameworkVersion"]).strip().lower()
    if not REST_VERSION.fullmatch(rest_version):
        raise PackageBuilderError("restFrameworkVersion must use v<number> syntax.")
    normalized = {
        "faHostUrl": host,
        "facpqEndpointUrl": endpoint,
        "restFrameworkVersion": rest_version,
    }
    for field in ("processName", "documentName"):
        value = str(params[field]).strip()
        if not VARIABLE_NAME.fullmatch(value):
            raise PackageBuilderError(f"{field} must be an exact FACPQ variable name.")
        normalized[field] = value
    for field in ("documentId", "copyActionId", "versionActionId"):
        value = str(params[field]).strip()
        if not POSITIVE_ID.fullmatch(value):
            raise PackageBuilderError(f"{field} must be a positive numeric identifier.")
        normalized[field] = value
    return normalized


def expected_action_urls(params: dict[str, str]) -> dict[str, str]:
    process = params["processName"]
    document_id = params["documentId"]
    copy_action_id = params["copyActionId"]
    version_action_id = params["versionActionId"]
    return {
        "CreateQuoteUrl": (
            "#{'/cpq/sso/openid_connect_request.jsp?RelayState="
            "/fscmUI/redwood/cx-cpq/application/container/quotes/quotes-detail?"
            "create=true%26currency=USD%26mode=live"
            f"%26processVariableName={process}"
            "%26id=100106915720776%26inAppId=groupNode_RedwoodSales"
            "%26_partnerOpportunityNumber=' + (osc_param_OptyNumber ?: '')"
            " + '%26_partnerAccountId=' + (osc_param_AccountId ?: '')}"
        ),
        "EditQuoteUrl": (
            "#{'/cpq/sso/openid_connect_request.jsp?RelayState="
            "/fscmUI/redwood/cx-cpq/application/container/quotes/quotes-detail?"
            f"processVariableName={process}%26inAppId=groupNode_RedwoodSales%26id='"
            " + (osc_quote_ExternalReferenceNumber ?: '')}"
        ),
        "CopyQuoteUrl": (
            "#{'/sso/openid_connect_request.jsp?RelayState=/cpq/commerce/buyside/"
            "copy_processing.jsp?_partnerIdentifier=fusion"
            f"%26action_id={copy_action_id}%26version_id={version_action_id}%26bs_id='"
            + " + osc_quote_ExternalReferenceNumber"
            + f" + '%26document_id={document_id}'}}"
        ),
        "CreateVersionUrl": (
            "#{'/sso/openid_connect_request.jsp?RelayState=/cpq/commerce/buyside/"
            "document.jsp?_partnerIdentifier=fusion"
            + f"%26process={process}%26formaction=version%26action_id={version_action_id}%26bs_id='"
            + " + osc_quote_ExternalReferenceNumber}"
        ),
        "GetProposalUrl": (
            "#{'/sso/openid_connect_request.jsp?RelayState=/cpq/rest/v10/"
            f"commerceProcesses/{process}/transactions/'"
            + " +osc_quote_ExternalReferenceNumber+ '/attachments/oRCL_OSC_FileAttachment_t'}"
        ),
    }


def validate_action_contract(
    contract: dict[str, Any], contract_path: Path, manifest_path: Path, params: dict[str, str]
) -> dict[str, str]:
    if (
        contract.get("status") != "ready"
        or contract.get("platform") != "FACPQ"
        or contract.get("sso_family") != "oidc"
    ):
        raise PackageBuilderError(
            "Action contract must be a ready FACPQ OpenID Connect contract."
        )
    boundaries = contract.get("boundaries")
    if (
        not isinstance(boundaries, dict)
        or boundaries.get("network_requests") is not False
        or boundaries.get("facpq_mutations") is not False
        or boundaries.get("bm_cpq_supported") is not False
        or boundaries.get("fusion_mutations") is not False
    ):
        raise PackageBuilderError(
            "Action contract must declare the non-mutating FACPQ boundary."
        )
    source_manifest = contract.get("source_manifest")
    if (
        not source_manifest
        or Path(str(source_manifest)).expanduser().resolve() != manifest_path.resolve()
    ):
        raise PackageBuilderError(
            "Action contract is not bound to the selected metadata manifest."
        )
    actual = contract.get("action_urls")
    expected = expected_action_urls(params)
    if actual != expected:
        raise PackageBuilderError(
            "Action contract values do not exactly match the fixed FACPQ OpenID Connect expressions."
        )
    return expected


def load_existing_endpoints(path_value: str | None, target_host: str) -> dict[str, str]:
    if not path_value:
        return {}
    _, payload = load_json_object(path_value, "Existing endpoint evidence")
    endpoints: dict[str, str] = {}
    for raw_reference, raw_endpoint in payload.items():
        reference = str(raw_reference).strip()
        if not reference:
            raise PackageBuilderError("Existing endpoint evidence contains a blank reference code.")
        endpoint = normalize_origin(raw_endpoint, "Existing integration endpoint")
        if endpoint != target_host:
            raise PackageBuilderError(
                "Existing endpoint evidence does not match the selected Fusion origin."
            )
        endpoints[reference] = endpoint
    return endpoints


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def temporary_output(destination: Path) -> Path:
    project_path(str(destination), overwrite=True)
    destination.parent.mkdir(parents=True, exist_ok=True)
    project_path(str(destination), overwrite=True)
    descriptor, name = tempfile.mkstemp(
        prefix=f".{destination.name}.", suffix=".tmp", dir=destination.parent
    )
    os.close(descriptor)
    return Path(name)


def publish_output(temp_path: Path, destination: Path, overwrite: bool) -> None:
    project_path(str(destination), overwrite)
    if overwrite:
        os.replace(temp_path, destination)
        return
    try:
        os.link(temp_path, destination)
    except FileExistsError as exc:
        raise PackageBuilderError(
            "Output appeared after preflight; obtain approval before overwriting it."
        ) from exc


def redacted_value(field: str, value: str | None) -> str | None:
    if value:
        validate_text_credentials(value, "configuration change")
        if sensitive_field(field):
            return "[REDACTED]"
    return value


def config_deltas(
    fields: list[str], before_rows: list[dict[str, str]], after_rows: list[dict[str, str]]
) -> list[dict[str, Any]]:
    before_by_reference = {row.get("SetupRefCode", ""): row for row in before_rows}
    deltas: list[dict[str, Any]] = []
    for row in after_rows:
        reference = row.get("SetupRefCode", "")
        before = before_by_reference.get(reference)
        changes: dict[str, dict[str, str | None]] = {}
        for field in fields:
            old_value = before.get(field, "") if before is not None else None
            new_value = row.get(field, "")
            if old_value != new_value:
                changes[field] = {
                    "before": redacted_value(field, old_value),
                    "after": redacted_value(field, new_value),
                }
        if changes:
            deltas.append(
                {
                    "setup_ref_code": reference,
                    "operation": "create" if before is None else "update",
                    "changes": changes,
                }
            )
    return deltas


def structured_text(text: str) -> str:
    """Ignore leading BOMs and whitespace for structured-value inspection."""
    return re.sub(r"^[\s\ufeff]+", "", text)


def sensitive_field(field: str) -> bool:
    local = field.rsplit("}", 1)[-1].rsplit(":", 1)[-1].casefold()
    return bool(SENSITIVE_FIELD.search(field)) or local in {"user", "psword"}


def credential_value_present(value: Any) -> bool:
    if isinstance(value, str):
        return bool(value.strip())
    return value not in (None, [], {})


def validate_named_credentials(pairs: list[tuple[str, Any]]) -> None:
    """Inspect named parameters before JSON duplicates or CSV roles hide them."""
    values: dict[str, list[Any]] = {}
    for key, value in pairs:
        normalized = re.sub(r"[^a-z0-9]", "", key.casefold())
        values.setdefault(normalized, []).append(value)
    for key, labels in values.items():
        suffix = "name" if key.endswith("name") else "key" if key.endswith("key") else None
        if suffix is None or not any(isinstance(label, str) and sensitive_field(label.strip()) for label in labels):
            continue
        prefix = key[:-len(suffix)]
        for value_key in {"value", "values", prefix + "value", prefix + "values"}:
            if any(credential_value_present(value) for value in values.get(value_key, [])):
                raise PackageBuilderError("Credential-like content remains in the generated package.")


def consume_inspection_budget(text: str, budget: list[int]) -> None:
    budget[0] -= len(text)
    if budget[0] < 0:
        raise PackageBuilderError("Package content exceeds the credential inspection budget.")


def validate_plain_credentials(text: str) -> None:
    """Check literal header/assignment values, including quoted field names."""
    if URI_USERINFO.search(text):
        raise PackageBuilderError("Credential-like content remains in the generated package.")
    for match in CREDENTIAL_ASSIGNMENT.finditer(text):
        if not sensitive_field(match.group("field")):
            continue
        end = text.find("\n", match.end())
        value = text[match.end():len(text) if end < 0 else end].strip()
        if not value:
            if end >= 0:
                start = end + 1
                next_end = text.find("\n", start)
                continuation = text[start:len(text) if next_end < 0 else next_end]
                if continuation[:1].isspace() and continuation.strip():
                    raise PackageBuilderError("Credential-like content remains in the generated package.")
            continue
        if len(value) >= 2 and value[0] in {"'", '"'} and value[-1] == value[0]:
            if not value[1:-1].strip():
                continue
        raise PackageBuilderError("Credential-like content remains in the generated package.")


def validate_json_nesting(text: str) -> None:
    """Bound retained JSON container depth before decoding allocates objects."""
    depth = 0
    quoted = escaped = False
    for character in text:
        if quoted:
            if escaped:
                escaped = False
            elif character == "\\":
                escaped = True
            elif character == '"':
                quoted = False
        elif character == '"':
            quoted = True
        elif character in "{[":
            depth += 1
            if depth > MAX_VALIDATION_DEPTH:
                raise PackageBuilderError("Package content has unreviewable JSON nesting.")
        elif character in "}]":
            depth -= 1


def validate_xml_credentials(
    text: str, name: str, *, required: bool = False, _depth: int = 0,
    _budget: list[int] | None = None,
) -> None:
    """Inspect XML values without building a tree or resolving DTDs/entities."""
    if not required and not structured_text(text).startswith("<"):
        return
    sensitive: list[bool] = []
    text_frames: list[list[str]] = []
    owns_text: list[bool] = []
    child_counts: list[int] = []
    budget = _budget if _budget is not None else [MAX_INSPECTION_FACTOR * max(1, len(text))]

    def start_element(tag: str, attributes: dict[str, str]) -> None:
        if len(text_frames) >= MAX_VALIDATION_DEPTH:
            raise PackageBuilderError("Package content has unreviewable structured nesting.")
        labels = {
            attribute for attribute, value in attributes.items()
            if attribute.rsplit("}", 1)[-1].casefold() in {"name", "key"}
            and sensitive_field(value)
        }
        inside_sensitive = (
            bool(sensitive and sensitive[-1])
            or sensitive_field(tag.rsplit("}", 1)[-1]) or bool(labels)
        )
        if any(
            value.strip() and (
                sensitive_field(attribute.rsplit("}", 1)[-1])
                or (inside_sensitive and attribute not in labels)
            )
            for attribute, value in attributes.items()
        ):
            raise PackageBuilderError("Credential-like content remains in the generated package.")
        for value in attributes.values():
            validate_text_credentials(value, name, _depth=_depth + 1, _budget=budget)
        if child_counts:
            child_counts[-1] += 1
        sensitive.append(inside_sensitive)
        text_frames.append([])
        owns_text.append(False)
        child_counts.append(0)

    def character_data(value: str) -> None:
        # Expat decodes character references and delivers CDATA through this
        # same callback, including text inside descendants of sensitive tags.
        if sensitive and sensitive[-1] and value.strip():
            raise PackageBuilderError("Credential-like content remains in the generated package.")
        if text_frames:
            text_frames[-1].append(value)
            owns_text[-1] = owns_text[-1] or bool(value.strip())

    def end_element(_tag: str) -> None:
        # Include descendant text when markup splits a structured value. Pure
        # wrapper elements reuse already checked child text without reparsing it.
        parts = text_frames.pop()
        value = parts[0] if len(parts) == 1 else "".join(parts)
        own, children = owns_text.pop(), child_counts.pop()
        if own:
            validate_text_credentials(value, name, _depth=_depth + 1, _budget=budget)
        elif children > 1:
            consume_inspection_budget(value, budget)
            validate_plain_credentials(value)
        sensitive.pop()
        if text_frames:
            text_frames[-1].append(value)

    def reject_doctype(*_args: object) -> None:
        raise PackageBuilderError("XML DTD/entity declarations are forbidden in package content.")

    def instruction(target: str, value: str) -> None:
        if sensitive_field(target) and value.strip():
            raise PackageBuilderError("Credential-like content remains in the generated package.")
        validate_text_credentials(value, name, _depth=_depth + 1, _budget=budget)

    parser = expat.ParserCreate(namespace_separator="}")
    parser.SetParamEntityParsing(expat.XML_PARAM_ENTITY_PARSING_NEVER)
    parser.StartElementHandler = start_element
    parser.EndElementHandler = end_element
    parser.CharacterDataHandler = character_data
    parser.CommentHandler = lambda value: validate_text_credentials(value, name, _depth=_depth + 1, _budget=budget)
    parser.ProcessingInstructionHandler = instruction
    parser.StartNamespaceDeclHandler = lambda _prefix, uri: validate_text_credentials(uri or "", name, _depth=_depth + 1, _budget=budget)
    parser.StartDoctypeDeclHandler = reject_doctype
    try:
        parser.Parse(text, True)
    except expat.ExpatError:
        # Do not include parser context, which can contain sensitive input.
        raise PackageBuilderError("Package content is not valid XML.") from None


def validate_text_credentials(
    text: str, name: str, *, required_format: str | None = None, _depth: int = 0,
    _budget: list[int] | None = None,
) -> None:
    """Apply the same checks to package content and preview-only values."""
    if _depth > MAX_VALIDATION_DEPTH:
        raise PackageBuilderError("Package content has unreviewable structured nesting.")
    budget = _budget if _budget is not None else [MAX_INSPECTION_FACTOR * max(1, len(text))]
    consume_inspection_budget(text, budget)
    normalized = structured_text(text)
    if required_format == "xml" or normalized.startswith("<"):
        validate_xml_credentials(text, name, required=True, _depth=_depth, _budget=budget)
        return
    if required_format == "json" or normalized.startswith(("{", "[", '"')):
        validate_json_nesting(normalized)
        def check_strings(value: Any) -> None:
            pending = [value]
            while pending:
                item = pending.pop()
                if isinstance(item, list):
                    pending.extend(item)
                elif isinstance(item, str):
                    validate_text_credentials(item, name, _depth=_depth + 1, _budget=budget)
                # Objects are checked by the pairs hook before duplicate keys
                # are collapsed; avoid repeatedly walking their descendants.

        def credential_free_object(pairs):
            # Inspect every occurrence before duplicate JSON keys can hide a value.
            validate_named_credentials(pairs)
            if any(sensitive_field(key) and credential_value_present(value)
                   for key, value in pairs):
                raise PackageBuilderError("Credential-like content remains in the generated package.")
            for key, value in pairs:
                validate_text_credentials(key, name, _depth=_depth + 1, _budget=budget)
                check_strings(value)
            return dict(pairs)

        try:
            payload = json.loads(normalized, object_pairs_hook=credential_free_object)
        except json.JSONDecodeError:
            if required_format == "json" or normalized.startswith(("{", "[")) or not CREDENTIAL_ASSIGNMENT.match(normalized):
                raise PackageBuilderError("Package content is not valid JSON.") from None
        except RecursionError:
            raise PackageBuilderError("Package content has unreviewable JSON nesting.") from None
        else:
            check_strings(payload)
            return
    # Mixed prose/markup is not a supported structured value. Reject it instead
    # of silently treating encoded credential fragments as ordinary text.
    if XML_MARKUP.search(text) or JSON_MARKUP.search(text):
        raise PackageBuilderError("Mixed structured package content is not reviewable.")
    validate_plain_credentials(text)


def member_preview(name: str, content: bytes, generated: bool) -> dict[str, Any]:
    """Disclose every output member, including unchanged baseline content."""
    validate_plain_credentials(name)
    directory = name.endswith("/")
    suffix = "" if directory else Path(name).suffix.lower()
    if directory and content:
        raise PackageBuilderError("Package directory members must be empty.")
    if not directory and suffix not in RETAINED_FORMATS:
        raise PackageBuilderError(
            "Package member format is not reviewable text; use CSV, JSON, XML/RELS or TXT."
        )
    try:
        encoding = "utf-16" if content.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        text = content.decode(encoding)
    except UnicodeError as exc:
        raise PackageBuilderError(
            f"Package member {name!r} is not reviewable text; use a task-scoped text export."
        ) from exc
    if "\x00" in text:
        raise PackageBuilderError(f"Package member {name!r} contains non-text content.")
    if PLACEHOLDER_URL in text:
        raise PackageBuilderError("The generated package still contains the portable endpoint sentinel.")
    entry: dict[str, Any] = {
        "member": name,
        "source": "generated" if generated else "retained_baseline",
        "bytes": len(content),
        "sha256": hashlib.sha256(content).hexdigest(),
    }
    if suffix == ".csv":
        fields, rows = csv_read(content, name)
        if any(
            sensitive_field(field) and credential_value_present(row[field])
            for row in rows
            for field in fields
        ):
            raise PackageBuilderError("Credential-like content remains in the generated package.")
        for field in fields:
            validate_text_credentials(field, name)
        for row in rows:
            validate_named_credentials(list(row.items()))
            for value in row.values():
                validate_text_credentials(value, name)
        entry.update(
            {"format": "csv", "columns": fields, "row_count": len(rows), "rows": rows}
        )
    else:
        required = "xml" if suffix in {".xml", ".rels"} else "json" if suffix == ".json" else None
        validate_text_credentials(text, name, required_format=required)
        entry.update({"format": "text", "content": text})
    return entry


def write_preview(path: Path, preview: dict[str, Any]) -> None:
    """Enforce Core's file budget while serializing the complete approval."""
    size = 0
    limits = processing.current_limits()
    encoder = json.JSONEncoder(indent=2, sort_keys=True)
    with path.open("w", encoding="utf-8") as stream:
        for chunk in encoder.iterencode(preview):
            size += len(chunk.encode("utf-8"))
            limits.check("file.maxBytes", size, "FACPQ approval preview")
            stream.write(chunk)
        limits.check("file.maxBytes", size + 1, "FACPQ approval preview")
        stream.write("\n")


def _build_package(value: argparse.Namespace) -> dict[str, Any]:
    source_digests: dict[Path, str] = {}
    manifest_path, manifest = load_json_object(value.manifest, "Metadata manifest", source_digests=source_digests)
    contract_path, contract = load_json_object(value.action_contract, "Action contract", source_digests=source_digests)
    params = validate_manifest(manifest, value.fusion_environment)
    urls = validate_action_contract(contract, contract_path, manifest_path, params)
    endpoint_evidence = load_existing_endpoints(
        value.existing_endpoints_file, params["faHostUrl"]
    )

    baseline_path = Path(value.baseline_zip).expanduser().resolve()
    if not baseline_path.is_file():
        raise PackageBuilderError("Baseline ZIP does not exist.")
    package_path = project_path(value.output_zip, value.overwrite_output)
    preview_path = project_path(value.preview_output, value.overwrite_output)
    if package_path == preview_path:
        raise PackageBuilderError("Package and preview outputs must be different files.")
    baseline_content = processing.read_source(baseline_path)

    package_temp = None
    preview_temp = None
    try:
        package_temp = temporary_output(package_path)
        preview_temp = temporary_output(preview_path)
        replacements: dict[str, bytes] = {}
        with processing.GuardedZip(baseline_content, "FACPQ baseline ZIP") as baseline:
            infos = baseline.infolist()
            validate_baseline_members(infos)
            names = [member.filename for member in infos]
            required_files = (CONFIG, DETAILS, REVENUE, OBJECT_MAP, ATTRIBUTE_MAP)
            missing_files = [name for name in required_files if name not in names]
            if missing_files:
                raise PackageBuilderError(
                    "Baseline ZIP is missing: " + ", ".join(missing_files) + "."
                )
            for member in infos:
                if member.file_size > MAX_COMPRESSION_RATIO * max(1, member.compress_size):
                    raise PackageBuilderError("FACPQ ZIP member exceeds compression ratio limit.")
            members = {member.filename: baseline.read(member) for member in infos}
            fields, rows = csv_read(members[CONFIG], CONFIG)
            required_fields = {
                "SetupRefCode",
                "ActiveFlag",
                "DefaultFlag",
                "Name",
                "Description",
                "EndPointUrl",
                "DocumentName",
                "ProcessName",
                "RestFrameworkVersion",
                "RevnReconcileOption",
            }
            missing_fields = sorted(required_fields - set(fields))
            if missing_fields:
                raise PackageBuilderError(
                    f"{CONFIG} is missing columns: " + ", ".join(missing_fields) + "."
                )
            before_rows = [dict(row) for row in rows]
            target_rows = [
                row for row in rows if row.get("SetupRefCode") == value.setup_ref_code
            ]
            created = False
            if not target_rows and value.create_if_missing:
                target = {field: "" for field in fields}
                target.update(
                    {
                        "SetupRefCode": value.setup_ref_code,
                        "OptInRevnSync": "N",
                        "RelatedObjectTypeCd": "SalesOrdersSetupRef",
                    }
                )
                rows.append(target)
                target_rows = [target]
                created = True
            if len(target_rows) != 1:
                raise PackageBuilderError(
                    f"Expected exactly one selected integration row; found {len(target_rows)}."
                )
            target = target_rows[0]
            deactivated: list[str] = []
            if value.deactivate_existing:
                for row in rows:
                    if row is target:
                        continue
                    reference = row.get("SetupRefCode", "")
                    if row.get("ActiveFlag") == "Y":
                        row["ActiveFlag"] = "N"
                        deactivated.append(reference)
                    if row.get("DefaultFlag") == "Y":
                        row["DefaultFlag"] = "N"

            endpoint_evidence_used: list[str] = []
            for row in rows:
                if row is target or row.get("EndPointUrl") != PLACEHOLDER_URL:
                    continue
                reference = row.get("SetupRefCode", "")
                resolved_endpoint = endpoint_evidence.get(reference)
                if not resolved_endpoint:
                    raise PackageBuilderError(
                        "A baseline row contains the portable endpoint sentinel; "
                        "provide exact same-target evidence through --existing-endpoints-file."
                    )
                row["EndPointUrl"] = resolved_endpoint
                endpoint_evidence_used.append(reference)

            target.update(
                {
                    "ActiveFlag": value.active,
                    "DefaultFlag": value.default,
                    "Name": value.name,
                    "Description": value.description,
                    "EndPointUrl": params["facpqEndpointUrl"],
                    "DocumentName": params["documentName"],
                    "ProcessName": params["processName"],
                    "RestFrameworkVersion": params["restFrameworkVersion"],
                    "RevnReconcileOption": value.reconciliation_option,
                }
            )
            replacements[CONFIG] = csv_write(fields, rows)

            detail_fields, detail_rows = csv_read(members[DETAILS], DETAILS)
            replaced = sum(
                row.get(REFERENCE) == value.setup_ref_code
                and row.get("ProcessParameterName") in ACTIONS
                for row in detail_rows
            )
            detail_rows = [
                row for row in detail_rows if row.get(REFERENCE) != value.setup_ref_code
            ]
            detail_rows.extend(
                {
                    REFERENCE: value.setup_ref_code,
                    "ProcessParameterName": key,
                    "ProcessParameterValue": urls[url_key],
                }
                for key, url_key in ACTIONS.items()
            )
            replacements[DETAILS] = csv_write(detail_fields, detail_rows)

            revenue_fields, revenue_rows = csv_read(members[REVENUE], REVENUE)
            if value.revenue_policy == "unrestricted":
                revenue_rows = [
                    row
                    for row in revenue_rows
                    if row.get(REFERENCE) != value.setup_ref_code
                ]
            replacements[REVENUE] = csv_write(revenue_fields, revenue_rows)
            if value.mapping_policy == "leave-empty":
                for filename in (OBJECT_MAP, ATTRIBUTE_MAP):
                    map_fields, map_rows = csv_read(members[filename], filename)
                    replacements[filename] = csv_write(
                        map_fields,
                        [
                            row
                            for row in map_rows
                            if row.get(REFERENCE) != value.setup_ref_code
                        ],
                    )
        package_members = {
            name: replacements[name] if name in replacements else members[name]
            for name in names
        }
        limits = processing.current_limits()
        limits.check(
            "zip.maxTotalExpandedBytes",
            sum(map(len, package_members.values())),
            "FACPQ output ZIP",
        )
        inventory = []
        for name, content in package_members.items():
            limits.check("file.maxBytes", len(content), f"FACPQ output ZIP:{name}")
            inventory.append(member_preview(name, content, name in replacements))
        by_name = {entry["member"]: entry for entry in inventory}
        object_rows = sum(
            row.get(REFERENCE) == value.setup_ref_code
            for row in by_name[OBJECT_MAP]["rows"]
        )
        attribute_rows = sum(
            row.get(REFERENCE) == value.setup_ref_code
            for row in by_name[ATTRIBUTE_MAP]["rows"]
        )
        with zipfile.ZipFile(package_temp, "w", compression=zipfile.ZIP_DEFLATED) as output:
            for name, content in package_members.items():
                output.writestr(name, content)
        limits.check("file.maxBytes", package_temp.stat().st_size, "FACPQ output ZIP")
        limits.check("zip.maxCompressedBytes", package_temp.stat().st_size, "FACPQ output ZIP")

        digest = sha256_file(package_temp)
        preview = {
            "status": "ready_for_approval",
            "environment": params["faHostUrl"],
            "task_code": "ORA_ZCA_OSC_CPQ_INTEGRATION",
            "setup_ref_code": value.setup_ref_code,
            "name": value.name,
            "description": value.description,
            "facpq_endpoint": params["facpqEndpointUrl"],
            "process_name": target["ProcessName"],
            "document_name": target["DocumentName"],
            "rest_framework_version": target["RestFrameworkVersion"],
            "active": value.active == "Y",
            "default": value.default == "Y",
            "revenue_policy": value.revenue_policy,
            "reconciliation_option": value.reconciliation_option,
            "mapping_policy": value.mapping_policy,
            "object_mapping_rows": object_rows,
            "attribute_mapping_rows": attribute_rows,
            "instance_created": created,
            "deactivate_existing": value.deactivate_existing,
            "deactivated_existing_integration_ref_codes": deactivated,
            "existing_endpoint_evidence_used": sorted(endpoint_evidence_used),
            "configuration_row_deltas": config_deltas(fields, before_rows, rows),
            "existing_action_rows_replaced": replaced,
            "action_rows_written": len(ACTIONS),
            "action_parameter_names": list(ACTIONS),
            "action_urls": urls,
            "approval_scope": "entire_package",
            "package_contents": inventory,
            "credentials_present": False,
            "package_path": str(package_path),
            "package_sha256": digest,
            "source_sha256": {
                "baseline_zip": hashlib.sha256(baseline_content).hexdigest(),
                "metadata_manifest": source_digests[manifest_path],
                "action_contract": source_digests[contract_path],
            },
            "overwrite_approved": value.overwrite_output,
            "approval_required": True,
        }
        write_preview(preview_temp, preview)
        publish_output(package_temp, package_path, value.overwrite_output)
        publish_output(preview_temp, preview_path, value.overwrite_output)
        return preview
    finally:
        for temporary in (package_temp, preview_temp):
            if temporary is None:
                continue
            try:
                project_path(str(temporary), overwrite=True)
            except PackageBuilderError:
                # A redirected parent must not turn cleanup into an external deletion.
                continue
            temporary.unlink(missing_ok=True)


def safe_processing_message(error: Exception) -> str:
    """Keep useful limit names without copying untrusted dependency context."""
    try:
        keys = {key for key, _value in processing.current_limits().values}
    except (processing.Error, OSError, ValueError):
        keys = set()
    detail = getattr(error, "response", None)
    key = detail.get("property") if isinstance(detail, dict) else None
    if key not in keys:
        key = next((name for name in sorted(keys) if name in str(error)), None)
    return "FACPQ local processing rejected the input." + (f" Check {key}." if key else " Check the input and processing configuration.")


@processing.scoped
def build_package(value: argparse.Namespace) -> dict[str, Any]:
    try:
        return _build_package(value)
    except processing.Error as exc:
        stage = "process-timeout" if getattr(exc, "stage", None) == "process-timeout" else "file-validation"
        raise processing.Error(stage, safe_processing_message(exc)) from None


def main(argv: list[str] | None = None) -> int:
    try:
        preview = build_package(parse_args(argv))
        print(json.dumps(preview, indent=2, sort_keys=True))
        return 0
    except (PackageBuilderError, OSError, UnicodeError, zipfile.BadZipFile, processing.Error) as exc:
        print(
            json.dumps(
                {
                    "status": "failed",
                    "failure_class": (
                        "process_timeout"
                        if getattr(exc, "stage", None) == "process-timeout"
                        else "input_validation"
                    ),
                    "message": (safe_processing_message(exc) if isinstance(exc, processing.Error)
                                else str(exc) if isinstance(exc, PackageBuilderError)
                                else "FACPQ package preparation could not read, validate or persist the selected artifacts."),
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
