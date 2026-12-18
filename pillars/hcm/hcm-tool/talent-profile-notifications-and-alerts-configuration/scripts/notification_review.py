#!/usr/bin/env python3
"""Offline Talent Notifications review, selection validation, and ZIP preparation.

No authentication, network access, upload, or import is implemented here.
The caller owns shared export validation, business scope, and user consent.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import stat
import sys
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET

TASK = "HRT_MANAGE_TALENT_NOTIFICATIONS"
MEMBER = "HRT_NOTIF_SETUP.csv"
METADATA = "ASM_SETUP_CSV_METADATA.xml"
FIELDS = ["NotifName", "ViewInstanceName", "GroupingKey", "Description",
          "NotifEnabled", "NotifLabel", "ProductCode", "NotifId"]
COLUMNS = ["Selection ID", "Notification", "Recipient", "Event",
           "Current Enabled", "Selected", "Requested Enabled"]
LIVE_MODES = {"inspect_current_settings", "implementation"}


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def enabled(value: str) -> str:
    values = {"yes": "Y", "y": "Y", "true": "Y", "enabled": "Y", "on": "Y",
              "no": "N", "n": "N", "false": "N", "disabled": "N", "off": "N"}
    if not isinstance(value, str) or value.strip().casefold() not in values:
        raise ValueError("Supply an explicit enabled state (Yes or No).")
    return values[value.strip().casefold()]


def label(value: str) -> str:
    return {"Y": "Yes", "N": "No", "": ""}[value]


def sheet_text(value: str) -> str:
    """Protect review-only spreadsheet cells; source export bytes stay untouched."""
    return "'" + value if value.lstrip().startswith(("=", "+", "-", "@")) else value


def read_export(path: Path, environment: str, expected_sha256: str) -> dict:
    origin = urlsplit(environment)
    if (origin.scheme != "https" or not origin.hostname or origin.username
            or origin.password or origin.query or origin.fragment
            or origin.path not in ("", "/")):
        raise ValueError("Use the configured HTTPS environment origin.")
    if path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Notification export exceeds the supported size.")
    data = path.read_bytes()
    if digest(data) != expected_sha256:
        raise ValueError("Export fingerprint changed; refresh the review.")
    with zipfile.ZipFile(io.BytesIO(data)) as archive:
        names = archive.namelist()
        if (len(names) > 256 or sum(info.file_size for info in archive.infolist()) > 20 * 1024 * 1024
                or any(info.flag_bits & 1 or stat.S_ISLNK(info.external_attr >> 16) for info in archive.infolist())):
            raise ValueError("Notification export is encrypted, linked or exceeds the supported size.")
        if len(names) != len(set(names)) or archive.testzip() is not None:
            raise ValueError("Invalid or duplicate ZIP members.")
        for name in names:
            if PurePosixPath(name).is_absolute() or ".." in PurePosixPath(name).parts or "\\" in name:
                raise ValueError("Unsafe ZIP member.")
        if MEMBER not in names or METADATA not in names:
            raise ValueError("Required FSM members missing.")
        metadata_bytes = archive.read(METADATA)
        if b"<!DOCTYPE" in metadata_bytes.upper() or b"<!ENTITY" in metadata_bytes.upper():
            raise ValueError("Unsupported notification metadata XML declarations.")
        metadata = ET.fromstring(metadata_bytes)
        if (metadata.findtext(".//ObjectShortName") != TASK
                or metadata.findtext(".//ObjectType") != "TASK"
                or metadata.findtext(".//ProcessStatus") != "COMPLETED"
                or metadata.findtext(".//ProcessEnv") != origin.hostname.split(".")[0]):
            raise ValueError("Export task, environment, or completion evidence differs.")
        raw = archive.read(MEMBER)
        bom = b"\xef\xbb\xbf" if raw.startswith(b"\xef\xbb\xbf") else b""
        text = raw[len(bom):].decode("utf-8")
        physical = io.StringIO(text, newline="").readlines()
        reader = csv.reader(io.StringIO(text, newline=""), strict=True)
        records, raw_records, previous = [], [], 0
        for record in reader:
            records.append(record)
            raw_records.append("".join(physical[previous:reader.line_num]).encode("utf-8"))
            previous = reader.line_num
        fields = records[0] if records else []
        if (not fields or len(set(fields)) != len(fields) or any(not field for field in fields)
                or not set(FIELDS).issubset(fields) or any(len(row) != len(fields) for row in records)):
            raise ValueError("Export requires unique headers, the notification identity/state fields, and consistent row widths.")
        rows = [dict(zip(fields, row)) for row in records[1:]]
        members = {name: archive.read(name) for name in names}
        return {"fields": fields, "rows": rows, "raw_rows": raw_records[1:], "header": bom + raw_records[0],
                "members": members, "infos": archive.infolist(), "comment": archive.comment}


def create_review(export: dict, context: dict, scope: list[dict] | None = None) -> dict:
    """Scope is caller-resolved evidence, not a keyword classifier or ranking."""
    mode = context.get("request_mode")
    if mode not in LIVE_MODES:
        raise ValueError("Only explicit live inspection or implementation can create a review.")
    requested = context.get("requested_enabled", "")
    if mode == "inspect_current_settings" and requested:
        raise ValueError("Inspection does not set a requested state.")
    proposed = enabled(requested) if requested else ""
    rows = export["rows"]
    counts = {key: Counter(row[key] for row in rows if row[key]) for key in ("NotifId", "NotifName")}
    eligible = [row for row in rows if row["ProductCode"] == "HRT"]
    decisions = {}
    if scope is not None:
        if not isinstance(scope, list) or not all(isinstance(item, dict) for item in scope):
            raise ValueError("Scope must be an array of row decisions.")
        if not context.get("scope_intent", "").strip():
            raise ValueError("A scoped review requires the user's scope intent.")
        for item in scope:
            if (item.get("identifier_field") not in ("NotifId", "NotifName")
                    or not isinstance(item.get("identifier"), str)
                    or not isinstance(item.get("reason"), str)):
                raise ValueError("Scope needs a provider identity and an evidence reason.")
            key = (item.get("identifier_field"), item.get("identifier"))
            if key in decisions or type(item.get("include")) is not bool or not item.get("reason", "").strip():
                raise ValueError("Scope needs unique identities, include decisions, and evidence reasons.")
            decisions[key] = item
    inventory, excluded, seen = [], [], set()
    for row in eligible:
        key = "NotifId" if row["NotifId"].strip() else "NotifName"
        if not row[key].strip() or counts[key][row[key]] != 1 or row["NotifEnabled"] not in ("Y", "N"):
            raise ValueError("Eligible provider identity is blank/duplicated or enabled state is invalid.")
        identity = (key, row[key])
        if scope is not None and identity not in decisions:
            raise ValueError("Scope must account for every eligible row; matches cannot be silently omitted.")
        seen.add(identity)
        decision = decisions.get(identity, {})
        if decision.get("include") is False:
            excluded.append(decision)
            continue
        reference = [str(len(inventory) + 1), row["NotifLabel"],
                     decision.get("recipient", "Not specified; see event"),
                     decision.get("event", row["Description"]), label(row["NotifEnabled"])]
        if not all(isinstance(value, str) for value in reference):
            raise ValueError("Review descriptions must be text.")
        inventory.append({"reference": [sheet_text(value) for value in reference],
                          "identifier_field": key, "identifier": row[key],
                          "provider_key_status": "confirmed_notifid" if key == "NotifId" else "provisional_notifname",
                          "current_enabled": row["NotifEnabled"], "requested_enabled": proposed})
    if scope is not None and set(decisions) != seen:
        raise ValueError("Scope includes unknown or out-of-scope identities.")
    return {"version": 1, "request_mode": mode, "environment": context["environment"],
            "export_sha256": context["export_sha256"], "scope_intent": context.get("scope_intent", "All eligible Profile Management notifications"),
            "eligible_count": len(eligible), "excluded": excluded, "inventory": inventory}


def serialize_review(review: dict) -> bytes:
    return (json.dumps(review, indent=2, ensure_ascii=False) + "\n").encode()


def review_csv(review: dict) -> str:
    result = io.StringIO(newline="")
    writer = csv.writer(result, lineterminator="\n")
    writer.writerow(COLUMNS)
    for item in review["inventory"]:
        writer.writerow(item["reference"] + ["", label(item["requested_enabled"])])
    return result.getvalue()


def markdown(review: dict) -> str:
    def cell(value: str) -> str:
        return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("|", "\\|").replace("\r", "").replace("\n", "<br>")
    lines = [f"{len(review['inventory'])} Profile Management notifications match this scope.", "",
             "| # | Notification | Recipient | Event | Current enabled |",
             "|---:|---|---|---|---|"]
    lines += ["| " + " | ".join(cell(value) for value in item["reference"]) + " |" for item in review["inventory"]]
    lines += ["", "Choose rows in chat or set Selected to Yes in notification-selection.csv; either is sufficient."]
    if review["request_mode"] == "inspect_current_settings":
        lines[-1] = "This is a current-settings review. An explicit change request is needed before implementation."
    return "\n".join(lines) + "\n"


def normalize_rows(review: dict, choices: list[dict]) -> dict:
    if review["request_mode"] != "implementation":
        raise ValueError("Inspection cannot select changes or prepare an import; request implementation first.")
    if not isinstance(choices, list) or not all(isinstance(choice, dict) for choice in choices):
        raise ValueError("Selections must be an array of row choices.")
    inventory = {item["reference"][0]: item for item in review["inventory"]}
    selected, seen = [], set()
    for choice in choices:
        if ("selection_id" not in choice
                or set(choice) - {"selection_id", "selected", "requested_enabled"}):
            raise ValueError("A row choice requires a selection ID and only selection/state fields.")
        row_id = str(choice["selection_id"])
        if row_id not in inventory or row_id in seen:
            raise ValueError("Unknown or duplicate selection ID.")
        seen.add(row_id)
        if type(choice.get("selected")) is not bool:
            raise ValueError("Selection must be Yes or No.")
        if not choice["selected"]:
            continue
        item = inventory[row_id]
        desired = enabled(choice.get("requested_enabled", ""))
        selected.append({"selection_id": row_id, "identifier_field": item["identifier_field"],
                         "identifier": item["identifier"], "current_enabled": item["current_enabled"],
                         "requested_enabled": desired, "changed": desired != item["current_enabled"]})
    selected.sort(key=lambda row: int(row["selection_id"]))
    changed = sum(row["changed"] for row in selected)
    return {"status": "no_selection" if not selected else ("selection_confirmed" if changed else "exact_match_no_change"),
            "environment": review["environment"], "export_sha256": review["export_sha256"],
            "selected": selected, "changed_count": changed, "import_approved": False}


def read_selection_csv(review: dict, text: str) -> dict:
    reader = csv.reader(io.StringIO(text, newline=""), strict=True)
    if next(reader, None) != COLUMNS:
        raise ValueError("Selection CSV columns differ from the review.")
    inventory = {item["reference"][0]: item for item in review["inventory"]}
    choices = []
    for row in reader:
        if len(row) != len(COLUMNS) or row[0] not in inventory:
            raise ValueError("Malformed selection row or unknown selection ID.")
        if row[:5] != inventory[row[0]]["reference"]:
            raise ValueError("Reference fields changed; edit only Selected and Requested Enabled.")
        select = row[5].strip().casefold()
        if select not in ("", "yes", "no"):
            raise ValueError("Selected accepts Yes, No, or blank only.")
        choices.append({"selection_id": row[0], "selected": select == "yes", "requested_enabled": row[6]})
    return normalize_rows(review, choices)


def read_chat_selection(review: dict, answer: dict, pending_question: dict | None = None) -> dict:
    """Caller resolves event groups contextually to displayed choices before calling.

    pending_question is the persisted question actually shown, never synthesized
    to turn an ambiguous yes into approval. This function never approves import.
    """
    if not isinstance(answer, dict):
        raise ValueError("Chat selection must be an object with choices or one reply.")
    if "rows" in answer:
        if set(answer) != {"rows"}:
            raise ValueError("Do not combine per-row choices with different selection instructions.")
        return normalize_rows(review, answer["rows"])
    if "reply" in answer:
        if set(answer) != {"reply"} or not isinstance(answer["reply"], str):
            raise ValueError("Do not combine a Yes/No reply with different selection instructions.")
        reply = answer["reply"].strip().casefold()
        if (reply not in ("yes", "no") or not isinstance(pending_question, dict)
                or pending_question.get("kind") != "single_proposal"):
            raise ValueError("Clarify which rows: this reply does not identify a single proposal.")
        if pending_question.get("review_sha256") != digest(serialize_review(review)):
            raise ValueError("The recorded proposal belongs to a different review; clarify the current choices.")
        if not pending_question.get("choices") or not pending_question.get("requested_enabled"):
            raise ValueError("The recorded proposal lacks exact rows or requested state.")
        answer = {"choices": pending_question["choices"] if reply == "yes" else [],
                  "requested_enabled": pending_question["requested_enabled"]}
    if set(answer) - {"choices", "requested_enabled"}:
        raise ValueError("Unknown chat selection fields; clarify the intended choices.")
    tokens = answer.get("choices")
    if tokens == "all listed notifications":
        tokens = [item["reference"][0] for item in review["inventory"]]
    if not isinstance(tokens, list):
        raise ValueError("Supply row numbers, exact displayed names, or all listed notifications.")
    choices = []
    for token in tokens:
        if type(token) not in (str, int):
            raise ValueError("Chat choices must be row numbers or exact displayed names.")
        matches = [item for item in review["inventory"] if str(token) in (item["reference"][0], item["reference"][1])]
        if len(matches) != 1:
            raise ValueError("Chat target is missing or ambiguous; clarify using row numbers.")
        item = matches[0]
        choices.append({"selection_id": item["reference"][0], "selected": True,
                        "requested_enabled": answer.get("requested_enabled", item["requested_enabled"])})
    return normalize_rows(review, choices)


def reconcile(first: dict, second: dict) -> dict:
    if first != second:
        raise ValueError("Chat and CSV selections conflict; clarify or record an explicit replacement.")
    return first


def verify_review(review: dict, export: dict, environment: str, export_sha256: str) -> None:
    if review.get("version") != 1 or review["environment"] != environment or review["export_sha256"] != export_sha256:
        raise ValueError("Review environment or export binding changed.")
    for item in review["inventory"]:
        key = item["identifier_field"]
        if key not in ("NotifId", "NotifName"):
            raise ValueError("Unknown provider key field.")
        matches = [row for row in export["rows"] if row[key] == item["identifier"]]
        if len(matches) != 1 or matches[0]["ProductCode"] != "HRT" or matches[0]["NotifEnabled"] != item["current_enabled"]:
            raise ValueError("Provider identity, scope, or current state differs from the review.")


def replace_enabled(raw: bytes, desired: str, *, fields: list[str] | None = None) -> bytes:
    # Find delimiters outside quoted fields, retaining all other serialized bytes.
    boundaries, quoted, index = [-1], False, 0
    while index < len(raw):
        if raw[index:index + 1] == b'"':
            if quoted and raw[index:index + 2] == b'""':
                index += 2
                continue
            quoted = not quoted
        elif raw[index:index + 1] == b"," and not quoted:
            boundaries.append(index)
        index += 1
    fields = FIELDS if fields is None else fields
    if quoted or len(boundaries) != len(fields) or fields.count("NotifEnabled") != 1 or desired not in ("Y", "N"):
        raise ValueError("Cannot preserve the raw export row.")
    enabled_index = fields.index("NotifEnabled")
    start = boundaries[enabled_index] + 1
    if enabled_index + 1 < len(boundaries):
        end = boundaries[enabled_index + 1]
    else:
        end = len(raw.rstrip(b"\r\n"))
    old = raw[start:end]
    if old not in (b"Y", b"N", b'"Y"', b'"N"'):
        raise ValueError("Cannot preserve the enabled token's serialization.")
    new = desired.encode() if old in (b"Y", b"N") else b'"' + desired.encode() + b'"'
    return raw[:start] + new + raw[end:]


def prepare_package(export: dict, review: dict, selection: dict) -> bytes | None:
    verify_review(review, export, selection["environment"], selection["export_sha256"])
    normalized = normalize_rows(review, [{"selection_id": row["selection_id"], "selected": True,
                                         "requested_enabled": row["requested_enabled"]} for row in selection["selected"]])
    if normalized != selection:
        raise ValueError("Normalized selection was modified; validate the choices again.")
    if not selection["changed_count"]:
        return None
    changes = {(row["identifier_field"], row["identifier"]): row["requested_enabled"]
               for row in selection["selected"] if row["changed"]}
    changed_rows = []
    for row, raw in zip(export["rows"], export["raw_rows"]):
        wanted = [value for (key, identity), value in changes.items() if row[key] == identity]
        if wanted:
            changed_rows.append(replace_enabled(raw, wanted[0], fields=export["fields"]))
    if len(changed_rows) != len(changes):
        raise ValueError("Changed provider identity did not resolve uniquely.")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.comment = export["comment"]
        for info in export["infos"]:
            data = export["members"][info.filename]
            if info.filename == MEMBER:
                data = export["header"] + b"".join(changed_rows)
            elif info.filename.lower().endswith(".csv"):
                # Unused required members remain present with the exact native header.
                bom = b"\xef\xbb\xbf" if data.startswith(b"\xef\xbb\xbf") else b""
                text = data[len(bom):].decode("utf-8")
                reader = csv.reader(io.StringIO(text, newline=""), strict=True)
                if next(reader, None) is None:
                    raise ValueError("Required CSV member has no header.")
                data = bom + "".join(io.StringIO(text, newline="").readlines()[:reader.line_num]).encode()
            archive.writestr(info, data)
    return buffer.getvalue()


def load_json(path: Path) -> dict | list:
    return json.loads(path.read_text(encoding="utf-8"))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("create-review", "read-selection", "prepare-package"):
        command = sub.add_parser(name)
        command.add_argument("--export", required=True, type=Path)
        command.add_argument("--context", required=True, type=Path,
                             help="Internal trusted context: environment, export_sha256, request_mode, optional requested_enabled/scope_intent")
        command.add_argument("--dry-run", action="store_true", help="Validate and report without writing files")
        if name == "create-review":
            command.add_argument("--scope", type=Path, help="Optional complete eligible-row scope decisions and business descriptions")
            command.add_argument("--output-dir", required=True, type=Path)
        else:
            command.add_argument("--review", required=True, type=Path)
            command.add_argument("--review-sha256", required=True, help="Digest saved in trusted run state when review was created")
            command.add_argument("--output", required=True, type=Path)
            if name == "read-selection":
                command.add_argument("--csv", type=Path)
                command.add_argument("--chat", type=Path)
                command.add_argument("--pending-question", type=Path)
            else:
                command.add_argument("--selection", required=True, type=Path)
    args = parser.parse_args()
    try:
        context = load_json(args.context)
        if not isinstance(context, dict):
            raise ValueError("Internal context must be a JSON object.")
        export = read_export(args.export, context["environment"], context["export_sha256"])
        outputs = {}
        if args.command == "create-review":
            review = create_review(export, context, load_json(args.scope) if args.scope else None)
            raw = serialize_review(review)
            outputs = {args.output_dir / "review-provenance.json": raw,
                       args.output_dir / "notification-selection.csv": review_csv(review).encode(),
                       args.output_dir / "notification-review.md": markdown(review).encode()}
            print(markdown(review))
            print("Internal review SHA-256:", digest(raw))
        else:
            raw = args.review.read_bytes()
            if digest(raw) != args.review_sha256:
                raise ValueError("Review provenance changed; regenerate and confirm selection again.")
            review = json.loads(raw)
            if review["request_mode"] != context["request_mode"]:
                raise ValueError("Request mode changed; create a new review for the explicit intent.")
            verify_review(review, export, context["environment"], context["export_sha256"])
            if args.command == "read-selection":
                results = []
                if args.csv:
                    results.append(read_selection_csv(review, args.csv.read_bytes().decode("utf-8-sig")))
                if args.chat:
                    results.append(read_chat_selection(review, load_json(args.chat), load_json(args.pending_question) if args.pending_question else None))
                if not results:
                    raise ValueError("Supply a CSV selection or normalized chat answer.")
                result = reconcile(*results) if len(results) == 2 else results[0]
                outputs[args.output] = (json.dumps(result, indent=2) + "\n").encode()
                print(result["status"] + f": {len(result['selected'])} selected, {result['changed_count']} changed; no import approved.")
            else:
                data = prepare_package(export, review, load_json(args.selection))
                if data is not None:
                    outputs[args.output] = data
                    print("Offline package ready for Data Loader validation; SHA-256:", digest(data))
                else:
                    print("No changed rows; no package created.")
        if not args.dry_run:
            # Never overwrite a review, source, or prior immutable package.
            if any(path.exists() for path in outputs):
                raise ValueError("Output already exists; choose a new versioned destination.")
            written = []
            try:
                for path, data in outputs.items():
                    path.parent.mkdir(parents=True, exist_ok=True)
                    with path.open("xb") as handle:
                        written.append(path)
                        handle.write(data)
            except OSError:
                for path in written:
                    path.unlink(missing_ok=True)
                raise
        return 0
    except (ValueError, KeyError, TypeError, OSError, csv.Error, zipfile.BadZipFile, ET.ParseError) as error:
        print(f"Review blocked: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
