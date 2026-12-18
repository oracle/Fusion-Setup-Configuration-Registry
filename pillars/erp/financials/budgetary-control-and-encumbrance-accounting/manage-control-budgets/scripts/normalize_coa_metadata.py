"""Normalize captured KFF REST metadata; no HTTP, login, export, or import.

Input keys: chartOfAccountsId, kff (returned item), structureInstances,
segments, optional segmentInstances, labels (SegmentCode -> collection), trees.
Collections are raw REST responses or lists of consecutive response pages.
The calling workflow owns target identity, privileges, freshness and capture
provenance. This helper validates collection completeness and metadata joins.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path


def _text(value: object) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _id(value: object) -> str:
    if isinstance(value, bool):
        raise ValueError("COA REST evidence: invalid numeric identity")
    if isinstance(value, int) and value > 0:
        return str(value)
    if _text(value) and value.strip().isascii() and value.strip().isdecimal() and int(value) > 0:
        return str(int(value))
    raise ValueError("COA REST evidence: invalid numeric identity")


def collection(payload: object, name: str) -> list[dict]:
    pages = payload if isinstance(payload, list) else [payload]
    if not pages:
        raise ValueError(f"COA REST evidence: missing {name} pages")
    rows = []
    expected_offset = 0
    for index, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get("items"), list):
            raise ValueError(f"COA REST evidence: malformed {name} collection")
        items = page["items"]
        if any(not isinstance(item, dict) or not item for item in items):
            raise ValueError(f"COA REST evidence: malformed {name} row")
        offset, count = page.get("offset"), page.get("count")
        if type(offset) is not int or offset != expected_offset or type(count) is not int or count != len(items):
            raise ValueError(f"COA REST evidence: invalid {name} paging")
        if type(page.get("hasMore")) is not bool or page["hasMore"] != (index < len(pages) - 1):
            raise ValueError(f"COA REST evidence: incomplete {name} paging")
        if page["hasMore"] and not items:
            raise ValueError(f"COA REST evidence: nonadvancing {name} paging")
        expected_offset += count
        rows.extend(items)
    return rows


def normalize(bundle: dict, *, expected_coa_id: object = None, require_labels: bool = False) -> dict:
    if not isinstance(bundle, dict) or "hasMore" in bundle:
        raise ValueError("COA REST evidence: an object is required")
    coa_id = _id(bundle.get("chartOfAccountsId"))
    if expected_coa_id is not None and coa_id != _id(expected_coa_id):
        raise ValueError("COA REST evidence: ledger/COA mismatch")
    kff = bundle.get("kff")
    if not isinstance(kff, dict) or _id(kff.get("ApplicationId")) != "101" or kff.get("KeyFlexfieldCode") != "GL#":
        raise ValueError("COA REST evidence: expected Accounting Flexfield 101/GL#")
    instances = collection(bundle.get("structureInstances"), "structureInstances")
    matches = [row for row in instances if _id(row.get("StructureInstanceNumber")) == coa_id]
    if len(matches) != 1:
        raise ValueError("COA REST evidence: no unique COA structure instance")
    instance = matches[0]
    if _id(instance.get("ApplicationId")) != "101" or instance.get("KeyFlexfieldCode") != "GL#":
        raise ValueError("COA REST evidence: cross-KFF structure instance")
    if instance.get("EnabledFlag") in (False, "N"):
        raise ValueError("COA REST evidence: disabled structure instance")
    structure_id = _id(instance.get("StructureId"))
    instance_id = _id(instance.get("StructureInstanceId"))
    segments = collection(bundle.get("segments"), "segments")
    if not segments:
        raise ValueError("COA REST evidence: empty segments")
    normalized = {}
    names, columns, sequences = set(), set(), set()
    for segment in segments:
        code, name, column = (segment.get(key) for key in ("SegmentCode", "Name", "ColumnName"))
        if _id(segment.get("StructureId")) != structure_id:
            raise ValueError("COA REST evidence: cross-structure segment")
        if not all(_text(value) for value in (code, name, column)):
            raise ValueError("COA REST evidence: segment code, name and column required")
        sequence = _id(segment.get("SequenceNumber"))
        if code in normalized or name.strip().casefold() in names or column in columns or sequence in sequences:
            raise ValueError("COA REST evidence: ambiguous segment identity or sequence")
        names.add(name.strip().casefold())
        columns.add(column)
        sequences.add(sequence)
        normalized[code] = dict(segmentName=name, segmentCode=code, segmentColumnName=column,
                                sequenceNumber=segment["SequenceNumber"], segmentLabels=None,
                                enabledFlag=segment.get("EnabledFlag"))
    labels = bundle.get("labels", {})
    if not isinstance(labels, dict) or set(labels) - set(normalized):
        raise ValueError("COA REST evidence: invalid label segment identity")
    if require_labels and set(labels) != set(normalized):
        raise ValueError("COA REST evidence: complete segment label assignments required")
    for code, payload in labels.items():
        tokens = []
        for row in collection(payload, "labels"):
            token = row.get("SegmentLabelCode")
            if _id(row.get("StructureId")) != structure_id or row.get("SegmentCode") != code or not _text(token) or token in tokens:
                raise ValueError("COA REST evidence: invalid or duplicate label assignment")
            tokens.append(token)
        normalized[code]["segmentLabels"] = tokens
    if "segmentInstances" in bundle:
        seen = set()
        for row in collection(bundle["segmentInstances"], "segmentInstances"):
            code = row.get("SegmentCode")
            if _id(row.get("StructureInstanceId")) != instance_id or code not in normalized or code in seen:
                raise ValueError("COA REST evidence: invalid segment-instance join")
            seen.add(code)
            tree = row.get("TreeCode")
            structure = row.get("EffectiveTreeStructureCode") or row.get("TreeStructureCode")
            if tree is not None and not isinstance(tree, str):
                raise ValueError("COA REST evidence: invalid tree code")
            normalized[code].update(treeCode=tree, treeStructureCode=structure,
                                    valueSetCode=row.get("ValueSetCode"))
        if seen != set(normalized):
            raise ValueError("COA REST evidence: incomplete segment-instance coverage")
    if "trees" in bundle:
        trees = {}
        for row in collection(bundle["trees"], "trees"):
            identity = (row.get("TreeStructureCode"), row.get("TreeCode"))
            if not all(_text(value) for value in identity) or identity in trees or not _text(row.get("TreeName")):
                raise ValueError("COA REST evidence: ambiguous tree identity")
            trees[identity] = row["TreeName"]
        for row in normalized.values():
            identity = (row.get("treeStructureCode"), row.get("treeCode"))
            if identity in trees:
                row["treeName"] = trees[identity]
    return {"chartOfAccountsId": coa_id, "structureId": structure_id,
            "structureInstanceId": instance_id, "coaSegments": list(normalized.values())}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--chart-of-accounts-id", required=True,
                        help="Effective COA number independently resolved from the ledger")
    parser.add_argument("--require-labels", action="store_true")
    args = parser.parse_args()
    try:
        result = normalize(json.loads(args.input.read_text(encoding="utf-8-sig")),
                           expected_coa_id=args.chart_of_accounts_id, require_labels=args.require_labels)
        with args.output.open("x", encoding="utf-8") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
    except (OSError, ValueError, TypeError):
        print(json.dumps({"status": "failed", "packageReady": False,
                          "message": "COA REST normalization failed; inspect input identities, complete pages and output path."}))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
