"""Offline P1 lifecycle-to-loader candidate validation; no submission route.

Reuses native lifecycle eligibility and the existing registered PATCH mapping
validator. Attributed mappings must be established by the caller's routed reads;
this module cannot turn supplied assertions into live deployment evidence.
"""
from __future__ import annotations

import copy
import csv
import io

import cap_lifecycle_inspection as inspection
import cap_lifecycle_policy as policy
import cap_update_validation as update

ROUTE = "cap-lifecycle-data-loader-candidate-v1"


def build_candidate(request, observed, mapping, *, now=None):
    """Return deterministic DAT candidate or existing policy denial/no-op.

    Always write_eligible=False: shared preflight, lifecycle Task Hook execution,
    exact artifact approval and live qualification remain separate prerequisites.
    No caller-selected fields/actions/headers and no destination migration.
    """
    inspection.request_read(request)
    policy.require(not request.get("destination_number"),
                   "P1 loader lifecycle excludes destination migration")
    environment = {"name": request["environment"], "host": request["host"]}
    policy.require(observed.get("environment") == environment,
                   "Lifecycle observation target differs from request")
    decision = policy.assess(request, observed, now=now)
    if decision["status"] != "eligible":
        return {**decision, "route": ROUTE, "write_eligible": False}
    policy.require(isinstance(mapping, dict), "Registered loader mapping required")
    policy.require(mapping.get("environment") == environment
                   and mapping.get("businessObject") == "learningCatalogProfiles"
                   and mapping.get("restContext") == "ORA_HCM_REST",
                   "Loader mapping target or business object differs")
    policy.require(mapping.get("baseline") == observed["baseline"],
                   "Loader mapping baseline differs from lifecycle observation")
    # Never allow a basic-edit proposal to inject extra fields into this operation.
    expected = {"status": policy.STATES[request["operation"]]}
    policy.require(mapping.get("intendedFields") == expected,
                   "Only the exact lifecycle status is allowed")
    checks = mapping.get("checks", {})
    for name in ("registration", "fieldMapping", "omission", "effectiveContext"):
        update._verified(checks, name)
    policy.require(checks["fieldMapping"].get("restAction") == "PATCH"
                   and checks["omission"].get("absentFieldsPreserved") is True,
                   "Sparse PATCH field mapping and omission evidence required")
    effective = checks["effectiveContext"]
    policy.require(effective.get("effectiveOf") == "RangeMode=UPDATE"
                   and effective.get("mappingVerified") is True,
                   "Lifecycle requires registered RangeMode=UPDATE transport")
    helpers = update._mapping_contract(mapping)
    identity = checks['identity']
    if identity['mapping'] == 'registered_composite':
        policy.require(identity['canonicalKey'] == observed.get('canonical_key')
                       and identity['dateValue'] == observed.get('effective_date'),
                       'Registered composite identity differs from observed CAP')
    fields = mapping["templateFields"]
    policy.require("status" in fields and "effectiveOf" in fields,
                   "Lifecycle fields absent from current loader template")
    # Bound values before serialization. Do not quote unsupported DAT delimiters.
    row = {"RestAction": "PATCH", "learningCatalogProfileNumber": request["number"],
           **helpers, "effectiveOf": "RangeMode=UPDATE", **expected}
    for name, value in row.items():
        update._text(name, "DAT attribute", 200)
        update._text(value, name, 30 if name == "learningCatalogProfileNumber" else 2000)
    stream = io.StringIO(newline="")
    writer = csv.writer(stream, delimiter="|", lineterminator="\n")
    writer.writerow(["METADATA", "learningCatalogProfiles", *row])
    writer.writerow(["MERGE", "learningCatalogProfiles", *row.values()])
    return {"schema_version": 1, "route": ROUTE, "status": "candidate_only",
            "operation": request["operation"], "environment": environment,
            "profile_number": request["number"], "row": row,
            "baseline_sha256": policy.digest(observed["baseline"]),
            "mapping_sha256": policy.digest(mapping),
            "dat": stream.getvalue(), "write_eligible": False,
            "remaining_gates": ["attributed_mapping_and_eligibility_evidence",
                                "asynchronous_execution_protection",
                                "shared_preflight_and_lifecycle_task_hook",
                                "exact_artifact_approval", "target_acceptance"]}


def validate_candidate_dat(content, candidate):
    """Strict content integrity for a retained candidate, never authorization."""
    policy.require(isinstance(content, bytes) and isinstance(candidate, dict),
                   "Candidate and exact DAT bytes required")
    policy.require(candidate.get("route") == ROUTE
                   and candidate.get("status") == "candidate_only"
                   and candidate.get("write_eligible") is False,
                   "Not a lifecycle loader candidate")
    policy.require(content == candidate.get("dat", "").encode("utf-8"),
                   "Candidate DAT changed")
    rows = list(csv.reader(io.StringIO(content.decode("utf-8")), delimiter="|"))
    policy.require(len(rows) == 2 and rows[0][:2] == ["METADATA", "learningCatalogProfiles"]
                   and rows[1][:2] == ["MERGE", "learningCatalogProfiles"]
                   and len(rows[0]) == len(rows[1])
                   and len(set(rows[0][2:])) == len(rows[0][2:]),
                   "Exactly one root MERGE required")
    actual = dict(zip(rows[0][2:], rows[1][2:]))
    policy.require(actual == candidate.get("row") and actual.get("RestAction") == "PATCH"
                   and actual.get("status") == policy.STATES.get(candidate.get("operation"))
                   and actual.get("effectiveOf") == "RangeMode=UPDATE"
                   and actual.get("learningCatalogProfileNumber") == candidate.get("profile_number")
                   and "destinationProfileId" not in actual,
                   "Candidate operation or identity differs")
    return copy.deepcopy(actual)
