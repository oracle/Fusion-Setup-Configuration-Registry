"""Read-only generated Course reconciliation; never replay a successful parent."""
from copy import deepcopy

from catalog_access import assess_access, binding, validate_envelope
import course_child_eligibility as children
import course_combined_create as combined

PARENT_FIELDS = ("learningItemParentId", "learningItemParentNumber")


def collect(request, evidence, reads, now=None):
    """Use fresh owner read access, exact activities and returned parent identity.

    Prior selector findings are a baseline, not current read authorization.
    No title search, index search, writes or automatic recovery is performed.
    """
    _, activities = combined.proposed(request)
    _, intents = children.intent(request)
    kinds = {row["activityNumber"]: row["kind"] for row in intents}
    if not validate_envelope(request, evidence, now):
        raise ValueError("Fresh read authorization evidence is required")
    if any(request[k] != getattr(reads, k) for k in ("environment", "host", "runbook_ref")):
        raise ValueError("Readback target differs from the submitted request")
    for task in ["manage-courses", *sorted({children.OWNERS[kind][1] for kind in kinds.values()})]:
        read_request = {**request, "task": task, "operation": "read"}
        read_evidence = {**evidence, "binding": binding(read_request)}
        if assess_access(read_request, read_evidence, now)["status"] != "satisfied":
            raise ValueError("Independent Course and selected activity owner read access is required")
    result = {"binding": binding(request), "options": [], "course": None,
              "activities": [], "membership_complete": False, "errors": []}
    parents = set()
    for row in activities:
        number = row["activityNumber"]
        kind = kinds[number]
        try:
            item = children.resolve(reads, children.OWNERS[kind][0], number)
            option = {**children.identity(item, for_add=False, kind=kind),
                      "parent_observed": all(k in item for k in PARENT_FIELDS),
                      **{k: item.get(k) for k in PARENT_FIELDS}}
            result["options"].append(option)
            if any(option[k] not in (None, "") for k in PARENT_FIELDS):
                parents.add((children.item_id(option[PARENT_FIELDS[0]]), children.number(option[PARENT_FIELDS[1]])))
        except (ValueError, KeyError, TypeError, AttributeError):
            result["errors"].append({"component": number, "message": "Exact activity owner or its parent identity could not be verified"})
    if len(parents) != 1:
        result["errors"].append({"component": combined.ROOT,
            "message": "Generated Course identity is unresolved" if not parents else "Activities reference different Courses"})
        return result
    parent_id, parent_number = next(iter(parents))
    try:
        course = children.resolve(reads, children.COURSES, parent_number)
        if children.item_id(course.get("learningItemId")) != parent_id:
            raise ValueError("Parent ID and number disagree")
        result["course"] = course
        result["activities"] = reads.pages(children.link(course, "child", children.COURSES, "activities"))
        result["membership_complete"] = True
    except (ValueError, KeyError, TypeError, AttributeError):
        result["errors"].append({"component": combined.ROOT, "message": "Course identity or complete membership could not be read"})
    return result


def assess(request, baseline, observed, load_status, *, session=False, batch_reconciliation=False):
    """Preserve component observations even for a failed/partial/unknown load."""
    parent, activities = combined.proposed(request)
    _, intents = children.intent(request)
    kinds = {row["activityNumber"]: row["kind"] for row in intents}
    result = {"outcome": "ISSUES", "load_status": load_status, "course": {"status": "unresolved"},
              "associations": [], "errors": deepcopy(observed.get("errors", [])),
              "automaticRetry": False, "recovery": "Reconcile the existing Course identity; never replay course creation"}
    expected_binding = binding(request)
    if (baseline.get("binding") != expected_binding or baseline.get("source") != children.SOURCE
            or observed.get("binding") != expected_binding):
        result["errors"].append({"component": combined.ROOT, "message": "Readback or baseline belongs to another request"})
        return result
    expected = {c["intent"]["activityNumber"]: c["identity"] for c in baseline.get("candidates", [])}
    if set(expected) != {a["activityNumber"] for a in activities}:
        result["errors"].append({"component": combined.ROOT, "message": "Complete approved activity identities are required"})
        return result
    course = observed.get("course")
    course_id = course_number = None
    if isinstance(course, dict):
        try:
            course_id = children.item_id(course.get("learningItemId"))
            course_number = children.number(course.get("learningItemNumber"))
            fields = {k: v for k, v in parent.items() if k not in {combined.KEY, "RestAction"}}
            differences = [k for k, v in fields.items() if str(course.get(k)) != v]
            result["course"] = {"status": "verified" if not differences else "mismatch",
                                "number": course_number, "id": course_id, "different_fields": differences}
            if differences:
                result["errors"].append({"component": combined.ROOT, "message": "Course fields differ from approved creation"})
        except ValueError:
            result["errors"].append({"component": combined.ROOT, "message": "Generated Course identity is invalid"})
    options = {r.get("learningItemNumber"): r for r in observed.get("options", [])}
    members = observed.get("activities", [])
    numbers = [r.get("activityNumber") for r in members]
    if observed.get("membership_complete") and (len(numbers) != len(set(numbers)) or set(numbers) - set(expected)):
        result["errors"].append({"component": "activities", "message": "Unexpected or duplicated Course membership"})
    for row in activities:
        number = row["activityNumber"]
        option = options.get(number, {})
        matches = [m for m in members if m.get("activityNumber") == number]
        identity_matches = False
        try:
            if len(matches) == 1:
                validator = (children.validate_session_membership_identity if session
                             else children.validate_membership_identity)
                validator(matches[0], option, kinds[number])
                identity_matches = children.identity(option, kind=kinds[number], for_add=False) == children.identity(
                    expected[number], kind=kinds[number], for_add=False)
        except (ValueError, KeyError, TypeError, AttributeError):
            pass
        good = (course_id is not None and observed.get("membership_complete") is True
                and identity_matches and len(matches) == 1 and option.get("parent_observed") is True
                and str(option.get("learningItemId")) == str(expected[number]["learningItemId"])
                and str(matches[0].get("learningItemId")) == str(expected[number]["learningItemId"])
                and str(option.get("learningItemParentId")) == course_id
                and option.get("learningItemParentNumber") == course_number
                and option.get("learningItemStatus") in children.ASSOCIATION_STATUSES)
        result["associations"].append({"activityNumber": number, "status": "verified" if good else "unverified"})
    complete = (result["course"]["status"] == "verified" and not result["errors"]
                and all(r["status"] == "verified" for r in result["associations"]))
    if (load_status == "Succeeded" or batch_reconciliation) and complete:
        result.update(outcome="VERIFIED", recovery=None)
    elif load_status in ("Accepted", "In Progress"):
        result["outcome"] = "IN_PROGRESS"
    elif result["course"]["status"] == "verified":
        result.update(outcome="PARTIAL_OR_UNCONFIRMED",
                      recovery="Preserve the Course; reconcile failed rows and prepare only missing associations with fresh approval")
    return result
