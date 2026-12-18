"""Draft/Active Public Course field PATCH preparation; shared reads only."""
from copy import deepcopy
from datetime import datetime, timezone
import importlib.util
from pathlib import Path
from urllib.parse import urlsplit, parse_qs

from catalog_access import assess_access, assess_scope, validate_envelope
from community_create_resolver import attributes, resource, resolve_lookup, ResolutionError, VERSION
from community_registration_contract import resolve_parent_post
import course_child_eligibility as children
import course_parent_create as parent
import course_fields as extended
import course_cap_replacement as cap_change
import course_private_cap as private_cap
import course_baseline as baseline

_spec = importlib.util.spec_from_file_location('_course_field_checker',
    Path(__file__).resolve().parents[1] / 'manage-courses/scripts/validate_course_contract.py')
checker = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(checker)
PROVIDER = children.PROVIDER
SOURCE = 'course_field_update.collect_observation'
ROOT = 'learningCourses'
FIELDS = extended.FIELDS | frozenset(('learningItemVisibility', cap_change.FIELD, 'learningItemFormat', checker.SHORT, checker.LONG,
                   *checker.EFFORT, *checker.CAPACITY, *checker.WAITLIST))
INVARIANTS = ('learningItemNumber', 'learningItemId', 'learningItemType', 'learningItemTitle',
              'learningItemStatus', 'learningItemVisibility', 'learningItemCatalogProfileNumber')
PRESERVE = tuple(sorted(FIELDS | set(INVARIANTS)))
LEGACY_PRESERVE = tuple(k for k in PRESERVE if k not in ('learningItemCompletionWorkflowEnabled',
    'learningItemSupportedEvents', 'learningItemCompletionSignalCondition'))
METRICS = ('activeCountLearners', 'completedCount', 'currentCountEnrollments', 'currentCountLearners',
           'preactiveCountLearners', 'futureCountLearners', 'inProgressCount', 'whereUsedCount',
           'waitlistedLearners', 'futureCountEnrollments')
LOOKUPS = {'learningItemVisibility': 'ORA_WLF_SS_LI_VISIBILITY', 'learningItemFormat': 'ORA_WLF_ELEARNING_TYPE',
           checker.CAPACITY[0]: 'YES_NO', checker.WAITLIST[0]: 'YES_NO',
           checker.WAITLIST[1]: 'YES_NO', checker.WAITLIST[3]: 'ORA_WLF_EVENT_WAITLIST_RULE'}


def applies(request):
    """No scope flag can hide parent field intent, including mixed requests."""
    if request.get('task') != 'manage-courses' or request.get('operation') == 'read':
        return False
    inputs = request.get('inputs')
    # Creates retain their existing routes, whose artifact checker has wire guards.
    if request.get('operation') in ('create', 'copy'):
        return False
    if isinstance(inputs, dict) and (FIELDS & inputs.keys()):
        return True
    if request.get('operation') != 'update':
        return False
    # Preserve explicit child-only updates. Extra/malformed parent intent must fail.
    return (not isinstance(inputs, dict) or not children.applies(request)
            or bool(set(inputs) - {'learningItemNumber', 'activities'}))


class NoCourseChanges(ValueError):
    pass


def proposed(request, baseline=None):
    private_cap.narrow(request, baseline)
    inputs = request.get('inputs')
    if (request.get('operation') != 'update' or request.get('execution_route', 'data_loader') != 'data_loader'
            or not isinstance(inputs, dict) or set(inputs) - FIELDS - {'learningItemNumber', 'effectiveDateIntent', extended.INTENT}
            or not (FIELDS | {extended.INTENT}).intersection(inputs) or children.applies(request)
            or any(k in request for k in ('rows', 'activityRows', 'children', 'child', 'offerings', 'offering_and_relationship_plan'))):
        raise ValueError('Only one sparse parent field update is supported; separate lifecycle, children and other fields')
    numbers = [children.number(v) for v in (request.get('object_key'), inputs.get('learningItemNumber')) if v is not None]
    if not numbers or len(set(numbers)) != 1:
        raise ValueError('One exact Course number is required')
    children.item_id(request.get('object_id'))
    if not isinstance(request.get('row_id'), str) or not request['row_id'].strip():
        raise ValueError('One retained row ID is required')
    changes = {k: v for k, v in inputs.items() if k in FIELDS}
    normalized, _ = extended.normalized(inputs, baseline)
    changes.update(normalized)
    for key, value in changes.items():
        if value is None or isinstance(value, str) and not value.strip():
            raise ValueError('Explicit null/blank clearing is unsupported: ' + key)
        if key in checker.NUMERIC_FIELDS:
            checker.integer_value(value)
        elif not isinstance(value, str) or any(c in value for c in '|\r\n\x00'):
            raise ValueError('Exact nonblank scalar field text is required: ' + key)
    if 'learningItemVisibility' in changes and changes['learningItemVisibility'] not in ('PUBLIC', 'PRIVATE'):
        raise ValueError('Course visibility must be PUBLIC or PRIVATE')
    if 'learningItemFormat' in changes and changes['learningItemFormat'] != 'ORA_COURSE':
        raise ValueError('Only target-confirmed ORA_COURSE format is supported')
    if cap_change.FIELD in changes:
        extended.scalar(cap_change.FIELD, changes[cap_change.FIELD])
        if baseline is not None and changes[cap_change.FIELD] == baseline.get(cap_change.FIELD):
            changes.pop(cap_change.FIELD)
    dates = [v for v in (inputs.get('effectiveDateIntent'), request.get('effective_date_intent'), request.get('effectiveDateIntent')) if v is not None]
    dates = ['current' if v == 'today' else v for v in dates]
    if dates and any(v != dates[0] for v in dates):
        raise ValueError('Conflicting effective-date intent')
    date = dates[0] if dates else 'current'
    instruction, _ = checker.effective_instruction(date)
    if not changes:
        raise NoCourseChanges('CAP already set; no Course update is needed')
    return {'learningItemNumber': numbers[0], 'RestAction': 'PATCH', 'effectiveOf': instruction,
            **{k: str(v) for k, v in changes.items()}}


def effective_date(request):
    dates = [v for v in (request.get('inputs', {}).get('effectiveDateIntent'), request.get('effective_date_intent'),
                        request.get('effectiveDateIntent')) if v is not None]
    return ('current' if dates[0] == 'today' else dates[0]) if dates else 'current'


def page_items(pages):
    if not isinstance(pages, list) or not 1 <= len(pages) <= 20:
        raise ValueError('Complete bounded pages required')
    rows = []
    for index, page in enumerate(pages):
        if (not isinstance(page, dict) or not isinstance(page.get('items'), list)
                or any(not isinstance(r, dict) for r in page['items'])
                or type(page.get('hasMore')) is not bool or type(page.get('offset')) is not int
                or page['offset'] != len(rows) or type(page.get('count')) is not int
                or page['count'] != len(page['items']) or not 0 <= page['count'] <= 100
                or type(page.get('limit')) is not int or page['limit'] != 100
                or page['hasMore'] and not page['items']
                or index < len(pages)-1 and not page['hasMore']):
            raise ValueError('Incomplete or inconsistent pagination')
        rows.extend(page['items'])
    if pages[-1]['hasMore']:
        raise ValueError('Page budget exhausted')
    return rows


def pages(reads, href, fields=None):
    result, offset = [], 0
    for _ in range(20):
        page = reads.get(href, {'offset': str(offset), 'limit': '100'})
        clean = {k: deepcopy(page.get(k)) for k in ('items', 'offset', 'count', 'limit', 'hasMore')}
        if isinstance(clean['items'], list) and fields is not None:
            clean['items'] = [{k: r[k] for k in fields if k in r} if isinstance(r, dict) else r for r in clean['items']]
        result.append(clean)
        # Validate each page before reading the next; only terminal hasMore differs.
        probe = deepcopy(result); probe[-1]['hasMore'] = False
        page_items(probe)
        if page.get('hasMore') is False:
            page_items(result)
            return result
        if page.get('hasMore') is not True or not page['items']:
            break
        offset += len(page['items'])
    raise ValueError('Incomplete bounded collection')


def child_href(course, name):
    href = children.link(course, 'child', children.COURSES, name)
    if urlsplit(href).path != urlsplit(children.link(course, 'self', children.COURSES)).path + '/child/' + name:
        raise ValueError('Child link differs from exact Course item')
    return href


def lookup_type(root, field):
    if field in LOOKUPS:
        return LOOKUPS[field]
    paths = attributes(root).get(field, {}).get('lov', {}).get('lovResourcePath', [])
    from urllib.parse import unquote
    if len(paths) != 1 or paths[0].get('resource') != 'commonLookupsLOV':
        raise ValueError('CRS-LOOKUP: current lookup type unresolved: ' + field)
    query = parse_qs(unquote(paths[0].get('filter', '')).lstrip('?'))
    finder = query.get('finder', [])
    prefix = 'LookupTypeFinder;LookupType='
    if len(finder) != 1 or not finder[0].startswith(prefix):
        raise ValueError('CRS-LOOKUP: current lookup finder unresolved: ' + field)
    value = finder[0][len(prefix):]
    if not value or any(not (c.isascii() and (c.isalnum() or c == '_')) for c in value):
        raise ValueError('CRS-LOOKUP: unsafe lookup type')
    return value


def lookup_href(request, root, field):
    attr = attributes(root).get(field, {})
    lov = attr.get('lov', {})
    if {'source': 'LookupCode', 'target': field} not in lov.get('attributeMap', []):
        raise ValueError('Field LOV mapping is unavailable: ' + field)
    links = [l for l in root.get('item', {}).get('links', []) if l.get('rel') == 'lov' and l.get('name') == lov.get('childRef')]
    typ = lookup_type(root, field)
    if not links and lov.get('lovResourcePath'):
        # Describe advertises the canonical commonLookupsLOV path, not an UI URL.
        links = [{'href': request['host'] + f'/fscmRestApi/resources/{VERSION}/commonLookupsLOV?finder=LookupTypeFinder;LookupType=' + typ}]
    if len(links) != 1:
        raise ValueError('Exactly one returned field LOV link required: ' + field)
    href = links[0]['href']; url, host = urlsplit(href), urlsplit(request['host'])
    if (url.scheme != 'https' or url.hostname != host.hostname or (url.port or 443) != (host.port or 443)
            or url.username or url.password or url.fragment
            or url.path != f'/fscmRestApi/resources/{VERSION}/commonLookupsLOV'
            or parse_qs(url.query) != {'finder': ['LookupTypeFinder;LookupType=' + typ]}):
        raise ValueError('Returned LOV contract differs from supported Course field')
    return href


def collect_mapping(request, envelope, schema, registration, describe, baseline=None):
    payload = proposed(request, baseline)
    resolve_parent_post(schema, registration, ROOT, 'ORA_HCM_REST')
    root = resource(describe, ROOT); attrs = attributes(root)
    columns = list(schema.sections_by_discriminator[ROOT].attribute_names)
    registered = schema.attributes[ROOT]
    keys = [a for a in registered if a.get('AttributeName') == 'learningItemNumber']
    names = [a.get('AttributeName') for a in registered]
    if (schema.discriminator != ROOT or schema.schema_source != 'UCM_TEMPLATE'
            or registration.get('BusObjTopDiscriminator') != ROOT
            or len(columns) != len(set(columns)) or not set(payload) <= set(columns)
            or any(names.count(k) != 1 for k in set(payload) - {'RestAction'})
            or len(keys) != 1 or keys[0].get('AttributeMapKeyReferenceType') != 'LOCAL'
            or keys[0].get('AttributeType') != 'ORA_SURROGATE_KEY'
            or not any(a.get('method') == 'PATCH' and a.get('name') == 'update' for a in root.get('item', {}).get('actions', []))):
        raise ValueError('Current sparse PATCH registration, number or effectiveOf mapping unavailable')
    for key in set(payload) & FIELDS:
        if sum(a.get('name') == key for a in root.get('attributes', [])) != 1:
            raise ValueError('CRS-MAPPING: ambiguous field metadata: ' + key)
        attr = attrs.get(key, {})
        if attr.get('updatable') is not True or attr.get('allowChanges') != 'always':
            raise ValueError('Current field writability unresolved: ' + key)
        if key in checker.NUMERIC_FIELDS and not (attr.get('type') == 'integer' or attr.get('type') == 'string' and attr.get('format') == 'BigInt'):
            raise ValueError('Numeric field metadata differs: ' + key)
        if key in extended.FIELDS or key == cap_change.FIELD:
            extended.metadata(key, payload[key], attr, 'PATCH')
        elif key not in checker.NUMERIC_FIELDS and attr.get('type') != 'string':
            raise ValueError('Text field metadata differs: ' + key)
    for key in FIELDS & set(payload):
        registered_attr = next(a for a in registered if a.get('AttributeName') == key)
        if registered_attr.get('DataLength') is not None:
            attrs[key] = {**attrs[key], 'loaderLength': registered_attr['DataLength']}
    return {'businessObject': ROOT, 'environment': request['environment'], 'evidenceRef': 'course_field_update.collect_mapping',
            'checkedAt': envelope['checked_at'], 'expiresAt': envelope['expires_at'], 'identityAttribute': 'learningItemNumber',
            'operations': ['PATCH'], 'attributes': columns, 'restAttributes': {k: attrs[k] for k in FIELDS if k in attrs}}


def lookup_values(payload, course, root=None):
    affected = set(payload)
    for group in (*checker.FIELD_GROUPS, *extended.GROUPS):
        if set(group) & payload.keys():
            affected.update(group)
    known = set(LOOKUPS)
    if root is not None:
        known.update(k for k, a in attributes(root).items() if k != cap_change.FIELD and a.get('lov', {}).get('lovResourcePath'))
    return {k: payload.get(k, course.get(k)) for k in affected & known
            if payload.get(k, course.get(k)) is not None}


def collect_observation(request, envelope, schema, registration, describe, reads, now=None):
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': PROVIDER, 'source': SOURCE, 'complete': False}
    try:
        parent.require_reads(request, envelope, reads, now)
        if assess_access(request, envelope, now)['status'] != 'satisfied':
            raise ValueError('Operation-specific update access required')
        target = request.get('object_key') or request.get('inputs', {}).get('learningItemNumber')
        course_reads = reads
        from course_read_context import context, DatedReads
        fact['effective_date_context'] = context(request)
        if fact['effective_date_context'] != 'current':
            course_reads = DatedReads(reads, fact['effective_date_context'])
        course = children.resolve(course_reads, children.COURSES, target)
        fact['course'], fact['preservation_contract'] = baseline.capture(course, describe, PRESERVE)
        private_cap.narrow(request, course)
        if cap_change.applies(request):
            fact.update(cap_replacement=cap_change.collect(request, envelope, reads),
                        owner_findings={k: deepcopy(v) for k, v in envelope.get('foundations', {}).items()
                            if k == 'cap_replacement_access'})
        payload = proposed(request, course)
        contract = collect_mapping(request, envelope, schema, registration, describe, course)
        fact.update(payload=payload, loaderContract=contract,
                    collections={}, lookups={}, owner_findings={k: deepcopy(v) for k, v in envelope.get('foundations', {}).items()
                        if k in ('field_references', 'field_impact', 'field_semantics', 'cap_replacement_access')})
        if private_cap.private(course):
            fact['private_metadata_fingerprint'] = private_cap.metadata(schema, registration, describe)
            fact['private_cap_qualification'] = private_cap.qualification(request, fact, now)
        fact['instructor_delta'] = extended.normalized(request['inputs'], course)[1]
        for name in ('activities', 'whereUsed', 'changeRequests', 'metrics'):
            fields = ('learningItemId', *METRICS) if name == 'metrics' else None
            fact['collections'][name] = pages(course_reads, child_href(course, name), fields)
        if 'learningItemTitle' in payload:
            parent.verify_describe(describe)
            fact['title_pages'] = parent.search(reads, payload['learningItemTitle'])
        cache = {}
        root = resource(describe, ROOT)
        for field in sorted(lookup_values(payload, course, root)):
            href = lookup_href(request, root, field)
            typ = lookup_type(root, field)
            definition = f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes'
            if href not in cache:
                cache[href] = pages(reads, href, ('LookupCode', 'LookupType'))
                cache[definition] = pages(reads, definition, ('LookupCode', 'EnabledFlag', 'StartDateActive', 'EndDateActive'))
            fact['lookups'][field] = {'href': href, 'type': typ, 'definition_href': definition, 'pages': cache[href], 'definitions': cache[definition]}
        fact['complete'] = True
    except NoCourseChanges:
        fact.update(complete=True, no_changes=True)
    except (ValueError, ResolutionError, KeyError, TypeError, AttributeError) as exc:
        fact['reason'] = str(exc)
    return fact


def assess(request, fact, now=None):
    try:
        payload = proposed(request, (fact or {}).get('course'))
        if (not validate_envelope(request, fact, now) or fact.get('provider') != PROVIDER or fact.get('source') != SOURCE
                or fact.get('complete') is not True or fact.get('reason') or fact.get('payload') != payload):
            raise ValueError('Collect fresh request-bound field update snapshot; ' + str((fact or {}).get('reason', 'incomplete evidence')))
        course = fact['course']
        if 'learningItemTitle' in payload:
            matches = parent.page_rows(fact.get('title_pages'), payload['learningItemTitle'])
            if any(children.item_id(r['learningItemId']) != children.item_id(request['object_id']) for r in matches):
                raise ValueError('CRS-TITLE-COLLISION: another Course already has this title')
        baseline.validate(course, fact.get('preservation_contract'), LEGACY_PRESERVE)
        if (course['learningItemNumber'] != payload['learningItemNumber']
                or children.item_id(course['learningItemId']) != children.item_id(request['object_id'])
                or course['learningItemType'] != 'ORA_COURSE' or course['learningItemStatus'] not in ('ORA_DRAFT', 'ORA_ACTIVE')
                or course['learningItemVisibility'] not in ('PUBLIC', 'PRIVATE') or course['learningItemCatalogProfileNumber'] != request.get('cap_number')):
            raise ValueError('Require the exact Draft/Active Course ID, number and existing CAP')
        if cap_change.applies(request):
            validate_date_context(request, fact)
            cap_change.summary(request, fact, now)
        private_cap.assess(request, fact, now)
        impact(request, payload, course, fact['collections'], fact.get('owner_findings', {}), now)
        contract = fact['loaderContract']
        if (contract.get('evidenceRef') != 'course_field_update.collect_mapping' or contract.get('environment') != request['environment']
                or contract.get('operations') != ['PATCH'] or contract.get('checkedAt') != fact['checked_at']
                or contract.get('expiresAt') != fact['expires_at'] or not set(payload) <= set(contract.get('attributes', []))):
            raise ValueError('Current exact PATCH mapping required')
        row = {'payload': payload, 'baseline': course, 'descriptionIntent': {k: payload[k] for k in (checker.SHORT, checker.LONG) if k in payload}}
        if 'offeringDefaults' in request:
            row['offeringDefaults'] = request['offeringDefaults']
        issues = checker.check_submitted_fields(row, contract) + checker._description_issues(row, contract)
        for key in set(payload) & FIELDS:
            attr = contract['restAttributes'].get(key, {})
            if key in extended.FIELDS or key == cap_change.FIELD:
                extended.metadata(key, payload[key], attr, 'PATCH')
            for limit_key in (() if key in extended.FIELDS else ('maxLength', 'precision', 'loaderLength')):
                if limit_key in attr and len(payload[key]) > checker.integer_value(attr[limit_key]):
                    issues.append('FIELD_TARGET_LIMIT:' + key)
        if issues:
            raise ValueError('; '.join(issues))
        extended.validate_groups(payload, course)
        root = {'attributes': list(contract['restAttributes'].values())}
        lookup_fields = lookup_values(payload, course, root)
        refs = extended.references(payload, course)
        refs.update({k: [payload[k]] for k in extended.CODES & payload.keys() if k not in lookup_fields})
        extended.owner_checks(request, fact.get('owner_findings'), 'field_references', refs, now)
        semantics = extended.semantics(payload)
        extended.owner_checks(request, fact.get('owner_findings'), 'field_semantics', semantics, now)
        from catalog_access import fingerprint
        for name, expected in (('field_references', refs), ('field_semantics', semantics)):
            if expected and fact['owner_findings'][name].get('baseline_fingerprint') != fingerprint(course):
                raise ValueError('CRS-' + name.upper() + ': findings must bind the current Course baseline')
        today = (now or datetime.now(timezone.utc)).date()
        for field, expected in lookup_fields.items():
            observation = fact['lookups'][field]
            # Rebuild the metadata link check from retained exact field attribute.
            root = {'attributes': [contract['restAttributes'][field]], 'item': {'links': [
                {'rel': 'lov', 'name': contract['restAttributes'][field]['lov'].get('childRef'), 'href': observation['href']}]}}
            lookup_href(request, root, field)
            typ = lookup_type(root, field)
            if observation['definition_href'] != f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes':
                raise ValueError('Lookup definition binding differs')
            candidates = page_items(observation['pages'])
            exact = [r for r in candidates if r.get('LookupCode') == expected]
            if len(exact) != 1 or exact[0].get('LookupType') != typ:
                raise ValueError('Exact lookup value missing or ambiguous: ' + field)
            resolve_lookup(page_items(observation['definitions']), expected=expected, today=today)
        return {'status': 'satisfied', 'reason': 'Exact baseline, field-specific impact, current mappings and references verified'}
    except (ValueError, ResolutionError, KeyError, TypeError, AttributeError) as exc:
        return {'status': 'unverified', 'reason': str(exc)}


def checker_input(request, fact, now=None):
    result = assess(request, fact, now)
    if result['status'] != 'satisfied':
        raise ValueError(result['reason'])
    payload = proposed(request, fact['course'])
    row = {'rowId': request['row_id'], 'payload': payload, 'baseline': deepcopy(fact['course']),
           'effectiveDateIntent': effective_date(request),
           'descriptionIntent': {k: payload[k] for k in (checker.SHORT, checker.LONG) if k in payload}}
    if 'offeringDefaults' in request:
        row['offeringDefaults'] = deepcopy(request['offeringDefaults'])
    return {'rows': [row], 'loaderContract': deepcopy(fact['loaderContract']),
            'instructorDelta': deepcopy(fact.get('instructor_delta'))}


def impact(request, payload, course, collections, findings, now=None):
    from catalog_access import fingerprint
    members = {n: page_items(collections[n]) for n in ('activities', 'whereUsed', 'changeRequests')}
    metrics = page_items(collections['metrics'])
    if len(metrics) != 1 or children.item_id(metrics[0].get('learningItemId')) != children.item_id(course['learningItemId']):
        raise ValueError('CRS-IMPACT: exact complete metrics required')
    counts = [checker.integer_value(metrics[0].get(k)) for k in METRICS]
    if members['changeRequests']:
        raise ValueError('LC-RECONCILE: pending change requests require owner resolution')
    administrative = set(payload) - {'RestAction', 'effectiveOf', 'learningItemNumber'} <= {cap_change.FIELD, 'learningItemVisibility'}
    if administrative:
        return 'administrative_change_no_assignment_reconciliation'
    if any(counts) or members['activities'] or members['whereUsed']:
        expected = {k: v for k, v in payload.items() if k not in ('RestAction', 'effectiveOf', 'learningItemNumber')}
        extended.owner_checks(request, findings, 'field_impact', expected, now)
        if findings['field_impact'].get('baseline_fingerprint') != fingerprint({'course': course, 'collections': collections}):
            raise ValueError('CRS-IMPACT: findings must bind this exact baseline and metrics')
    return 'verified_zero' if not any(counts) and not any(members.values()) else 'verified_field_specific'


def no_change_result(request, evidence, now=None):
    """Only a fresh exact same-CAP baseline can finish without opening Core."""
    fact = evidence.get('foundations', {}).get('field_update_snapshot', {})
    if not fact.get('no_changes'):
        return None
    if (not validate_envelope(request, evidence, now) or not validate_envelope(request, fact, now)
            or fact.get('source') != SOURCE or fact.get('provider') != PROVIDER
            or fact.get('complete') is not True or fact.get('reason')):
        raise ValueError('CRS-CAP: refresh the no-change Course observation')
    course = fact['course']
    baseline.validate(course, fact.get('preservation_contract'), LEGACY_PRESERVE)
    if (course.get('learningItemNumber') != request.get('object_key')
            or str(course.get('learningItemId')) != str(request.get('object_id'))
            or course.get('learningItemType') != 'ORA_COURSE' or course.get('learningItemVisibility') not in ('PUBLIC', 'PRIVATE')
            or course.get('learningItemStatus') not in ('ORA_DRAFT', 'ORA_ACTIVE')
            or course.get(cap_change.FIELD) != request.get('cap_number')):
        raise ValueError('CRS-CAP: exact Draft/Active Course baseline required')
    access = assess_access(request, evidence, now)
    if assess_scope(request, access, evidence.get('cap'), evidence.get('object_access'), now)['status'] != 'satisfied':
        raise ValueError('CRS-CAP: current Course access is unresolved')
    private_cap.narrow(request, course)
    validate_date_context(request, fact)
    delta = cap_change.summary(request, fact, now)
    try:
        proposed(request, course)
    except NoCourseChanges:
        return {'state': 'no_changes', 'message': 'CAP already set; no Course update submitted.', 'capChange': delta}
    raise ValueError('CRS-CAP: retained no-change observation differs from requested fields')


def validate_date_context(request, fact):
    from course_read_context import context
    if fact.get('effective_date_context') != context(request):
        raise ValueError('CRS-CAP: baseline comparison requires the matching effective-date context')
