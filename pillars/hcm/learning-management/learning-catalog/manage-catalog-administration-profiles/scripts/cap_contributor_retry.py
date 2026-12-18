"""One explicit retry after a fully failed contributor load; never erase history.

Uses existing shared status and CAP read services. Private evidence is bound into
the new Task Hook preview. This is not a privilege override or automatic retry.
"""
from datetime import timedelta
from pathlib import Path
import time

import cap_create_handoff as common
import cap_direct_person as person

require = person.require


def attempt_keys(final):
    return [common._digest({"target": final["environment"], "operation": "add_person",
        "number": final["inputs"]["number"], "personId": pid})
        for pid in sorted(final["inputs"]["personIds"])]


def shared_status(request_id):
    # Loading shared_loader establishes its standard import path; no private client.
    common.shared_loader()
    import get_data_load_info as status
    started = time.monotonic()
    calls = 0
    def bounded(*args, **kwargs):
        nonlocal calls
        calls += 1
        require(calls <= 20 and time.monotonic() - started < 120,
                "Retry status lookup exceeded its bounded budget")
        return status.get_json(*args, **kwargs)
    return status.get_data_load_info(request_id, getter=bounded,
        auth_options={"token_cache": "auto"})


def failed_status(result, receipt, count):
    require(str(result.get("RequestId")) == str(receipt["RequestId"]), "Status request mismatch")
    rows = result.get("dataSets")
    require(result.get("dataSetCount") == 1 and isinstance(rows, list) and len(rows) == 1,
            "Exactly one reconciled dataset is required")
    row = rows[0]
    require(str(row.get("DataSetRequestId")) == str(receipt["RequestId"])
            and row.get("UcmContentId") == receipt["ContentId"], "Dataset receipt mismatch")
    require(row.get("DataSetStatus") == "ORA_IN_ERROR", "Prior load is not terminally failed")
    for field, expected in (("ObjectTotalCount", count), ("ObjectLoadedCount", 0), ("ObjectErrorCount", count)):
        value = row.get(field)
        require(not isinstance(value, bool) and str(value) == str(expected),
                "Partial, unknown or inconsistent prior load counts block retry")
    return {key: row[key] for key in ("DataSetRequestId", "UcmContentId", "DataSetStatus",
        "ObjectTotalCount", "ObjectLoadedCount", "ObjectErrorCount")}


def reconcile(prior_path, *, project, read, privileges, status_reader=None):
    """Read-only reconciliation, called before fresh ordinary preparation."""
    prior_path = person.private_file(prior_path)
    retained = common._json(prior_path)
    preview = retained["preview"]
    require(common._digest(preview) == retained.get("previewSha256"), "Prior preview integrity mismatch")
    old = preview["finalData"]
    require(old.get("route") == "cap-person-loader-existing-v1" and not old.get("retry"),
            "Only one controlled retry is supported")
    require(old["request"] == read, "Retry target/profile/read context changed")
    require(common._file_digest(person.private_file(retained["archivePath"])) == old["archiveSha256"],
            "Prior archive integrity mismatch")
    receipt = common._json(person.private_file(prior_path.parent / "initiation-receipt.json"))
    require(receipt.get("status") == "submitted" and str(receipt.get("RequestId", "")).isdigit()
            and isinstance(receipt.get("ContentId"), str) and receipt["ContentId"].startswith("UCMFA"),
            "A retained initiation receipt is required; uncertain submission is not retryable")
    resolution = privileges.get("failureResolution")
    require(isinstance(resolution, str) and resolution.strip(),
            "Attribute why the prior failure is resolved; do not clear a known denial without evidence")
    run_dir = Path(project) / "state/runs/cap-person-loader"
    marker_hashes = {}
    for key in attempt_keys(old):
        marker = run_dir / (key + ".attempt.json")
        require(marker.is_file() and not marker.is_symlink(), "Prior attempt history missing")
        value = common._json(marker)
        require(value.get("previewSha256") == retained["previewSha256"]
                and value.get("archiveSha256") == old["archiveSha256"], "Prior attempt does not match load")
        require(not (run_dir / (key + ".retry.attempt.json")).exists(), "Controlled retry already attempted")
        marker_hashes[key] = common._file_digest(marker)
    status = failed_status((status_reader or shared_status)(receipt["RequestId"]), receipt,
                          len(old["inputs"]["personIds"]))
    return {"priorPreviewSha256": retained["previewSha256"], "priorInputs": old["inputs"],
        "priorEnvironment": old["environment"], "markerHashes": marker_hashes,
        "status": status, "failureResolution": resolution,
        "observedAt": person.base.now_utc().isoformat()}


def validate(final, project, *, inspect_current=False):
    evidence = final["retry"]
    now = person.base.now_utc()
    observed = person.base.timestamp(evidence["observedAt"])
    require(timedelta(0) <= now - observed <= timedelta(minutes=15), "Retry evidence expired; reprepare")
    require(final["environment"] == evidence["priorEnvironment"]
            and final["inputs"]["number"] == evidence["priorInputs"]["number"]
            and set(final["inputs"]["personIds"]) <= set(evidence["priorInputs"]["personIds"]),
            "Retry must contain only original missing contributors on the same target")
    require(final["privileges"].get("failureResolution") == evidence["failureResolution"],
            "Failure resolution changed")
    run_dir = Path(project) / "state/runs/cap-person-loader"
    for key, digest in evidence["markerHashes"].items():
        marker = run_dir / (key + ".attempt.json")
        require(not marker.is_symlink() and common._file_digest(marker) == digest,
                "Original attempt history changed")
        require(not (run_dir / (key + ".retry.attempt.json")).exists(), "Controlled retry already attempted")
    require(set(attempt_keys(final)) <= set(evidence["markerHashes"]), "Retry marker scope mismatch")
    if inspect_current:
        baseline = final["observations"][0]
        for pid in final["inputs"]["personIds"]:
            current = person.inspect({**final["request"], "person": {"kind": "person_id", "value": pid}})
            require(current["status"] == "ready_for_preparation"
                    and current["person"]["PersonId"] == pid
                    and all(current[k] == baseline[k] for k in ("baseline", "criteria", "canonicalKey")),
                    "Contributor or parent changed since retry preparation; reprepare without uploading")
