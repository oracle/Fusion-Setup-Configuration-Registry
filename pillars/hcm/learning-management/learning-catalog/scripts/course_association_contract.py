"""Course-owned association mapping and intent; no mutation or authorization."""
from copy import deepcopy

from catalog_access import binding, fingerprint, validate_envelope
from community_create_resolver import attributes, resource
from community_registration_contract import resolve_parent_post
import course_child_eligibility as children

ROOT = "learningCourses"
CHILD = "activities"
FIELDS = ("learningItemNumber", "activityNumber", "RestAction")
PROVIDER = children.PROVIDER
SOURCE = "course_association_contract.collect_observation"


def proposed_rows(request):
    target, rows = children.intent(request)
    if request.get("execution_route", "data_loader") != "data_loader" or request["operation"] != "update":
        raise ValueError("LC-ASSOCIATION: first create and verify the Draft Course; association uses Data Loader update preparation")
    if set(request["inputs"]) - {"learningItemNumber", "activities"}:
        raise ValueError("LC-ASSOCIATION: keep parent changes separate from association")
    errors = [children.row_error(row) for row in rows]
    if any(errors):
        raise ValueError("LC-ASSOCIATION: only existing SPL/Event additions and verified retained members are supported")
    numbers = [row["activityNumber"] for row in rows]
    if len(numbers) != len(set(numbers)):
        raise ValueError("Duplicate requested activity")
    additions = [{"learningItemNumber": target["number"], "activityNumber": row["activityNumber"],
                  "RestAction": "POST"} for row in rows if row["intent"] == "add"]
    if not additions:
        raise ValueError("No new activities to prepare")
    return additions


def collect_observation(envelope, schema, registration, describe):
    fact = {**{k: deepcopy(envelope[k]) for k in ("binding", "checked_at", "expires_at")},
            "provider": PROVIDER, "source": SOURCE}
    try:
        # Reuse the owner registration check, not a caller-supplied capability flag.
        resolve_parent_post(schema, registration, ROOT, "ORA_HCM_REST")
        if schema.discriminator != ROOT or schema.schema_source != "UCM_TEMPLATE":
            raise ValueError("Require the exact current Course UCM template")
        root = resource(describe, ROOT)
        child = root.get("children", {}).get(CHILD, {})
        if not any(a.get("name") == "create" and a.get("method") == "POST"
                   for a in child.get("collection", {}).get("actions", [])):
            raise ValueError("Course activities must advertise POST")
        component = schema.components[CHILD]
        if (component.get("BusObjFileDiscriminator") != CHILD
                or component.get("ParentBusObjFileDiscriminator") != ROOT
                or component.get("SupportedActionsCode") not in ("MERGE", "MERGE_DELETE")):
            raise ValueError("Activities ancestry or supported action is unresolved")
        roles = {}
        for section, field, expected in ((ROOT, "learningItemNumber", ("ORA_SURROGATE_KEY", "LOCAL")),
                (CHILD, "activityNumber", ("ORA_SURROGATE_KEY", "LOCAL")),
                (CHILD, "learningItemNumber", ("ORA_PARENT_SURROGATE_KEY", "PARENT"))):
            matches = [a for a in schema.attributes[section] if a.get("AttributeName") == field]
            if len(matches) != 1 or (matches[0].get("AttributeType"), matches[0].get("AttributeMapKeyReferenceType")) != expected:
                raise ValueError("Course LOCAL/PARENT key roles are unresolved")
            # Some targets expose these flags, others do not. Known contradictions block.
            if section == CHILD:
                attr = matches[0]
                excluded = attr.get("ExcludeInPayload")
                included = attr.get("IncludeInPayload")
                if field == "learningItemNumber" and (excluded in (False, "N", "false") or included in (True, "Y", "true")):
                    raise ValueError("Parent routing key is included in the REST payload")
                if field == "activityNumber" and (excluded in (True, "Y", "true") or included in (False, "N", "false")):
                    raise ValueError("Activity key is excluded from the REST payload")
            roles[section + "." + field] = list(expected)
        columns = {s: list(schema.sections_by_discriminator[s].attribute_names) for s in (ROOT, CHILD)}
        for section, required in ((ROOT, ("learningItemNumber", "RestAction")), (CHILD, FIELDS)):
            if len(columns[section]) != len(set(columns[section])) or not set(required) <= set(columns[section]):
                raise ValueError("Required Course/activity UCM columns are missing or ambiguous")
        attr = attributes(child).get("activityNumber", {})
        if (attr.get("type") != "string" or attr.get("creatable", attr.get("updatable")) is not True
                or attr.get("allowChanges") not in ("always", "inCreate")):
            raise ValueError("Activity number lacks create-writable Describe evidence")
        fact.update(columns=columns, key_roles=roles, parent_discriminator=ROOT,
                    operations=["POST"], payload_fields=["activityNumber"], routing_fields=["learningItemNumber"],
                    status="satisfied", payload_exclusion_verification="registration roles; deployed serialization requires live acceptance")
    except (ValueError, KeyError, TypeError, AttributeError):
        fact.update(status="unverified", reason="LC-ASSOCIATION: current registration, key roles or writable template contract is incomplete")
    return fact


def active_impact(request, membership, now=None, *, eligibility=None):
    """Assess additive association exposure; existing members are not learner usage.

    Eligible SPL additions have a source-backed no-reconciliation contract.
    Other activity edits, dependencies and explicit findings retain owner review.
    """
    import course_field_update as fields
    course, collections = membership['course'], membership['collections']
    course_id = children.item_id(course.get('learningItemId'))
    if (course_id != children.item_id(membership.get('learningItemId'))
            or request.get('object_id') is not None and course_id != children.item_id(request['object_id'])
            or course.get('learningItemNumber') != membership['learningItemNumber']
            or course.get('learningItemNumber') != request['object_key']
            or course.get('learningItemType') != 'ORA_COURSE'
            or course.get('learningItemStatus') != 'ORA_ACTIVE'):
        raise ValueError('LC-ASSOCIATION: impact must bind the exact Active Course')
    members = fields.page_items(collections['activities'])
    for member in members:
        children.item_id(member.get('learningItemId'))
    if ([children.number(r.get('activityNumber')) for r in members] != membership['activityNumbers']
            or len(members) != len(membership['activities'])
            or any(not {'activityNumber', 'learningItemId', 'learningItemType'} <= old.keys()
                   or any(current.get(k) != v for k, v in old.items())
                   for old, current in zip(membership['activities'], members))):
        raise ValueError('LC-ASSOCIATION: complete unchanged membership is required for impact')
    metrics = fields.page_items(collections['metrics'])
    if len(metrics) != 1 or children.item_id(metrics[0].get('learningItemId')) != course_id:
        raise ValueError('CRS-IMPACT: exact complete metrics required')
    counts = [fields.checker.integer_value(metrics[0].get(k)) for k in fields.METRICS]
    where_used = fields.page_items(collections['whereUsed'])
    if fields.page_items(collections['changeRequests']):
        raise ValueError('LC-RECONCILE: pending change requests require owner resolution')
    findings = membership.get('owner_findings', {})
    if any(counts) and not where_used and 'field_impact' not in findings:
        automatic = spl_addition_impact(request, membership, eligibility, now)
        if automatic is not None:
            findings = {'field_impact': automatic}
    if any(counts) or where_used or 'field_impact' in findings:
        return fields.impact(request, {'activities': [r['activityNumber'] for r in proposed_rows(request)]},
                             course, collections, findings, now)
    return 'verified_zero_usage_addition'


def spl_addition_impact(request, membership, eligibility, now=None):
    """Derive a field-specific finding from fresh eligible, unused SPL reads."""
    import self_paced_state as spl
    import course_field_update as fields
    if children.assess(request, eligibility, now)['status'] != 'satisfied':
        return None
    additions = [c for c in eligibility['candidates'] if c['intent']['intent'] == 'add']
    if not additions or any(c['intent']['kind'] != 'self_paced' for c in additions):
        return None
    for candidate in additions:
        if (candidate.get('parent_observed') is not True or any(candidate.get('parent', {}).values())
                or candidate['identity'].get('learningItemStatus') not in children.ASSOCIATION_STATUSES):
            raise ValueError('LC-ASSOCIATION: added SPL must have no parent and be Draft or Active')
        collections = candidate.get('impact_collections', {})
        metrics = spl.page_items(collections['metrics'])
        if (len(metrics) != 1 or children.item_id(metrics[0].get('learningItemId')) != candidate['identity']['learningItemId']
                or any(fields.checker.integer_value(metrics[0].get(k)) for k in spl.METRICS)
                or spl.page_items(collections['whereUsed']) or spl.page_items(collections['changeRequests'])):
            raise ValueError('LC-ASSOCIATION: added SPL has assignments, dependencies or pending changes')
    ref = 'references/spl-addition-impact.md'
    value = [r['activityNumber'] for r in proposed_rows(request)]
    return {'binding': binding(request), 'checked_at': eligibility['checked_at'], 'expires_at': eligibility['expires_at'],
        'provider': PROVIDER, 'source': 'reviewed_owner_evaluation', 'report_reference': ref,
        'baseline_fingerprint': fingerprint({'course': membership['course'], 'collections': membership['collections']}),
        'eligibility_fingerprint': fingerprint(eligibility),
        'fields': {'activities': {'value': value, 'result': 'pass', 'evidence_ref': ref,
            'checks': {name: {'result': 'pass', 'evidence_ref': ref} for name in ('history_preserved', 'no_reconciliation')}}}}


def assess(request, fact, eligibility=None, now=None):
    def result(status, reason):
        return {"status": status, "reason": reason}
    try:
        proposed_rows(request)
    except (ValueError, KeyError, TypeError) as exc:
        return result("unsupported", str(exc))
    expected = {ROOT + ".learningItemNumber": ["ORA_SURROGATE_KEY", "LOCAL"],
                CHILD + ".activityNumber": ["ORA_SURROGATE_KEY", "LOCAL"],
                CHILD + ".learningItemNumber": ["ORA_PARENT_SURROGATE_KEY", "PARENT"]}
    if (not validate_envelope(request, fact, now) or fact.get("provider") != PROVIDER
            or fact.get("source") != SOURCE or fact.get("status") != "satisfied"
            or fact.get("key_roles") != expected or fact.get("parent_discriminator") != ROOT
            or fact.get("operations") != ["POST"] or fact.get("payload_fields") != ["activityNumber"]
            or fact.get("routing_fields") != ["learningItemNumber"]):
        return result("unverified", "LC-ASSOCIATION: collect current Course activity mapping evidence")
    columns = fact.get("columns", {})
    if not isinstance(columns, dict) or any(not isinstance(columns.get(s), list) or any(not isinstance(v, str) for v in columns[s])
           or len(columns[s]) != len(set(columns[s])) or not set(required) <= set(columns[s])
           for s, required in ((ROOT, ("learningItemNumber", "RestAction")), (CHILD, FIELDS))):
        return result("unverified", "LC-ASSOCIATION: complete unique template columns are required")
    if children.assess(request, eligibility, now)["status"] != "satisfied":
        return result("unverified", "LC-ASSOCIATION: establish every addition and retained membership first")
    membership = eligibility.get('membership', {})
    if membership.get('learningItemStatus') not in ('ORA_DRAFT', 'ORA_ACTIVE'):
        return result('unverified', 'LC-ASSOCIATION: an existing Draft or Active Course is required')
    impact_basis = 'draft_addition'
    impact_review = None
    if membership['learningItemStatus'] == 'ORA_ACTIVE':
        try:
            if any(c['intent']['intent'] == 'add' and c['identity'].get('learningItemStatus') not in children.ASSOCIATION_STATUSES
                   for c in eligibility['candidates']):
                raise ValueError('LC-ASSOCIATION: Course additions require eligible Draft or Active activities')
            impact_basis = active_impact(request, membership, now, eligibility=eligibility)
            if impact_basis == 'verified_field_specific' and not membership.get('owner_findings', {}).get('field_impact'):
                impact_review = spl_addition_impact(request, membership, eligibility, now)
        except (ValueError, KeyError, TypeError, AttributeError) as exc:
            return result('unverified', str(exc))
    return {**result("satisfied", "Activity keys, full membership and applicable impact verified; exact child-byte validation and approval remain required"),
            'impact_basis': impact_basis, **({'impact_review': impact_review} if impact_review else {})}


def checker_contract(request, fact):
    """Course-local offline checker metadata; never a capability certificate."""
    return {"businessObject": ROOT, "environment": request["environment"], "evidenceRef": SOURCE,
            "checkedAt": fact["checked_at"], "expiresAt": fact["expires_at"],
            "identityAttribute": "learningItemNumber", "operations": ["POST"],
            "attributes": fact["columns"][ROOT],
            "activityContract": {"parentDiscriminator": ROOT, "discriminator": CHILD,
                "parentKey": "learningItemNumber", "localKey": "activityNumber",
                "parentKeyRole": "PARENT", "localKeyRole": "LOCAL", "operations": ["POST"],
                "attributes": fact["columns"][CHILD], "payloadFields": ["activityNumber"],
                "routingFields": ["learningItemNumber"]}}
