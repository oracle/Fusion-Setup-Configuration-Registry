"""Draft Course activation snapshot and owner-evidence gate; never a writer."""
from copy import deepcopy
from urllib.parse import urlsplit

from catalog_access import assess_access, validate_envelope
from community_create_resolver import attributes, resource
from community_registration_contract import resolve_parent_post
import course_child_eligibility as children
import course_baseline as baseline

PROVIDER = children.PROVIDER
SOURCE = "course_activation_contract.collect_observation"


def collect_mapping(envelope, schema, registration, describe):
    """Only the sparse Course status PATCH, from current owner metadata."""
    resolve_parent_post(schema, registration, "learningCourses", "ORA_HCM_REST")
    root = resource(describe, "learningCourses")
    required = {"learningItemNumber", "learningItemStatus", "RestAction", "effectiveOf"}
    columns = list(schema.sections_by_discriminator["learningCourses"].attribute_names)
    keys = [a for a in schema.attributes["learningCourses"] if a.get("AttributeName") == "learningItemNumber"]
    registered = [a.get("AttributeName") for a in schema.attributes["learningCourses"]]
    status = attributes(root).get("learningItemStatus", {})
    if (schema.discriminator != "learningCourses" or schema.schema_source != "UCM_TEMPLATE"
            or registration.get("BusObjTopDiscriminator") != "learningCourses"
            or not required <= set(columns) or len(columns) != len(set(columns))
            or any(registered.count(k) != 1 for k in required - {"RestAction"})
            or len(keys) != 1 or keys[0].get("AttributeMapKeyReferenceType") != "LOCAL"
            or keys[0].get("AttributeType") != "ORA_SURROGATE_KEY"
            or status.get("type") != "string" or status.get("updatable") is not True or status.get("allowChanges") != "always"
            or not any(a.get("method") == "PATCH" and a.get("name") == "update" for a in root.get("item", {}).get("actions", []))):
        raise ValueError("Current sparse status PATCH mapping is incomplete")
    return {"businessObject": "learningCourses", "environment": envelope["binding"]["environment"],
            "evidenceRef": "course_activation_contract.collect_mapping", "checkedAt": envelope["checked_at"],
            "expiresAt": envelope["expires_at"], "identityAttribute": "learningItemNumber",
            "operations": ["PATCH"], "attributes": sorted(required)}


def applies(request):
    inputs = request.get("inputs", {})
    return (request.get("task") == "manage-courses" and request.get("execution_route", "data_loader") == "data_loader"
        and (request.get("operation") == "activate"
        or isinstance(inputs, dict) and inputs.get("learningItemStatus") == "ORA_ACTIVE"))


def target(request):
    inputs = request.get("inputs", {})
    if (request.get("operation") != "activate" or request.get("execution_route", "data_loader") != "data_loader"
            or not isinstance(inputs, dict)
            or set(inputs) - {"learningItemNumber", "learningItemStatus", "effectiveDateIntent"}
            or inputs.get("learningItemStatus", "ORA_ACTIVE") != "ORA_ACTIVE"):
        raise ValueError("Prepare activation separately as operation activate through Data Loader")
    values = [children.number(v) for v in (request.get("object_key"), inputs.get("learningItemNumber")) if v is not None]
    if not values or len(set(values)) != 1:
        raise ValueError("One exact target Course number is required")
    return values[0]


def collect_observation(request, envelope, reads, *, session=False, describe=None):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE, "complete": False, "options": []}
    try:
        number = target(request)
        if assess_access(request, envelope)["status"] != "satisfied":
            raise ValueError("Operation-specific activation permission is unverified")
        if any(request[k] != getattr(reads, k) for k in ("host", "environment", "runbook_ref")):
            raise ValueError("Activation reader target changed")
        from course_read_context import context, DatedReads
        fact['effective_date_context'] = context(request)
        if context(request) != 'current':
            reads = DatedReads(reads, context(request))
        course = children.resolve(reads, children.COURSES, number)
        if request.get('object_id') is not None and str(course.get('learningItemId')) != str(request['object_id']):
            raise ValueError('Course ID differs from the requested target')
        fact["course"] = {k: course.get(k) for k in children.IDENTITY_FIELDS}
        from course_field_update import PRESERVE
        if describe is not None:
            fact['preserved_fields'], fact['preservation_contract'] = baseline.capture(course, describe, PRESERVE)
            fact['preservation_complete'] = True
        else:
            fact['preserved_fields'] = {k: deepcopy(course[k]) for k in PRESERVE if k in course}
            fact['preservation_complete'] = all(k in course for k in PRESERVE)
        href = children.link(course, "child", children.COURSES, "activities")
        if urlsplit(href).path != urlsplit(children.link(course, "self", children.COURSES)).path + "/child/activities":
            raise ValueError("Course activity link differs from its item")
        memberships = reads.pages(href)
        numbers = [children.number(row.get("activityNumber")) for row in memberships]
        if len(numbers) != len(set(numbers)):
            raise ValueError("Ambiguous membership")
        fact["activityNumbers"] = numbers
        for member in memberships:
            item_type = member.get("learningItemType")
            if not isinstance(item_type, str) or not item_type or item_type in {"ORA_COURSE", "ORA_CLASS", "ORA_SPECIALIZATION"}:
                raise ValueError("Unsupported activity owner")
            kind = "event" if item_type == "ORA_EVENT" else "self_paced"
            children.access(request, envelope, kind)
            root = children.OWNERS[kind][0]
            identity = children.identity(children.resolve(reads, root, member["activityNumber"]), kind=kind, for_add=False)
            validator = (children.validate_session_membership_identity if session
                         else children.validate_membership_identity)
            validator(member, identity, kind)
            fact["options"].append({"kind": kind, "resource": root, "identity": identity})
        fact["complete"] = True
    except (ValueError, KeyError, TypeError, AttributeError):
        fact["collection_failure"] = "Activation identity, permission or complete membership readback is unresolved"
    return fact


def assess(request, fact, content=None, impact=None, now=None):
    def result(status, reason):
        return {"status": status, "reason": reason}
    try:
        number = target(request)
    except (ValueError, KeyError, TypeError) as exc:
        return result("unsupported", str(exc))
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
            or fact.get("source") != SOURCE or fact.get("complete") is not True or fact.get("collection_failure")):
        return result("unverified", "Read the exact Course and complete membership after association before activation")
    try:
        course = fact["course"]
        children.item_id(course["learningItemId"])
        if course["learningItemNumber"] != number or course["learningItemType"] != "ORA_COURSE":
            raise ValueError()
        if course["learningItemStatus"] != "ORA_DRAFT":
            return result("missing", "Only Draft to Active is supported; reconcile already-Active or other state without submitting")
        numbers, options = fact["activityNumbers"], fact["options"]
        if not isinstance(numbers, list) or len(numbers) != len(set(numbers)) or len(options) != len(numbers):
            raise ValueError()
        if request.get('object_id') is not None and str(course['learningItemId']) != str(request['object_id']):
            raise ValueError()
        if 'preservation_contract' in fact:
            from course_field_update import PRESERVE
            baseline.validate(fact.get('preserved_fields'), fact['preservation_contract'], PRESERVE)
            from course_read_context import context
            if fact.get('effective_date_context') != context(request):
                raise ValueError()
        for candidate, expected_number in zip(options, numbers):
            kind = candidate['kind']
            identity = children.identity(candidate['identity'], kind=kind, for_add=False)
            if identity['learningItemNumber'] != expected_number or candidate['resource'] != children.OWNERS[kind][0]:
                raise ValueError()
    except (ValueError, KeyError, TypeError, AttributeError):
        return result("unverified", "Require exact Draft Course identity, same-date baseline and complete supported membership")
    readiness = learner_readiness(request, fact, content, now)
    return {**result('satisfied', 'Draft-to-Active status-only update; identity and membership established'),
            'activation_eligibility': 'eligible', 'learner_readiness': readiness,
            'warnings': ([] if readiness == 'available' else
                ['Course activation does not establish learner readiness (' + readiness + '); children remain unchanged.'])}


def learner_readiness(request, fact, content=None, now=None):
    options = fact.get('options', [])
    if not options or all(o['identity'].get('learningItemStatus') != 'ORA_ACTIVE' for o in options):
        return 'unavailable'
    if not validate_envelope(request, content, now):
        return 'unknown'
    for option in options:
        identity, kind = option['identity'], option['kind']
        if identity['learningItemStatus'] != 'ORA_ACTIVE':
            continue
        matches = [o for o in content.get('options', []) if o.get('activityNumber') == identity['learningItemNumber']]
        if len(matches) != 1:
            continue
        owner = matches[0]
        if (not validate_envelope(request, owner, now) or owner.get('identity') != identity
                or owner.get('provider') != 'learning-catalog.' + children.OWNERS[kind][1] or not owner.get('source')):
            continue
        checks = owner.get('checks', [])
        if all(len([c for c in checks if c.get('name') == name and c.get('result') == 'pass' and c.get('evidence_ref')]) == 1
               for name in ('content_type_supported', 'content_usable', 'learner_available')):
            return 'available'
    return 'unknown'
