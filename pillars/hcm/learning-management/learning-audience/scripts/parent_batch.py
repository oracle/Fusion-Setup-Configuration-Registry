"""Learning Audience group-file preparation using the unchanged core workbook writer."""
from __future__ import annotations

import copy
import hashlib
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "core/data-loader/scripts"))
import data_loader_metadata as metadata
sys.path.insert(0, str(ROOT / "pillars/hcm/learning-management/learning-management-common/scripts"))
import learning_xlsx
import learning_workbook as workbook


def split_parents(roots, children, *, root_section, child_sections):
    """Partition by explicit input-row identity, never titles, order or blank IDs."""
    if not isinstance(roots, list) or not roots or not isinstance(children, list):
        raise ValueError("Supply root rows and child rows with explicit input references.")
    plans, by_ref, seen = [], {}, set()
    for row in roots:
        if not isinstance(row, dict) or set(row) != {"row_ref", "values"}:
            raise ValueError("Root rows require row_ref and values.")
        ref = row["row_ref"]
        if not isinstance(ref, str) or not ref or ref in seen or not isinstance(row["values"], dict):
            raise ValueError("Root row references must be distinct and values must be objects.")
        seen.add(ref)
        plan = {"root_ref": ref, "source_refs": [ref], "sections": {root_section: [copy.deepcopy(row["values"])]}}
        plans.append(plan); by_ref[ref] = plan
    for row in children:
        if not isinstance(row, dict) or set(row) != {"row_ref", "parent_ref", "section", "values"}:
            raise ValueError("Child rows require row_ref, parent_ref, section and values.")
        if not isinstance(row["row_ref"], str) or not row["row_ref"] or row["row_ref"] in seen:
            raise ValueError("Every input row requires a distinct reference.")
        if not isinstance(row["parent_ref"], str) or row["parent_ref"] not in by_ref:
            raise ValueError("A child has no unambiguous intended group; ask which group owns it.")
        if row["section"] not in child_sections or not isinstance(row["values"], dict):
            raise ValueError("Unsupported child section or values.")
        seen.add(row["row_ref"])
        plan = by_ref[row["parent_ref"]]
        plan["source_refs"].append(row["row_ref"])
        plan["sections"].setdefault(row["section"], []).append(copy.deepcopy(row["values"]))
    assert sum(len(p["source_refs"]) for p in plans) == len(roots) + len(children)
    return plans


def prepare_workbooks(plans, schema, output_dir, *, dry_run=False):
    """Use core's workbook writer with the caller's live-metadata-derived schema.

    Files are separate loads even though their business-object discriminator is
    identical. The manifest is preparation evidence, never a Task Hook envelope.
    """
    output_dir = Path(output_dir).resolve()
    repo = ROOT
    if output_dir == repo or output_dir.is_relative_to(repo):
        raise ValueError("Keep customer workbooks in private runtime storage outside the repository.")
    if output_dir.exists():
        raise ValueError("Choose a new output directory; do not overwrite an existing batch.")
    if not plans:
        raise ValueError("Cannot prepare an empty batch.")
    schema_headers = {section.discriminator: tuple(attribute.name for attribute in section.attributes)
                      for section in schema.sections}
    # The Learning Audience REST-backed import rejects generated SourceRef
    # helper columns, including empty ones. Keep the live schema unchanged and
    # omit only core-classified helpers from this task's prepared source.
    headers = {section: tuple(field for field in fields
                              if not metadata.is_source_reference_attribute(field))
               for section, fields in schema_headers.items()}
    manifest = {"status": "prepared_sources", "submission_approved": False,
                "execution": "separate_loads", "artifacts": []}
    prepared = []
    for index, plan in enumerate(plans, 1):
        rows = {section: (header, None) for section, header in headers.items()}
        for section, records in plan["sections"].items():
            if section not in headers:
                raise ValueError("Unregistered section in proposed batch.")
            if (section in {"managerCriteria", "participantCriteria"}
                    and "title" not in schema_headers[section]
                    and any("title" in record for record in records)):
                raise ValueError(f"The supplied loader schema lacks the required title column for {section}; refresh the live template before preparation.")
            for record in records:
                if any(isinstance(field, str) and metadata.is_source_reference_attribute(field)
                       and value is not None and not (isinstance(value, str) and not value.strip())
                       for field, value in record.items()):
                    raise ValueError("Manage User Groups does not support populated SourceRef helper fields; remove those values before preparing the workbook.")
                if set(record) - set(schema_headers[section]):
                    raise ValueError("Input contains a field absent from the supplied loader schema.")
            rows[section] = (headers[section], tuple(tuple(record.get(field, "") for field in headers[section]) for record in records))
        entry = {"file": f"group-{index:04d}.xlsx", "root_ref": plan["root_ref"],
                 "source_refs": plan["source_refs"], "record_counts": {s: len(v) for s, v in plan["sections"].items()}}
        manifest["artifacts"].append(entry); prepared.append((entry, rows))
    if dry_run:
        manifest["status"] = "dry_run"
        return manifest
    # Publish only after every workbook is prepared. Never leave a partial batch.
    output_dir.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    with tempfile.TemporaryDirectory(prefix=".parent-batch-", dir=output_dir.parent) as staging:
        staged = Path(staging) / "batch"
        staged.mkdir(mode=0o700)
        for entry, rows in prepared:
            target = staged / entry["file"]
            learning_xlsx.write_sample_workbook(schema, rows, target)
            target.chmod(0o600)
            entry["sha256"] = hashlib.sha256(target.read_bytes()).hexdigest()
        if output_dir.exists():
            raise ValueError("Batch destination appeared during preparation; do not overwrite it.")
        staged.rename(output_dir)
    return manifest
