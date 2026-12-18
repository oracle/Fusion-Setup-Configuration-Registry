"""Pure, ephemeral CAP contributor intake; NOT a Fusion attachment converter.

CSV uses one column named personNumber or email. Plain text accepts comma or
newline separated person numbers/emails without a header. No HTTP, person
lookup, role grant or persistence is performed here.
"""
from __future__ import annotations

import csv
import hashlib
import io
import re


def parse_csv(content: bytes, kind: str, *, max_bytes=1048576, max_rows=10000):
    if kind not in {"personNumber", "email"} or not isinstance(content, bytes):
        raise ValueError("Select the documented local personNumber or email CSV format")
    if type(max_bytes) is not int or not 1 <= max_bytes <= 1048576 or type(max_rows) is not int or not 1 <= max_rows <= 10000:
        raise ValueError("Invalid bounded intake budget")
    if len(content) > max_bytes:
        raise ValueError("Contributor input exceeds the local byte budget")
    try:
        decoded = content.decode("utf-8-sig")
        reader = csv.reader(io.StringIO(decoded, newline=""), strict=True)
        if next(reader, None) != [kind]:
            raise ValueError("Expected exactly the selected local header")
        identifiers, seen, invalid = [], set(), []
        raw_count = duplicates = 0
        for line, row in enumerate(reader, 2):
            raw_count += 1
            if raw_count > max_rows:
                raise ValueError("Contributor input exceeds the local row budget")
            value = row[0] if len(row) == 1 else ""
            # No trimming or case-folding that could change a product identity.
            valid = (re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}", value)
                     if kind == "personNumber" else
                     re.fullmatch(r"[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+@[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?\.[A-Za-z]{2,63}", value))
            if not valid or len(value) > 254:
                invalid.append(line)
            elif value in seen:
                duplicates += 1
            else:
                seen.add(value)
                identifiers.append(value)
    except (UnicodeError, csv.Error) as error:
        raise ValueError("Unreadable UTF-8 or malformed local CSV; supply a readable export") from error
    return {"format": "cap-local-contributors-v1", "kind": kind,
            "source_sha256": hashlib.sha256(content).hexdigest(),
            "raw_rows": raw_count, "syntax_valid_rows": raw_count - len(invalid),
            "duplicate_rows": duplicates, "unique_identifiers": len(identifiers),
            "invalid_rows": invalid, "identifiers": identifiers,
            "resolved_unique_people": None, "effective_contributors": None,
            "status": "invalid" if invalid else "empty" if not raw_count else "syntax_valid",
            "write_eligible": False}


def parse_text(content: bytes, kind: str, *, max_bytes=1048576, max_rows=10000):
    """Parse an explicitly mapped CAP list, not arbitrary prose or a payload.

    Surrounding separator whitespace is removed; identifier case and leading
    zeros remain intact. For mixed input, an @ selects email syntax only, never
    an identity match. Invalid entries are retained as one-based positions.
    """
    if kind not in {"personNumber", "email", "mixed"} or not isinstance(content, bytes):
        raise ValueError("Select personNumber, email or mixed text intake")
    if (type(max_bytes) is not int or not 1 <= max_bytes <= 1048576
            or type(max_rows) is not int or not 1 <= max_rows <= 10000
            or len(content) > max_bytes):
        raise ValueError("Invalid or exceeded contributor intake budget")
    try:
        decoded = content.decode("utf-8-sig")
        rows = csv.reader(io.StringIO(decoded, newline=""), strict=True)
        values = []
        for row in rows:
            values.extend(value.strip() for value in row or [""])
            if len(values) > max_rows:
                raise ValueError("Contributor input exceeds the local entry budget")
    except (UnicodeError, csv.Error):
        raise ValueError("Unreadable text list; provide UTF-8 comma/newline separated identifiers") from None
    identifiers, invalid, seen = [], [], set()
    duplicates = 0
    for position, value in enumerate(values, 1):
        selected = ("email" if "@" in value else "personNumber") if kind == "mixed" else kind
        buffer = io.StringIO(newline="")
        writer = csv.writer(buffer)
        writer.writerow([selected])
        writer.writerow([value])
        checked = parse_csv(buffer.getvalue().encode("utf-8"), selected)
        if checked["status"] != "syntax_valid":
            invalid.append(position)
        elif value in seen:
            duplicates += 1
        else:
            identifiers.append(value)
            seen.add(value)
    return {"format": "cap-local-contributors-v2", "kind": kind,
            "source_sha256": hashlib.sha256(content).hexdigest(),
            "raw_rows": len(values), "syntax_valid_rows": len(values) - len(invalid),
            "duplicate_rows": duplicates, "unique_identifiers": len(identifiers),
            "invalid_rows": invalid, "identifiers": identifiers,
            "resolved_unique_people": None, "effective_contributors": None,
            "status": "invalid" if invalid else "empty" if not values else "syntax_valid",
            "write_eligible": False}


def summarize(parsed):
    """Only this redacted/count-only view may enter a project record."""
    allowed = {"format", "kind", "source_sha256", "raw_rows", "syntax_valid_rows",
               "duplicate_rows", "unique_identifiers", "invalid_rows",
               "resolved_unique_people", "effective_contributors", "status", "write_eligible"}
    return {key: value for key, value in parsed.items() if key in allowed}


def resolution_counts(parsed, resolutions):
    """Consume evidence from a separately supported people resolver; never resolve.

    resolutions maps each exact input to zero/one/many canonical text identities.
    An absent entry is unverified, not a known missing person. The return value
    contains no roster. Cross-alias dedup requires the same canonical identity.
    """
    if not isinstance(parsed, dict):
        raise ValueError("Invalid contributor intake")
    numbers = ("raw_rows", "syntax_valid_rows", "duplicate_rows", "unique_identifiers")
    if (any(type(parsed.get(key)) is not int or not 0 <= parsed[key] <= 10000 for key in numbers)
            or not isinstance(parsed.get("identifiers"), list)
            or any(not isinstance(value, str) or not value for value in parsed["identifiers"])
            or len(set(parsed["identifiers"])) != len(parsed["identifiers"])
            or parsed["unique_identifiers"] != len(parsed["identifiers"])
            or parsed.get("invalid_rows") != []
            or parsed["raw_rows"] != parsed["syntax_valid_rows"]
            or parsed["raw_rows"] != parsed["unique_identifiers"] + parsed["duplicate_rows"]
            or not parsed["raw_rows"]):
        raise ValueError("Contributor count evidence is inconsistent")
    if parsed["status"] != "syntax_valid" or not isinstance(resolutions, dict):
        raise ValueError("Resolve only validated, nonempty intake")
    if set(resolutions) - set(parsed["identifiers"]):
        raise ValueError("Resolution evidence contains an unrequested identifier")
    resolved, unverified, unresolved, ambiguous = set(), 0, 0, 0
    matched_identifiers = 0
    for value in parsed["identifiers"]:
        if value not in resolutions:
            unverified += 1
            continue
        candidates = resolutions[value]
        if not isinstance(candidates, list) or any(not isinstance(p, str) or not p for p in candidates) or len(candidates) != len(set(candidates)):
            raise ValueError("Invalid canonical person evidence")
        if not candidates:
            unresolved += 1
        elif len(candidates) > 1:
            ambiguous += 1
        else:
            matched_identifiers += 1
            resolved.add(candidates[0])
    return {"resolved_unique_people": len(resolved),
            "alias_duplicate_identifiers": matched_identifiers - len(resolved), "unverified_identifiers": unverified,
            "unresolved_identifiers": unresolved, "ambiguous_identifiers": ambiguous,
            "complete": not (unverified or unresolved or ambiguous),
            "effective_contributors": None, "write_eligible": False}
