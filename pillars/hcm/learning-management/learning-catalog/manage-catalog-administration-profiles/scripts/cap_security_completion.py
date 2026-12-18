"""Offline staged CAP/security completion; never query jobs or execute probes.

Consume attributed, target-bound stage observations and actual persona cases.
Preserve CAP success when provisioning fails; role load is not functional access.
"""
from __future__ import annotations

import argparse
import json
import sys

import cap_access_assessment
import cap_security_plan as security

JOBS = ("Send Pending LDAP Requests", "Retrieve Latest LDAP Changes")


def completion(request, *, now=None):
    security.shape(request, {"security_request", "security_plan", "handoff_receipt", "configuration",
                             "membership_required", "expected_membership_account_refs", "membership",
                             "provisioning", "required_case_ids", "persona_cases"})
    now = security.clock(now)
    # Original decision evidence is frozen, not reclassified after a successful
    # import. Current job/readback observations must still be fresh. This permits
    # later status checks without changing the request binding or replaying loads.
    frozen = request["security_plan"]
    security.require(isinstance(frozen, dict), "Frozen security plan required")
    assessed_at = security.timestamp(frozen.get("assessed_at"))
    security.require(assessed_at <= now, "Future security plan cannot prove completion")
    plan = security.assess(request["security_request"], now=assessed_at)
    security.require(plan == frozen, "Frozen security plan integrity mismatch")
    security.require(type(request["membership_required"]) is bool, "Explicit membership-stage scope required")
    expected_accounts = request["expected_membership_account_refs"]
    security.require(isinstance(expected_accounts, list) and len(expected_accounts) <= 100,
                     "Explicit bounded membership account references required")
    expected_accounts = [security.reference(alias) for alias in expected_accounts]
    security.require(len(set(expected_accounts)) == len(expected_accounts)
                     and bool(expected_accounts) == request["membership_required"], "Membership scope mismatch")
    if plan["choice"] == "cap_and_security":
        security.require(set(expected_accounts) == {row["account_ref"] for row in plan["accounts"]
                                                    if row["required_duty"] == security.SCOPED_DUTY},
                         "Combined membership must cover the assessed contributor accounts")
    states = {"configuration": "pending", "membership": "pending" if request["membership_required"] else "not_requested",
              "provisioning": "not_requested" if plan["choice"] == "cap_only" else "pending",
              "functional_access": "not_requested" if plan["choice"] == "cap_only" else "pending"}
    def stage(value, accounts):
        if value is None:
            return "pending"
        security.shape(value, {"target", "source_ref", "observed_at", "request_sha256", "status", "scope_refs", "account_refs"})
        security.require(value["request_sha256"] == plan["request_sha256"], "Stage security-request mismatch")
        security.require(value["status"] in {"verified", "pending", "failed", "unverified"}, "Unknown stage outcome")
        fresh = security.attributed(value, plan["target"], now, 3600)
        security.require(isinstance(value["scope_refs"], list) and isinstance(value["account_refs"], list),
                         "Stage scope/account references required")
        scopes = [security.reference(v) for v in value["scope_refs"]]
        aliases = [security.reference(v) for v in value["account_refs"]]
        security.require(len(set(scopes)) == len(scopes) and len(set(aliases)) == len(aliases), "Duplicate stage coverage")
        if value["status"] == "verified":
            security.require(set(scopes) == set(plan["scope_refs"]) and set(aliases) == set(accounts),
                             "Verified stage must cover every requested scope/account")
        return value["status"] if fresh else "pending"
    states["configuration"] = stage(request["configuration"], [])
    if request["membership_required"]:
        states["membership"] = stage(request["membership"], expected_accounts)
    else:
        security.require(request["membership"] is None, "Unexpected membership-stage evidence")
    security.require(plan["choice"] != "cap_and_security" or not expected_accounts or request["membership_required"],
                     "Combined CAP contributor request requires a membership stage")
    provisioning = request["provisioning"]
    receipt = request["handoff_receipt"]
    if plan["choice"] == "cap_only":
        security.require(receipt is None and provisioning is None and not request["persona_cases"] and not request["required_case_ids"],
                         "CAP-only completion must not borrow security evidence")
    elif plan["status"] == "blocked":
        states["provisioning"] = "blocked"
    elif plan["status"] == "no_assignments_required":
        security.require(receipt is None and provisioning is None, "No security import is required for existing access")
        states["provisioning"] = "existing_access_verified"
    elif provisioning is not None:
        security.require(isinstance(receipt, dict) and receipt.get("status") == "handoff_prepared"
                         and receipt.get("handoff_skill") == security.COMMON_SKILL
                         and receipt.get("request_sha256") == plan["request_sha256"]
                         and security.target(receipt.get("target")) == plan["target"]
                         and receipt.get("proposal_id") == plan["proposal_id"]
                         and receipt.get("revision") == plan["revision"]
                         and receipt.get("assignment_count") == len(plan["assignments"]),
                         "Provisioning must match the prepared missing-assignment handoff")
        security.shape(provisioning, {"target", "source_ref", "observed_at", "request_sha256", "source_sha256",
                                      "status", "request_id", "load_status", "failed_objects", "ldap_jobs"})
        security.require(provisioning["request_sha256"] == plan["request_sha256"], "Provisioning request mismatch")
        security.require(provisioning["source_sha256"] == receipt.get("source_sha256")
                         and isinstance(provisioning["source_sha256"], str) and len(provisioning["source_sha256"]) == 64
                         and all(c in "0123456789abcdef" for c in provisioning["source_sha256"]),
                         "Exact immutable source digest required")
        security.require(isinstance(provisioning["request_id"], str) and len(provisioning["request_id"]) <= 30
                         and provisioning["request_id"].isascii()
                         and provisioning["request_id"].isdecimal() and int(provisioning["request_id"]) > 0,
                         "Saved provisioning request ID required")
        fresh = security.attributed(provisioning, plan["target"], now, 3600)
        security.require(provisioning["status"] in {"pending", "verified", "failed", "overridden"}, "Unknown provisioning outcome")
        security.require(provisioning["load_status"] in {"pending", "succeeded", "failed"}
                         and type(provisioning["failed_objects"]) is int and provisioning["failed_objects"] >= 0,
                         "Explicit load outcome and failed-object count required")
        jobs = provisioning["ldap_jobs"]
        security.require(isinstance(jobs, list) and len(jobs) <= 2, "Bounded LDAP job observations required")
        names = set()
        for job in jobs:
            security.shape(job, {"name", "request_id", "status"})
            security.require(job["name"] in JOBS and job["name"] not in names
                             and job["status"] in {"pending", "succeeded", "failed"}
                             and isinstance(job["request_id"], str) and len(job["request_id"]) <= 30 and job["request_id"].isascii()
                             and job["request_id"].isdecimal() and int(job["request_id"]) > 0,
                             "Distinct saved LDAP job identities required")
            names.add(job["name"])
        if fresh:
            if (provisioning["status"] == "failed" or provisioning["load_status"] == "failed"
                    or provisioning["failed_objects"] or any(j["status"] == "failed" for j in jobs)):
                states["provisioning"] = "failed"
            elif provisioning["status"] == "overridden":
                states["provisioning"] = "overridden"
            elif (provisioning["status"] == "verified" and provisioning["load_status"] == "succeeded"
                    and names == set(JOBS) and all(j["status"] == "succeeded" for j in jobs)):
                states["provisioning"] = "verified"
    suite = None
    if plan["choice"] == "cap_and_security" and request["persona_cases"]:
        for case in request["persona_cases"]:
            for field in ("case_id", "persona_ref", "scope_ref", "policy_source"):
                security.reference(case.get(field))
            observation = case.get("observation")
            if observation is not None:
                security.reference(observation.get("source"))
        suite = cap_access_assessment.assess_suite(request["persona_cases"],
                    required_case_ids=request["required_case_ids"], target=plan["target"]["host"], now=now)
        # Never accept an implementer-only test as contributor verification.
        coverage = {(case["persona_ref"], case["scope_ref"], case["operation"], case["persona"])
                    for case in request["persona_cases"] if case["persona"] in {"contributor", "override_admin"}
                    and case["expected"] == "allowed"}
        needed = {(row["account_ref"], scope, operation,
                   "contributor" if row["required_duty"] == security.SCOPED_DUTY else "override_admin")
                  for row in plan["accounts"]
                  for scope in row["scope_refs"] for operation in ("view_content", "manage_content")}
        states["functional_access"] = ("verified" if suite["suite_complete"] and needed <= coverage
                                       else "failed" if suite["status"] == "fail" else "pending")
    done = all(value in {"verified", "existing_access_verified", "not_requested"} for value in states.values())
    return {"status": "complete" if done else "failed" if "failed" in states.values() else "incomplete",
            "target": plan["target"], "request_sha256": plan["request_sha256"], "stages": states,
            "security_counts": plan["counts"], "blockers": plan["blockers"],
            "persona_suite": suite, "configuration_preserved": states["configuration"] == "verified",
            "write_eligible": False, "side_effects": [],
            "next_step": ("Requested CAP stages are verified." if done else
                          "Resume the incomplete stage using its saved identifiers; do not recreate CAPs or replay uncertain imports."),
            "evidence_origin": "caller_attributed_not_independently_executed"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-stdin", required=True, action="store_true")
    parser.parse_args()
    try:
        result = completion(json.load(sys.stdin))
    except (ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({"status": "completion_unverified", "failure_class": "input_validation",
                          "write_eligible": False, "side_effects": []}))
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["status"] == "complete" else 2


if __name__ == "__main__":
    raise SystemExit(main())
