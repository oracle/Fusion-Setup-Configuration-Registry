"""Independent lifecycle completion. Status observation is not migration proof."""
from __future__ import annotations

import cap_lifecycle_policy as policy


def identity(value):
    return policy.digest({k: value.get(k) for k in ("learningCatalogProfileNumber", "learningCatalogProfileId")})


def assess(preview, receipt, current=None, reports=None, *, now=None):
    now = now or policy.utc()
    reports = reports or {}
    policy.require(isinstance(reports, dict) and set(reports) <= {"submission", "deleted_state", "processing", "migration", "business_effects"},
                   "Unsupported lifecycle completion report")
    stages = {}
    frozen = preview["preview"]
    evidence = frozen["evidence"] or {}
    request = frozen["request"]
    operation = request["operation"]
    def qualified(name):
        report = reports.get(name)
        if report is None:
            return None
        policy.require(isinstance(report, dict) and report.get("verified") is True
            and report.get("preview_sha256") == preview["preview_sha256"]
            and report.get("environment") == frozen["observation"]["environment"]
            and report.get("operation") == operation
            and isinstance(report.get("source"), str) and report["source"].strip()
            and policy.fresh(report.get("observed_at"), now, 300), "Completion report is stale/unqualified or bound to another operation")
        policy.require(receipt is not None and policy.stamp(report["observed_at"]) >= policy.stamp(receipt["attempted_at"]),
                       "Completion evidence predates this lifecycle attempt")
        policy.require(report.get("status") in {"succeeded", "pending", "failed"}, "Unknown qualified stage status")
        return report
    confirmed = receipt is not None and receipt.get("status") == "response_confirmed"
    resolution = qualified("submission")
    if resolution:
        confirmed = resolution["status"] == "succeeded"
    stages["submission"] = "verified" if confirmed else "failed" if resolution and resolution["status"] == "failed" else "uncertain"
    source = frozen["observation"]["baseline"]
    if current is not None and current.get("absent"):
        policy.require(frozen["decision"].get("qualification_mode") == "native_unused_delete"
            and current["environment"] == frozen["observation"]["environment"]
            and policy.fresh(current["observed_at"], now, 300)
            and current.get("number_sha256") == policy.digest(request["number"]), "Unbound deletion visibility read")
        stages.update(state="verified" if confirmed and receipt.get("delete_http_status") == 204 else "unverified",
                      preserved_settings="not_applicable")
        current = None
        native_hidden = True
    else:
        native_hidden = False
    if current is not None:
        policy.require(current["environment"] == frozen["observation"]["environment"]
            and policy.fresh(current["observed_at"], now, 300), "Readback target/time changed")
        value = current["baseline"]
        policy.baseline(value)
        preserved = all(value.get(k) == source.get(k) for k in policy.PRESERVED)
        state = value["status"] == policy.STATES[operation] and identity(value) == identity(source)
        stages["state"] = "verified" if state else "pending"
        stages["preserved_settings"] = "verified" if preserved else "failed"
    elif not native_hidden:
        stages.update(state="unverified", preserved_settings="unverified")
    if operation == "delete" and current is None and not native_hidden:
        report = qualified("deleted_state")
        if (report and report["status"] == "succeeded" and report.get("source_identity_sha256") == identity(source)
                and report.get("positive_deleted_confirmation") is True and report.get("preserved_settings") is True):
            stages.update(state="verified", preserved_settings="verified")
        elif report and report["status"] == "failed":
            stages["state"] = "failed"
    contract = frozen["decision"]["completion"]
    for name, flag in (("processing", "processing_required"), ("business_effects", "business_effects_required")):
        if not contract[flag]:
            stages[name] = "not_applicable"
        else:
            report = qualified(name)
            stages[name] = {"succeeded": "verified", "failed": "failed", "pending": "pending"}.get(report.get("status") if report else None, "unverified")
    usage = evidence.get("usage", {})
    groups = usage.get("groups", {})
    if operation != "delete" or not any(v["count"] for v in groups.values()):
        stages["migration"] = "not_applicable"
    else:
        report = qualified("migration")
        stages["migration"] = "unverified"
        if report:
            if report["status"] == "failed":
                stages["migration"] = "failed"
            elif report["status"] == "pending":
                stages["migration"] = "pending"
            elif (report.get("complete") is True and report.get("scope") == "all_affected_associations"
                    and report.get("groups") == groups and report.get("source_remaining") == {k: 0 for k in groups}
                    and report.get("destination_identity_sha256") == identity(frozen["observation"]["destination"]["baseline"])
                    and report.get("destination_active") is True and report.get("content_preserved") is True):
                stages["migration"] = "verified"
    values = set(stages.values())
    status = ("verified" if values <= {"verified", "not_applicable"} else "failed" if "failed" in values
              else "uncertain" if "uncertain" in values else "pending" if "pending" in values else "partial")
    safe_new = bool(resolution and resolution["status"] == "failed" and resolution.get("no_effects_confirmed") is True
                    and current is not None and current["baseline"] == source)
    return {"route": policy.ROUTE, "operation": operation, "status": status, "stages": stages,
        "preview_sha256": preview["preview_sha256"], "write_eligible": False, "retry_allowed": False,
        "safe_for_new_proposal": safe_new,
        "completion_scope": frozen["decision"].get("completion_scope", "Qualified owner completion contract"),
        "next_action": "Lifecycle verified" if status == "verified" else "Resume declared readback/owner stage evidence for this original attempt; do not resubmit"}
