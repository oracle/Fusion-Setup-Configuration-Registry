"""Offline CAP completion response from existing shared status and exact readback.

No polling, network, approval, role assignment or contributor mutation. Inputs
must be fresh observations from the authorized verification workflow, never
hand-authored success flags. Raw shared status stays private and is not echoed.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

import cap_write_contract
import cap_set_policy


CAP_UI_PATH = "/fscmUI/redwood/learning-setup/main/manage-catalog-administration-profiles"


def verification_link(host):
    """Optional presentation link from the already selected HTTPS origin only."""
    if not isinstance(host, str) or not re.fullmatch(
            r"https://[A-Za-z0-9](?:[A-Za-z0-9.-]*[A-Za-z0-9])?(?::[0-9]{1,5})?/?", host):
        return None
    # Never carry credentials, query strings, fragments or application paths.
    from urllib.parse import urlsplit
    try:
        parsed = urlsplit(host)
        if parsed.port is not None and not 1 <= parsed.port <= 65535:
            return None
    except ValueError:
        return None
    return {"label": "Verify in Fusion: Manage Catalog Administration Profiles",
            "url": host.rstrip("/") + CAP_UI_PATH}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def count(value):
    require(type(value) is int or (isinstance(value, str) and value.isascii()
                                 and value.isdecimal()), "Missing or invalid load count")
    result = int(value)
    require(result >= 0, "Negative load count")
    return result


def response(*, approved, receipt, load_result, load_target, read_result,
             contributor_state="missing"):
    """Project fresh verified creation into one contextual contributor next step.

    approved: target, per-profile inputs and total root rowCount from the frozen
    create preview. receipt: its retained submission receipt. load_result: the
    unchanged shared get_data_load_info result; load_target: that call's selected
    environment {name, host}. read_result: declared CAP exact GET result.
    contributor_state: latest saved intake/decision, not an access assertion.
    """
    require(contributor_state in {"missing", "supplied", "selection_required", "deferred"},
            "Unknown contributor follow-up state")
    require(approved.get("operation") == "create", "Only root creation has this follow-up")
    target = approved["environment"]
    require(isinstance(target, dict) and set(target) == {"name", "host"}
            and all(isinstance(v, str) and v for v in target.values())
            and load_target == target
            and read_result.get("environment") == target["name"]
            and read_result.get("host") == target["host"], "Verification target differs from approved target")
    require(receipt.get("status") == "submitted"
            and re.fullmatch(r"[1-9][0-9]*", str(receipt.get("RequestId", "")))
            and re.fullmatch(r"UCMFA[0-9]+", str(receipt.get("ContentId", ""))),
            "A submitted creation receipt is required")
    require(str(load_result.get("RequestId")) == str(receipt["RequestId"]),
            "Status query does not match the creation receipt")
    rows = load_result.get("dataSets")
    require(type(load_result.get("dataSetCount")) is int and load_result["dataSetCount"] == 1
            and isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
            "Exactly one complete creation dataset is required")
    dataset = rows[0]
    require(str(dataset.get("DataSetRequestId")) == str(receipt["RequestId"])
            and dataset.get("UcmContentId") == receipt["ContentId"], "Dataset receipt mismatch")
    require(dataset.get("DataSetStatus") == "ORA_SUCCESS", "Creation load has not succeeded")
    total = count(approved["rowCount"])
    require(1 <= total <= 20 and count(dataset.get("ObjectTotalCount")) == total
            and count(dataset.get("ObjectLoadedCount")) == total
            and count(dataset.get("ObjectErrorCount")) == 0, "Creation load counts are incomplete")
    require(load_result.get("queriedDataSetIds") == [str(dataset.get("DataSetId"))]
            and re.fullmatch(r"[1-9][0-9]*", str(dataset.get("DataSetId", ""))),
            "Dataset error lookup was not established")
    require(type(load_result.get("errorCount")) is int and load_result["errorCount"] == 0,
            "Creation diagnostics contain errors or are incomplete")
    for key in ("dataSetErrors", "nonFsmErrorLogs", "nonFsmErrorLogErrors"):
        require(load_result.get(key) == [], "Creation diagnostics contain errors or are incomplete")

    inputs = approved["inputs"]
    require(isinstance(inputs, dict) and {"name", "visibility"} <= inputs.keys()
            and set(inputs) <= {"name", "description", "visibility", "learningCatalogProfileNumber", "setId"},
            "Approved root-create fields are required")
    matches = read_result.get("matches")
    require(isinstance(matches, list) and len(matches) == 1 and isinstance(matches[0], dict),
            "Unique CAP readback is required")
    root = matches[0]
    number = root.get("learningCatalogProfileNumber")
    comparison = cap_write_contract.verify_root_readback(
        {"learningCatalogProfileNumber": number, **{k: v for k, v in inputs.items() if k != "setId"}}, read_result)
    require(comparison["status"] == "root_fields_match" and root.get("status") == "ORA_ACTIVE"
            and root.get("isSystemDefault") == "N", "Created CAP fields or eligibility do not match")
    set_expectation = approved.get("setPolicy")
    set_result = {"status": "unverified"}
    if set_expectation is not None:
        require(isinstance(set_expectation, dict), "Frozen creation Set policy must be an object")
        if set_expectation.get("mode") == "legacy":
            require("setId" not in inputs and set_expectation == {"mode": "legacy", "expectedSetId": None},
                    "Legacy creation policy cannot certify a Set")
        elif "setId" in inputs:
            require(set_expectation.get("mode") == "selected"
                    and set_expectation.get("expectedSetId") == inputs["setId"],
                    "Approved Set input and policy differ")
        else:
            require(set_expectation.get("mode") == "server-default", "Selected Set is missing from approved input")
        if set_expectation.get("mode") != "legacy":
            set_result = cap_set_policy.verify_readback(set_expectation, root)
    else:
        require("setId" not in inputs, "Selected Set requires its frozen creation policy")

    prompts = {
        "missing": "Who should be added as contributors? Provide names or Fusion person numbers, attach a CSV of Fusion person numbers with a single personNumber column, or choose Later.",
        "supplied": "Use the contributor details already supplied to resolve the people and prepare their separate addition preview.",
        "selection_required": "Which of the previously displayed person matches should be added as contributors?",
        "deferred": "Contributor setup remains deferred as requested. It can be resumed later.",
    }
    processing = ("pending" if root.get("processingStatus") == "ORA_NEEDS_PROCESSING" else "unverified")
    return {"status": "creation_verified", "name": inputs["name"],
            "learningCatalogProfileNumber": number,
            "message": "The CAP was created successfully. No contributors were assigned by the root creation load.",
            "contributor_state": contributor_state, "next_step": prompts[contributor_state],
            "processing": processing,
            "set_verification": set_result,
            "verification_link": verification_link(load_target.get("host")),
            "access_note": "CAP processing and effective contributor access are separate and remain unverified.",
            "write_eligible": False, "side_effects": []}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request-stdin", action="store_true", required=True,
                        help="Private current verification inputs; never a new Fusion call")
    parser.parse_args()
    try:
        result = response(**json.load(sys.stdin))
    except (ValueError, TypeError, KeyError, AttributeError):
        print(json.dumps({"status": "completion_unverified", "write_eligible": False,
                          "next_step": "Resolve missing or conflicting creation evidence through the authorized verification workflow."}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
