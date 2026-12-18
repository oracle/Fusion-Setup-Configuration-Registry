"""Generated-number Draft Course with existing SPLs or one Event; never a writer."""
from copy import deepcopy
import uuid

from catalog_access import validate_envelope
from catalog_component_contract import assess as component_assess
from community_create_resolver import attributes, resource
import course_child_eligibility as children
import course_fields as extended
import course_visibility as visibility

ROOT = "learningCourses"
CHILD = "activities"
KEY = "CourseImportKey"
MODE = "create_with_activities"
SOURCE = "course_combined_create.collect_observation"


def applies(request):
    return (request.get("task") == "manage-courses" and request.get("operation") == "create"
            and children.applies(request))


def initialize_request(request):
    """Return intent with a stable key; the caller persists it before any reads."""
    value = deepcopy(request)
    if not applies(value):
        raise ValueError("Select Course creation with existing SPLs or one Event")
    inputs = value.get("inputs")
    if not isinstance(inputs, dict):
        raise ValueError("Course inputs are required")
    if KEY not in inputs:
        inputs[KEY] = "CRS_" + uuid.uuid4().hex
    proposed(value)
    return value


def proposed(request):
    """Keep business fields distinct from routing fields and loader controls."""
    target, rows = children.intent(request)
    inputs = request["inputs"]
    if (not applies(request) or request.get("execution_route", "data_loader") != "data_loader"
            or target["number"] is not None or "learningItemNumber" in inputs
            or "learningItemId" in inputs or request.get("object_key") not in (None, "")
            or not isinstance(request.get("row_id"), str) or not request["row_id"].strip()):
        raise ValueError("Combined creation requires one numberless new Course through Data Loader")
    key = children.number(inputs.get(KEY))
    if (any(children.row_error(r) or r["intent"] != "add" for r in rows)
            or (any(r["kind"] == "event" for r in rows) and len(rows) != 1)):
        raise ValueError("Combined creation supports existing SPLs or exactly one Event addition; no mixed kinds")
    numbers = [r["activityNumber"] for r in rows]
    if len(numbers) != len(set(numbers)):
        raise ValueError("Duplicate activity addition")
    business = {k: v for k, v in inputs.items() if k not in {KEY, "activities"}}
    import course_parent_create as parent_only
    if set(business) - set(parent_only.FIELDS) - visibility.FIELDS:
        raise ValueError('Expanded fields use parent-only creation followed by separately approved association')
    business.update(extended.normalized({k: v for k, v in business.items() if k in visibility.FIELDS})[0])
    if (business.get("learningItemStatus") != "ORA_DRAFT"
            or business.get("learningItemType", "ORA_COURSE") != "ORA_COURSE"
            or business.get("learningItemVisibility") not in ("PUBLIC", "PRIVATE")
            or not isinstance(business.get("learningItemTitle"), str) or not business["learningItemTitle"].strip()
            or {"RestAction", "effectiveOf", "EffectiveStartDate", "EffectiveEndDate", "learningItemDescription"} & business.keys()
            or any(not isinstance(v, str) or any(c in v for c in "|\r\n\x00") for v in business.values())):
        raise ValueError("Supply scalar Course create fields, title and explicit Draft status")
    return ({KEY: key, **business, "RestAction": "POST"},
            [{KEY: key, "activityNumber": n, "RestAction": "POST"} for n in numbers])


def collect_observation(request, envelope, schema, registration, describe, base):
    """Extend the existing LOCAL/PARENT contract using current registration."""
    fact = {**deepcopy(base), "source": SOURCE, "status": "unverified"}
    try:
        parent, rows = proposed(request)
        if base.get("status") != "satisfied":
            raise ValueError("Base Course activity mapping is unresolved")
        for section in (ROOT, CHILD):
            attrs = schema.attributes[section]
            keys = [a for a in attrs if a.get("AttributeName") == KEY]
            surrogate = [a for a in attrs if a.get("AttributeName") == "learningItemNumber"]
            if (len(keys) != 1 or keys[0].get("AttributeType") != "ORA_USER_KEY"
                    or len(surrogate) != 1 or surrogate[0].get("UserKeyAttrNames") != KEY
                    or list(schema.sections_by_discriminator[section].attribute_names).count(KEY) != 1):
                raise ValueError("CourseImportKey must resolve both local and parent number mappings")
            if (keys[0].get("IncludeInPayload") in (True, "Y", "true")
                    or keys[0].get("ExcludeInPayload") in (False, "N", "false")):
                raise ValueError("CourseImportKey must be loader-only routing data")
        root = resource(describe, ROOT)
        child = root.get("children", {}).get(CHILD, {})
        if KEY in attributes(root) or KEY in attributes(child):
            raise ValueError("CourseImportKey must not be a business REST attribute")
        payload = {k: v for k, v in parent.items() if k not in {KEY, "RestAction"}}
        if any(sum(a.get('name') == field for a in root.get('attributes', [])) != 1 for field in payload):
            raise ValueError('CRS-MAPPING: ambiguous or missing current field metadata')
        checked = component_assess("manage-courses", ROOT, "create", payload, describe, schema)
        if checked["status"] != "eligible_for_task_validation":
            raise ValueError("Requested Course fields lack current create mapping")
        # Parent and child number values are intentionally absent. They are resolved
        # by the registered user-key mapping, never sent as blank REST fields.
        fact.update(status="satisfied", mode=MODE, import_key=KEY,
                    user_key_mappings={ROOT: KEY, CHILD: KEY},
                    parent_payload_fields=list(payload), parent_rest_attributes=attributes(root),
                    routing_fields=[KEY], payload_fields=["activityNumber"],
                    payload_exclusion_verification="registered user-key roles; deployed serialization requires acceptance")
        fact.pop("reason", None)
    except (ValueError, KeyError, TypeError, AttributeError):
        fact.update(status="unverified", reason="Current combined Course user-key and create mapping is incomplete")
    return fact


def assess(request, fact, eligibility, now=None):
    def result(status, reason):
        return {"status": status, "reason": reason}
    try:
        parent, rows = proposed(request)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return result("unsupported", str(exc))
    business = [k for k in parent if k not in {KEY, "RestAction"}]
    roles = {ROOT + ".learningItemNumber": ["ORA_SURROGATE_KEY", "LOCAL"],
             CHILD + ".activityNumber": ["ORA_SURROGATE_KEY", "LOCAL"],
             CHILD + ".learningItemNumber": ["ORA_PARENT_SURROGATE_KEY", "PARENT"]}
    if (not validate_envelope(request, fact, now) or fact.get("provider") != children.PROVIDER
            or fact.get("source") != SOURCE or fact.get("status") != "satisfied"
            or fact.get("mode") != MODE or fact.get("import_key") != KEY
            or fact.get("key_roles") != roles or fact.get("parent_discriminator") != ROOT
            or fact.get("user_key_mappings") != {ROOT: KEY, CHILD: KEY}
            or fact.get("parent_payload_fields") != business
            or fact.get("routing_fields") != [KEY] or fact.get("payload_fields") != ["activityNumber"]
            or fact.get("operations") != ["POST"]):
        return result("unverified", "Collect request-bound combined Course mapping")
    columns = fact.get("columns", {})
    if not isinstance(columns, dict) or not isinstance(fact.get("parent_rest_attributes"), dict):
        return result("unverified", "Current Course template and writable parent attributes are required")
    for section, required in ((ROOT, set(parent)), (CHILD, set(rows[0]))):
        names = columns.get(section)
        if (not isinstance(names, list) or any(not isinstance(n, str) for n in names)
                or len(names) != len(set(names)) or not required <= set(names)):
            return result("unverified", "Complete current Course/import-key template is required")
    if children.assess(request, eligibility, now)["status"] != "satisfied":
        return result("unverified", "Establish every activity addition and both Course permissions")
    for candidate in eligibility["candidates"]:
        if (candidate["identity"].get("learningItemStatus") not in children.ASSOCIATION_STATUSES
                or candidate.get("parent_observed") is not True
                or any(k not in candidate.get("parent", {}) or candidate["parent"][k] not in (None, "")
                       for k in ("learningItemParentId", "learningItemParentNumber"))):
            return result("unverified", "Each activity must be Draft or Active with observed empty parent fields and eligible selection")
    return result("satisfied", "Combined create mapping and eligible Draft/Active activities verified; final bytes and approval remain required")


def checker_contract(request, fact):
    return {"businessObject": ROOT, "environment": request["environment"], "evidenceRef": SOURCE,
            "checkedAt": fact["checked_at"], "expiresAt": fact["expires_at"],
            "identityAttribute": "learningItemNumber", "operations": ["POST"],
            "attributes": fact["columns"][ROOT], "restAttributes": fact["parent_rest_attributes"],
            "activityContract": {"parentDiscriminator": ROOT, "discriminator": CHILD,
                "parentKey": "learningItemNumber", "localKey": "activityNumber",
                "parentKeyRole": "PARENT", "localKeyRole": "LOCAL", "operations": ["POST"],
                "attributes": fact["columns"][CHILD], "payloadFields": ["activityNumber"],
                "routingFields": [KEY], "importKey": KEY, "userKeyMappings": {ROOT: KEY, CHILD: KEY}}}
