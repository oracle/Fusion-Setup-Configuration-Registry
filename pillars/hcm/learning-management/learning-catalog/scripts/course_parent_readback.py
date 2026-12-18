"""Read-only completion of one approved parent-only Course create; never replay."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import re

from catalog_access import binding, fingerprint
import course_child_eligibility as children
import course_parent_create as parent

SOURCE = "course_parent_readback.collect"
SUBMISSION_SOURCE = "course_parent_readback.bind_submission"
MONITOR_PROVIDER = "core/data-loader/scripts/get_data_load_info.py --status-only"


def timestamp(value):
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("Timezone-aware evidence time is required")
    return parsed


def bind_submission(request, baseline, preflight, receipt, validated_at, artifact_bytes):
    """Call after the existing executor returns, using the retained preview time.

    This audit adapter does not grant approval. Its inputs must come from the
    existing exact-artifact approval/executor, not caller-authored success flags.
    validated_at comes from course_write_handoff.preview; waiting for approval
    never renews the baseline or requires repeated live checks.
    """
    from course_write_preflight import validate_final
    validated = timestamp(validated_at)
    if (preflight.get("host") != request["host"] or preflight.get("environment") != request["environment"]
            or preflight.get("runID") != request["runbook_ref"]
            or preflight.get("archiveSha256") != request.get("artifact_sha256")
            or preflight.get("taskRouted") is not True or preflight.get("mappingComplete") is not True
            or hashlib.sha256(artifact_bytes).hexdigest() != request.get("artifact_sha256")
            or validate_final(request, {"parent_identity_recovery": baseline}, artifact_bytes, validated)):
        raise ValueError("Retain the exact approved parent artifact, target and current baseline")
    result = {"source": SUBMISSION_SOURCE, "binding": binding(request), "validated_at": validated_at,
              "baseline_fingerprint": fingerprint(baseline), "receipt": deepcopy(receipt),
              "archive_sha256": request["artifact_sha256"]}
    validate_submission(request, baseline, result)
    return result


def validate_submission(request, baseline, submission):
    from course_submission import SOURCE as SESSION_SOURCE, validate
    if submission.get('source') == SESSION_SOURCE:
        receipt = validate(request, submission, baseline)
        if parent.assess(request, baseline, timestamp(submission['validated_at']))['status'] != 'satisfied':
            raise ValueError('Pre-create business evidence did not pass at validation')
        return receipt
    parent.proposed(request)
    if (submission.get("source") != SUBMISSION_SOURCE or submission.get("binding") != binding(request)
            or submission.get("baseline_fingerprint") != fingerprint(baseline)
            or submission.get("archive_sha256") != request.get("artifact_sha256")):
        raise ValueError("Submission, baseline, row or artifact binding differs from the approved Course")
    validated = timestamp(submission["validated_at"])
    if parent.assess(request, baseline, validated)["status"] != "satisfied":
        raise ValueError("Pre-create evidence was unresolved or stale at preapproval validation")
    receipt = submission["receipt"]
    children.item_id(receipt.get("RequestId"))
    if (receipt.get("archiveSha256") != request.get("artifact_sha256")
            or any(not isinstance(receipt.get(k), str) or not receipt[k].strip()
                   for k in ("ContentId", "dataSetName"))):
        raise ValueError("Accepted receipt does not identify the approved archive and load")
    return receipt


def validate_load(request, receipt, load, validated_at):
    if (load.get("environment") != request["environment"]
            or str(load.get("requestId")) != str(receipt["RequestId"])
            or load.get("contentId") != receipt["ContentId"]
            or load.get("dataSetName") != receipt["dataSetName"]
            or load.get("provider") != MONITOR_PROVIDER
            or timestamp(load["observedAt"]) < timestamp(validated_at)):
        raise ValueError("Monitored result belongs to another target, submission or time")
    return load.get("status", "Unknown")


def succeeded(load):
    # Core preserves Fusion's mixed representation: ObjectTotalCount may be
    # decimal text while loaded/error counts are integers. Missing, malformed,
    # boolean or fractional values must never be interpreted as success.
    counts = []
    for key in ("total", "loaded", "failed"):
        value = load.get(key)
        if type(value) is int and value >= 0:
            counts.append(value)
        elif isinstance(value, str) and re.fullmatch(r"0|[1-9][0-9]*", value):
            counts.append(int(value))
        else:
            return False
    return (load.get("status") == "Succeeded" and type(load.get("providerExitCode")) is int
            and load["providerExitCode"] == 0 and tuple(counts) == (1, 1, 0))


def collect(request, baseline, submission, load, evidence, reads, now=None):
    """Fresh read authorization is separate from the retained approval baseline."""
    result = {"source": SOURCE, "binding": binding(request),
              "submission_fingerprint": fingerprint(submission), "load_fingerprint": fingerprint(load),
              "checked_at": (now or datetime.now(timezone.utc)).isoformat(),
              "title_pages": [], "course": None, "activities": None, "errors": []}
    try:
        receipt = validate_submission(request, baseline, submission)
        validate_load(request, receipt, load, submission["validated_at"])
        from course_submission import SOURCE as SESSION_SOURCE
        from course_load_result import readable
        batch = submission.get('source') == SESSION_SOURCE and submission.get('batch_context') is not None
        if submission.get('source') == SESSION_SOURCE and not readable(request, submission, load, now):
            return result
        if not batch and not succeeded(load):
            return result
        parent.require_reads(request, evidence, reads, now)
        parent.verify_describe(reads.get(children.COURSES + "/describe"))
        title = parent.proposed(request)["learningItemTitle"]
        result["title_pages"] = parent.search(reads, title)
        matches = parent.page_rows(result["title_pages"], title)
        if len(matches) != 1:
            raise ValueError("Generated Course identity is missing or ambiguous")
        candidate = matches[0]
        course = children.resolve(reads, children.COURSES, candidate["learningItemNumber"])
        if (children.item_id(course.get("learningItemId")) != children.item_id(candidate["learningItemId"])
                or course.get("learningItemTitle") != title or course.get("learningItemType") != "ORA_COURSE"):
            raise ValueError("Title lookup and independent Course item identities disagree")
        result["course"] = {k: deepcopy(course[k]) for k in (*parent.proposed(request), "learningItemId", "learningItemNumber", "learningItemDescription") if k in course}
        # Absence of the activities property is not evidence of no activities.
        result["activities"] = reads.pages(children.link(course, "child", children.COURSES, "activities"))
    except (ValueError, parent.ResolutionError, KeyError, TypeError, AttributeError) as exc:
        result["errors"].append(str(exc))
    return result


def assess(request, baseline, submission, load, observed):
    result = {"outcome": "ISSUES", "load_outcome": {"status": "Unknown", "confirmed": False},
              "identity_resolution": {"status": "unresolved", "source": parent.TITLE_CONTRACT},
              "field_verification": {"status": "unverified", "differences": []},
              "activity_verification": "unverified", "derived_plain_text": {"status": "unverified"},
              "errors": [], "automaticRetry": False,
              "recovery": "Resume readback for the retained submission; never replay Course creation"}
    try:
        expected = parent.proposed(request)
        receipt = validate_submission(request, baseline, submission)
        status = validate_load(request, receipt, load, submission["validated_at"])
        from course_submission import SOURCE as SESSION_SOURCE
        from course_load_result import completed, readable
        batch = submission.get('source') == SESSION_SOURCE and submission.get('batch_context') is not None
        if submission.get('source') == SESSION_SOURCE and not readable(request, submission, load):
            result['outcome'] = 'IN_PROGRESS' if status in ('Accepted', 'In Progress', 'Not available yet') else 'ISSUES'
            result['errors'].append('Complete receipt-bound loader processing and diagnostics are required')
            return result
        result["load_outcome"] = {"status": status, "confirmed": completed(request, submission, load) if batch else succeeded(load),
                                  **{k: load.get(k) for k in ("total", "loaded", "failed")}}
        if status in ("Accepted", "In Progress"):
            result["outcome"] = "IN_PROGRESS"
            return result
        if not batch and not succeeded(load):
            raise ValueError("Load success for exactly one approved Course is not established")
        if (observed.get("source") != SOURCE or observed.get("binding") != binding(request)
                or observed.get("submission_fingerprint") != fingerprint(submission)
                or observed.get("load_fingerprint") != fingerprint(load)
                or timestamp(observed["checked_at"]) < timestamp(load["observedAt"])):
            raise ValueError("Readback differs from the successful approved submission")
        result["errors"].extend(observed.get("errors", []))
        matches = parent.page_rows(observed.get("title_pages"), expected["learningItemTitle"])
        if len(matches) != 1:
            raise ValueError("Generated Course identity is missing or ambiguous")
        course = observed.get("course")
        if (not isinstance(course, dict)
                or children.item_id(course.get("learningItemId")) != children.item_id(matches[0]["learningItemId"])
                or children.number(course.get("learningItemNumber")) != matches[0]["learningItemNumber"]):
            raise ValueError("Independent Course ID and number could not be reconciled")
        result["identity_resolution"].update(status="resolved", id=children.item_id(course["learningItemId"]),
                                              number=course["learningItemNumber"])
        if 'learningItemNumber' in expected and course['learningItemNumber'] != expected['learningItemNumber']:
            raise ValueError('CRS-NUMBER: persisted identity differs from approved custom number')
        import course_field_readback as field_readback
        differences = [{"field": k, "expected": v, "observed": course.get(k)}
                       for k, v in expected.items() if k != "RestAction" and (k not in course or not field_readback.equal(k, v, course[k]))]
        result["field_verification"] = {"status": "mismatch" if differences else "verified", "differences": differences}
        result["derived_plain_text"] = {"status": "observed_separately", "value": course.get("learningItemDescription"),
                                         "comparison": "No approved plain-text value; never substitutes for short or long description"}
        result["activity_verification"] = ("verified_empty" if observed.get("activities") == [] else "unverified_or_nonempty")
        if not differences and result["activity_verification"] == "verified_empty" and not result["errors"]:
            result.update(outcome="VERIFIED", recovery=None)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        result["errors"].append(str(exc))
    return result
