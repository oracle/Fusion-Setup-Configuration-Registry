"""Request-bound SPL snapshots and sparse payloads using existing owner readers.

Prepare supported creates, Draft activation, sparse maintenance and bounded
immediate deactivation. Other operations fail without REST fallback.
"""
from copy import deepcopy
import csv
from datetime import datetime, timezone
import hashlib
import importlib.util
from pathlib import Path
import time
import zipfile
from urllib.parse import urlsplit

from catalog_access import assess_access, binding, fingerprint, validate_envelope
from community_create_resolver import attributes, resource, VERSION, ResolutionError
from community_registration_contract import resolve_parent_post
from course_child_eligibility import number, item_id, link
from course_field_update import page_items
import self_paced_content_contract as content
import self_paced_fields as fields
import self_paced_registration as registration_contract
import self_paced_create_linkage as create_linkage
import self_paced_search as catalog_search
import self_paced_cap_replacement as cap_replacement
import self_paced_deactivation as deactivation

ROOT = content.ROOT
PATH = '/hcmRestApi/resources/' + VERSION + '/' + ROOT
PROVIDER = content.PROVIDER
SOURCE = 'self_paced_state.collect_observation'
CHILDREN = ('content', 'metrics', 'whereUsed', 'changeRequests', 'messages', 'userActionHints',
            'learningItemDFF', 'assets', 'relatedMaterials')
IDENTITY = ('learningItemNumber', 'learningItemId', 'learningItemType', 'learningItemStatus',
            'learningItemVisibility', 'learningItemCatalogProfileNumber', 'learningItemDraftExists',
            'learningItemPublishedExists')
PRESERVE = fields.FIELDS | set(IDENTITY) | {'learningItemParentNumber', 'learningItemProvider', 'learningItemProviderType'}
METRICS = ('activeCountLearners', 'completedCount', 'currentCountEnrollments', 'currentCountLearners',
           'preactiveCountLearners', 'futureCountLearners', 'inProgressCount', 'whereUsedCount',
           'waitlistedLearners', 'futureCountEnrollments')
SPEC = importlib.util.spec_from_file_location('_spl_write_checker',
    Path(__file__).resolve().parents[1] / 'manage-self-paced-learning/scripts/validate_write_contract.py')
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


def applies(request):
    return request.get('task') == 'manage-self-paced-learning' and request.get('operation') != 'read'


def normalized_inputs(request):
    """Map description intake without changing the retained, bound intent."""
    values = deepcopy(request.get('inputs'))
    if not isinstance(values, dict):
        raise ValueError('SPL-INPUT: explicit input mapping required')
    names = {'description', checker.LONG, checker.SHORT, checker.PLAIN}
    intent = {k: v for k, v in values.items() if k in names}
    mapped = checker.description_values(intent, request.get('plainDescriptionRemap'))
    return {**{k: v for k, v in values.items() if k not in names}, **mapped}


def proposed(request, *, require_resolved_identity=True, verify_content=True, now=None):
    if verify_content and request.get('intake_reference_version') == 1:
        from self_paced_references import validate_resolution
        validate_resolution(request, now=now)
    inputs = normalized_inputs(request)
    from self_paced_visibility import validate as validate_visibility
    validate_visibility(request)
    import_linkage = create_linkage.selected(request)
    operation = request.get('operation')
    if (operation not in ('create', 'update', 'activate', 'deactivate') or request.get('execution_route', 'data_loader') != 'data_loader'
            or not isinstance(inputs, dict) or not request.get('row_id')
            or request.get('dff_values') or any(request.get(k) for k in ('rows', 'children', 'child'))):
        raise ValueError('SPL-SCOPE: use one supported create, scalar update, Draft activation or immediate deactivation')
    create = operation == 'create'
    allowed = fields.FIELDS | {'learningItemNumber', 'effectiveDateIntent', cap_replacement.FIELD}
    if create:
        allowed |= {'learningItemType', 'learningItemTypeIntent', 'learningItemStatus', 'learningItemVisibility',
                    'learningItemCatalogProfileNumber', 'learningItemParentNumber', 'application_navigation_url'} | content.CONTENT_KEYS | content.OPTIONS
        if import_linkage:
            allowed.add(create_linkage.KEY)
    if operation == 'activate':
        allowed = {'learningItemNumber', 'learningItemStatus', 'effectiveDateIntent'}
    if operation == 'deactivate':
        allowed = {'learningItemNumber', 'effectiveDateIntent'} | deactivation.FIELDS
    if set(inputs) - allowed:
        raise ValueError('SPL-SCOPE: separate unsupported fields, lifecycle or child changes')
    keys = [number(v) for v in (request.get('object_key'), inputs.get('learningItemNumber')) if v is not None]
    generated = create_linkage.generated(request)
    if not keys and create and not generated:
        raise ValueError('SPL-GENERATED-IDENTITY: Generated by Fusion is valid intent; initialize the request with self_paced_create_linkage before snapshot collection. Missing initialization is not a capability failure; do not substitute a custom number')
    if not generated and (not keys or len(set(keys)) != 1):
        raise ValueError('SPL-IDENTITY: one consistent exact number is required for explicit-number or existing-item work')
    if not create and require_resolved_identity:
        item_id(request.get('object_id'))
    if create and (inputs.get('learningItemTitle') is None or
                   isinstance(inputs.get('learningItemTitle'), str) and not inputs['learningItemTitle'].strip()):
        raise ValueError('SPL-CREATE: required input learningItemTitle is missing or blank')
    payload = {'RestAction': 'POST' if create else 'PATCH'}
    if not generated:
        payload['learningItemNumber'] = keys[0]
    payload.update({k: fields.scalar(k, v) for k, v in inputs.items() if k in fields.FIELDS})
    if create:
        if 'evaluation' in inputs:
            from self_paced_evaluation import intent as evaluation_intent
            evaluation_intent(request)
        from self_paced_workflow import publication_status
        publication_status(request)
        allowed_statuses = ('ORA_DRAFT', 'ORA_ACTIVE')
        if inputs.get('learningItemStatus') not in allowed_statuses:
            raise ValueError('SPL-LIFECYCLE: explicit Active or Draft creation status required')
        for k in ('learningItemType', 'learningItemStatus', 'learningItemVisibility', 'learningItemCatalogProfileNumber', 'learningItemParentNumber'):
            if k in inputs:
                payload[k] = fields.scalar(k, inputs[k])
        required = checker.CREATE_REQUIRED - ({'learningItemNumber'} if generated else set())
        if not required <= payload.keys():
            raise ValueError('SPL-CREATE: complete parent inputs required')
        if content.binary_applies(request) and 'learningItemSupportedLanguages' not in payload:
            raise ValueError('SPL-BINARY: instruction language is required for uploaded files')
        from self_paced_visibility import validate as validate_visibility
        validate_visibility(request)
        if 'effectiveDateIntent' in inputs:
            raise ValueError('SPL-DATE: create does not accept effectiveOf')
        if verify_content:
            content.intent(request)
    else:
        if cap_replacement.FIELD in inputs:
            payload[cap_replacement.FIELD] = fields.scalar(cap_replacement.FIELD, inputs[cap_replacement.FIELD])
        payload['effectiveOf'] = checker.effective_instruction(inputs.get('effectiveDateIntent'))[0]
        if operation == 'activate':
            if inputs.get('learningItemStatus', 'ORA_ACTIVE') != 'ORA_ACTIVE':
                raise ValueError('SPL-TRANSITION: only Draft to Active is prepared')
            payload['learningItemStatus'] = 'ORA_ACTIVE'
        elif operation == 'deactivate':
            payload.update(deactivation.payload(request))
        elif not (fields.FIELDS | {cap_replacement.FIELD}) & payload.keys():
            raise ValueError('SPL-UPDATE: at least one explicit scalar change required')
    return payload


def require_reads(request, envelope, reads, now=None):
    if not validate_envelope(request, envelope, now) or any(request[k] != getattr(reads, k) for k in ('environment', 'host', 'runbook_ref')):
        raise ValueError('SPL-READ: fresh authorization and exact configured target required')
    read_request = {**request, 'operation': 'read'}
    if assess_access(read_request, {**envelope, 'binding': binding(read_request)}, now)['status'] != 'satisfied':
        raise ValueError('SPL-READ: independent read access required')


def pages(reads, href, query=None, *, clock=time.monotonic):
    """Retain count/offset/hasMore evidence; no absence inferred from partial pages."""
    result, offset, started = [], 0, clock()
    for _ in range(20):
        if clock() - started >= 60:
            raise ValueError('SPL-PAGES: read time budget exhausted')
        page = reads.get(href, {**(query or {}), 'offset': str(offset), 'limit': '100'})
        if clock() - started >= 60:
            raise ValueError('SPL-PAGES: read time budget exhausted')
        result.append({k: deepcopy(page.get(k)) for k in ('items', 'count', 'offset', 'limit', 'hasMore')})
        probe = deepcopy(result); probe[-1]['hasMore'] = False
        if type(page.get('hasMore')) is not bool or page['hasMore'] and not page.get('items'):
            raise ValueError('SPL-PAGES: incomplete page')
        page_items(probe)
        if page['hasMore'] is False:
            page_items(result)
            return result
        offset += len(page['items'])
    raise ValueError('SPL-PAGES: page budget exhausted')


def returned(reads, item, rel, name=None):
    href = link(item, rel, PATH, name)
    url, host = urlsplit(href), urlsplit(reads.host)
    if (url.netloc and (url.scheme, url.hostname, url.port or 443) != (host.scheme, host.hostname, host.port or 443)
            or url.username or url.password or url.fragment or url.query):
        raise ValueError('SPL-LINK: returned link leaves the exact owner target')
    if rel == 'child' and url.path != urlsplit(link(item, 'self', PATH)).path + '/child/' + name:
        raise ValueError('SPL-LINK: child is not beneath the selected parent')
    return href


class TitleSearchUnavailable(ValueError):
    """An empty unqualified query is not evidence of item absence."""


def search(reads, title, describe, *, control_number=None):
    root = resource(describe, ROOT)
    if attributes(root).get('learningItemTitle', {}).get('queryable') is not True:
        raise ValueError('SPL-TITLE: current target must advertise queryable title')
    # Do not invent escaping unsupported by the owner contract.
    if not isinstance(title, str) or not title.strip() or any(c in "'\\" or ord(c) < 32 for c in title):
        raise ValueError('SPL-TITLE: exact query-safe title required; use number/ID for other titles')
    found = pages(reads, PATH, {'q': "learningItemTitle='" + title + "'"})
    seen_ids, seen_numbers = set(), set()
    for row in page_items(found):
        ident, num = item_id(row.get('learningItemId')), number(row.get('learningItemNumber'))
        if row.get('learningItemTitle') != title or ident in seen_ids or num in seen_numbers:
            raise ValueError('SPL-TITLE: non-exact or repeated search identity')
        seen_ids.add(ident); seen_numbers.add(num)
    if not seen_ids:
        if control_number is None:
            raise TitleSearchUnavailable('SPL-TITLE-UNAVAILABLE: empty title-only query is inconclusive; use number/ID')
        control = resolve(reads, number_value=control_number)
        if control['learningItemTitle'] == title:
            raise TitleSearchUnavailable('SPL-TITLE-UNAVAILABLE: title query misses the independently resolved item')
        positive = page_items(search(reads, control['learningItemTitle'], describe))
        if not any(item_id(r['learningItemId']) == item_id(control['learningItemId']) for r in positive):
            raise TitleSearchUnavailable('SPL-TITLE-UNAVAILABLE: title-query positive control failed')
    return found


def resolve(reads, number_value=None, id_value=None, *, title=None, describe=None):
    if title is not None and number_value is None and id_value is None:
        rows = page_items(search(reads, title, describe))
        if len(rows) != 1:
            raise ValueError('SPL-TITLE: missing or ambiguous title; retain candidates and select a number/ID')
        number_value, id_value = rows[0]['learningItemNumber'], rows[0]['learningItemId']
    if number_value is not None:
        key = number(number_value)
        query = {'finder': 'findByLearningItemNumber;learningItemNumber=' + key}
    else:
        query = {'finder': 'findByLearningItemId;learningItemId=' + item_id(id_value)}
    found = page_items(pages(reads, PATH, query))
    if len(found) != 1:
        raise ValueError('SPL-IDENTITY: exact finder must return one item')
    candidate = found[0]
    item = reads.get(returned(reads, candidate, 'self'))
    for row in (candidate, item):
        if (number(row.get('learningItemNumber')) != number(candidate.get('learningItemNumber'))
                or item_id(row.get('learningItemId')) != item_id(candidate.get('learningItemId'))
                or number_value is not None and row['learningItemNumber'] != number_value
                or id_value is not None and item_id(row['learningItemId']) != item_id(id_value)
                or title is not None and row.get('learningItemTitle') != title):
            raise ValueError('SPL-IDENTITY: finder and independent item identity differ')
    # Preserve the historical internal snapshot key across the deployed REST
    # rename. This read projection never changes loader/write attribute names.
    current_name = 'learningItemCompletionWorkflowEnabled'
    historical_name = 'completionWorkflowEnabled'
    if historical_name not in item and current_name in item:
        live = describe if describe is not None else reads.get(PATH + '/describe')
        names = attributes(resource(live, ROOT))
        field = names.get(current_name, {})
        if historical_name in names or field.get('type') != 'string' or item[current_name] not in (None, 'Y', 'N'):
            raise ValueError('SPL-BASELINE: completion workflow read projection is ambiguous')
        item = {**item, historical_name: item[current_name]}
    return item


def snapshot(reads, number_value, id_value=None, *, preserve_content=False):
    item = resolve(reads, number_value, id_value)
    if not PRESERVE <= item.keys():
        raise ValueError('SPL-BASELINE: complete parent settings required, including null values')
    collections = {name: pages(reads, returned(reads, item, 'child', name)) for name in CHILDREN}
    # Preserve content configuration, DFF and associations; volatile links are
    # discarded only for comparison, never used to construct another endpoint.
    headers = item.get('@context', {}).get('headers', {})
    etags = [v for k, v in headers.items() if k.lower() == 'etag'] if isinstance(headers, dict) else []
    result = {'parent': {k: deepcopy(item[k]) for k in PRESERVE}, 'collections': collections,
            'diagnostics': {k: deepcopy(item.get(k)) for k in ('learningItemNeedsKnowledgeIndexing', 'learningItemKnowledgeIndexingStatus')},
            'version': {'last_modified': item.get('learningItemLastModifiedDate'),
                        'etag': etags[0] if len(etags) == 1 and isinstance(etags[0], str) else None}}
    result['parent'].update({k: deepcopy(item[k]) for k in deactivation.FIELDS if k in item})
    if preserve_content:
        from self_paced_existing_content import collect as existing_content
        identity = existing_content(reads, item, collections)
        if identity is not None:
            result['existing_content_identity'] = identity
    return result


def baseline_digest(fact):
    keys = ('parent', 'collections', 'version') + (('generated_identity',) if 'generated_identity' in fact else ())
    if 'existing_content_identity' in fact:
        keys += ('existing_content_identity',)
    return fingerprint({k: fact.get(k) for k in keys})


def refresh_existing(request, evidence, reads, now=None):
    """Re-read the exact baseline immediately before the single Core approve."""
    require_reads(request, evidence, reads, now)
    preference = None
    if request.get('operation') == 'deactivate':
        deactivation.require_today(request, now)
        from self_paced_deactivation_intake import refresh_preference
        preference = refresh_preference(request, evidence, reads, now=now)
    old = evidence['foundations']['self_paced_snapshot']
    current = snapshot(reads, request['inputs']['learningItemNumber'], request['object_id'], preserve_content=True)
    if baseline_digest(current) != baseline_digest(old):
        raise ValueError('SPL-BASELINE-DRIFT: item/content changed since the preview; prepare and approve a fresh preview')
    if cap_replacement.applies(request):
        replacement = cap_replacement.collect(request, evidence, reads)
        old_summary = cap_replacement.assess(request, old.get('cap_replacement'),
            old.get('owner_findings', {}).get('cap_replacement_access'), now)
        new_summary = cap_replacement.assess(request, replacement,
            old.get('owner_findings', {}).get('cap_replacement_access'), now)
        if fingerprint(old_summary) != fingerprint(new_summary):
            raise ValueError('SPL-BASELINE-DRIFT: current or destination profile changed since the preview')
    return {'source': 'self_paced_state.refresh_existing', 'binding': binding(request),
            'checked_at': (now or datetime.now(timezone.utc)).isoformat(),
            **({'deactivation_preference': preference} if preference is not None else {}),
            'baseline_fingerprint': baseline_digest(current)}


def collect_mapping(request, envelope, schema, registration, describe, *, verify_content=True):
    payload = proposed(request, verify_content=verify_content)
    registered_keys = registration_contract.contract(schema, registration, content=request['operation'] == 'create', binaries=request['operation'] == 'create' and content.binary_applies(request), all_sections=True, describe=describe, request=request,
        qualification=envelope.get('foundations', {}).get('registration_qualification'))
    root = resource(describe, ROOT)
    resolve_parent_post(schema, registration, ROOT, 'ORA_HCM_REST')
    columns = list(schema.sections_by_discriminator[ROOT].attribute_names)
    review = envelope.get('foundations', {}).get('registration_qualification', {})
    if review.get('source') in ('self_paced_registration_audit.observe_deployed', 'self_paced_registration_audit.observe_ordinary',
                                'reviewed_owner_evaluation'):
        # Keep the full template in registration_contract, but do not advertise
        # stale template-only columns as registered create fields.
        omitted = review.get('omitted_unregistered_template_attributes', [])
        columns = [name for name in columns if name not in omitted]
    # Core stores immutable attribute sequences. The retained SPL contract is
    # JSON-shaped even before serialization; copy every detail without changing
    # Core's schema or dropping mandatory-field metadata.
    registered = [deepcopy(detail) for detail in schema.attributes[ROOT]]
    names = [a.get('AttributeName') for a in registered]
    keys = [a for a in registered if a.get('AttributeName') == 'learningItemNumber']
    action = payload['RestAction']
    node = root.get('collection' if action == 'POST' else 'item', {})
    if (schema.discriminator != ROOT or schema.schema_source != 'UCM_TEMPLATE'
            or len(columns) != len(set(columns)) or not payload.keys() <= set(columns)
            or any(names.count(k) != 1 for k in payload if k != 'RestAction')
            or len(keys) != 1 or keys[0].get('AttributeMapKeyReferenceType') != 'LOCAL'
            or keys[0].get('AttributeType') != 'ORA_SURROGATE_KEY'
            or not any(a.get('method') == action and a.get('name') == ('create' if action == 'POST' else 'update') for a in node.get('actions', []))):
        raise ValueError('SPL-MAPPING: exact registered action, number and final fields required')
    attrs = deepcopy(attributes(root))
    if action == 'POST':
        _, query = content.lookup_route(root, request['host'], 'learningItemType')
        attrs['learningItemType']['lookupType'] = query['finder'].split('=', 1)[1]
    for k, v in payload.items():
        if k in ('RestAction', 'effectiveOf'):
            continue
        if sum(a.get('name') == k for a in root.get('attributes', [])) != 1:
            raise ValueError('SPL-MAPPING: missing or ambiguous attribute')
        # Number on PATCH is an identity key, not a mutable field.
        if k == 'learningItemNumber' and action == 'PATCH':
            continue
        entry = next(a for a in registered if a.get('AttributeName') == k)
        if entry.get('DataLength') is not None:
            attrs[k]['loaderLength'] = entry['DataLength']
        fields.metadata(k, v, attrs[k], action)
    return {'businessObject': ROOT, 'environment': request['environment'], 'evidenceRef': 'self_paced_state.collect_mapping',
            'checkedAt': envelope['checked_at'], 'expiresAt': envelope['expires_at'], 'operations': [action],
            'attributes': columns, 'restAttributes': attrs, 'loaderAttributeDetails': registered,
            'registration_contract': registered_keys}


def collect_observation(request, envelope, schema, registration, describe, reads, now=None):
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'provider': PROVIDER, 'source': SOURCE, 'complete': False}
    try:
        if request.get('operation') == 'deactivate' and request.get('deactivation_discovery') is not None:
            from self_paced_deactivation_intake import validate_request as validate_deactivation_intake
            options = validate_deactivation_intake(request, now)
            envelope = deepcopy(envelope)
            envelope['expires_at'] = min(envelope['expires_at'], options['expires_at'],
                key=lambda value: datetime.fromisoformat(value.replace('Z', '+00:00')))
            fact['expires_at'] = envelope['expires_at']
        if request.get('operation') in ('update', 'activate', 'deactivate'):
            qualification = envelope.get('foundations', {}).get('registration_qualification', {})
            date_evidence = qualification.get('date_transport', {})
            if date_evidence:
                # Snapshot readiness cannot outlive the oldest mapping observation.
                envelope = deepcopy(envelope)
                envelope['expires_at'] = min((envelope['expires_at'], date_evidence['expires_at'],
                    date_evidence.get('owner_mapping', date_evidence)['expires_at']),
                    key=lambda value: datetime.fromisoformat(value.replace('Z', '+00:00')))
                fact['expires_at'] = envelope['expires_at']
        require_reads(request, envelope, reads, now)
        payload = proposed(request)
        fact['payload'] = payload
        fact['loaderContract'] = collect_mapping(request, envelope, schema, registration, describe)
        if create_linkage.generated(request):
            import self_paced_generated_identity as discovery
            fact.update(parent=None, collections={})
            fact['generated_identity'] = discovery.baseline(request, envelope, reads,
                fact['loaderContract']['registration_contract'],
                envelope.get('foundations', {}).get('generated_identity_qualification'), now)
        elif request['operation'] == 'create':
            fact.update(parent=None, collections={}, number_pages=pages(reads, PATH,
                {'finder': 'findByLearningItemNumber;learningItemNumber=' + payload['learningItemNumber']}))
        else:
            fact.update(snapshot(reads, payload['learningItemNumber'], request['object_id'], preserve_content=True))
            if request['operation'] == 'deactivate':
                fact['deactivation'] = deactivation.collect(request, describe, reads, now)
            if cap_replacement.applies(request):
                fact['cap_replacement'] = cap_replacement.collect(request, envelope, reads)
        if 'learningItemTitle' in payload:
            try:
                fact['title_pages'] = search(reads, payload['learningItemTitle'], describe,
                    control_number=payload.get('learningItemNumber') if fact['parent'] else None)
                fact['title_search'] = {'status': 'matched' if page_items(fact['title_pages']) else 'not_found',
                                        'source': 'self_paced_state.search'}
            except (ValueError, ResolutionError, KeyError, TypeError, AttributeError):
                # Advisory duplicate lookup never replaces the mandatory number
                # collision check or exact existing-item identity/read scope.
                fact['title_search'] = {'status': 'unavailable', 'source': 'self_paced_state.search',
                    'reason': 'Title-only lookup is inconclusive; no absence or uniqueness claim is available'}
            qualification = envelope.get('foundations', {}).get('title_search_qualification')
            fact['catalog_title_search'] = catalog_search.collect(request, envelope, reads,
                payload['learningItemTitle'], qualification, now)
        fact['owner_findings'] = {k: deepcopy(v) for k, v in envelope.get('foundations', {}).items()
                                  if k in ('field_references', 'language', 'business_references', 'field_semantics', 'field_impact', 'processing', 'parent_type', 'content_readiness', 'derived_readback', 'cap_replacement_access')}
        if request['operation'] != 'create' and 'content_readiness' not in fact['owner_findings']:
            from self_paced_existing_content import finding
            fact['owner_findings']['content_readiness'] = finding(request, fact)
        fact['complete'] = True
        if request['operation'] != 'create' and 'derived_readback' not in fact['owner_findings']:
            from self_paced_derived import language_finding
            finding = language_finding(request, fact, now=now)
            if finding is not None:
                fact['owner_findings']['derived_readback'] = finding
    except (ValueError, ResolutionError, KeyError, TypeError, AttributeError) as exc:
        fact['reason'] = str(exc)
    return fact


def content_ready(fact, *, expected_type="ORA_WEBLINK", expected_auto_commit="Y"):
    rows = page_items(fact['collections']['content'])
    if (len(rows) != 1 or rows[0].get('type') != expected_type or rows[0].get('status') != 'ORA_ACTIVE'
            or rows[0].get('autoCommit') != expected_auto_commit or not rows[0].get('contentId')):
        raise ValueError('SPL-CONTENT: one Active content record with the qualified type and completion setting required')
    content.validate_url_format(rows[0].get('sourceLaunchURL', ''))
    return rows[0]


def impact(request, fact, payload, now=None):
    collections = fact['collections']
    for name in CHILDREN:
        page_items(collections[name])
    metrics = page_items(collections['metrics'])
    if len(metrics) != 1 or item_id(metrics[0].get('learningItemId')) != item_id(fact['parent']['learningItemId']):
        raise ValueError('SPL-IMPACT: exact metrics identity required')
    counts = [fields.number(metrics[0].get(k)) for k in METRICS]
    if page_items(collections['changeRequests']):
        raise ValueError('SPL-PROCESSING: resolve existing change requests before another mutation')
    if request.get('operation') == 'deactivate':
        deactivation.impact_summary(fact)
        return
    if any(counts) or page_items(collections['whereUsed']):
        expected = {k: v for k, v in payload.items() if k not in ('RestAction', 'effectiveOf', 'learningItemNumber')}
        fields.owner_checks(request, fact.get('owner_findings'), 'field_impact', expected, baseline_digest(fact), now)


def existing_readiness(request, fact, now=None):
    """An Active child cannot prove URL usability or absence of processing failure."""
    proof = fact.get('owner_findings', {}).get('content_readiness', {})
    if (not validate_envelope(request, proof, now) or proof.get('provider') != PROVIDER
            or not proof.get('source') or proof.get('baseline_fingerprint') != baseline_digest(fact)):
        raise ValueError('SPL-CONTENT: current existing-content owner findings must bind the exact snapshot')
    checks = proof.get('checks', [])
    if not isinstance(checks, list) or any(not isinstance(row, dict) for row in checks):
        raise ValueError('SPL-CONTENT: attributable type and usability findings required')
    for name in ('content_type_supported', 'content_usable'):
        rows = [row for row in checks if row.get('name') == name]
        if len(rows) != 1 or rows[0].get('result') != 'pass' or not rows[0].get('evidence_ref'):
            raise ValueError('SPL-CONTENT: unresolved existing-content finding: ' + name)


def assess(request, fact, now=None, *, contract_version=3, validate_projections=False):
    try:
        if type(contract_version) is not int or contract_version not in (1, 2, 3):
            raise ValueError('SPL-CONTRACT: unknown retained validation version')
        # Receipt verification supplies the original validation time. All
        # nested reference checks must use it too; live calls retain UTC now.
        payload = proposed(request, now=now)
        if (not validate_envelope(request, fact, now) or fact.get('provider') != PROVIDER or fact.get('source') != SOURCE
                or fact.get('complete') is not True or fact.get('reason') or fact.get('payload') != payload):
            raise ValueError('SPL-SNAPSHOT: collect fresh exact request-bound evidence')
        contract = fact['loaderContract']
        if contract_version >= 3:
            registered = contract.get('registration_contract', {})
            expected_linkage = create_linkage.matching_identity(request)
            if (registered.get('version') not in ((create_linkage.version(request),) if create_linkage.selected(request) else (1, 2, 3))
                    or registered.get('linkage') != expected_linkage
                    or not isinstance(registered.get('fingerprint'), str) or len(registered['fingerprint']) != 64):
                raise ValueError('SPL-REGISTRATION: current published key contract fingerprint required')
        if (not checker.current_contract(contract, request['environment'], now or datetime.now(timezone.utc))
                or contract.get('evidenceRef') != 'self_paced_state.collect_mapping'
                or contract['checkedAt'] != fact['checked_at'] or contract['expiresAt'] != fact['expires_at']
                or contract['operations'] != [payload['RestAction']] or not payload.keys() <= set(contract['attributes'])):
            raise ValueError('SPL-MAPPING: current exact operation contract required')
        parent = fact['parent'] or {}
        if request['operation'] == 'create':
            if create_linkage.generated(request):
                import self_paced_generated_identity as discovery
                baseline = fact['generated_identity']
                discovery.validate(request, baseline['qualification'], contract['registration_contract'], now)
                discovery.require_route(request, baseline['qualification'], contract['registration_contract'])
                if baseline.get('method') != 'guarded_discovery' or page_items(baseline['title_pages']):
                    raise ValueError('SPL-GENERATED-TITLE-COLLISION: complete empty baseline required')
            elif page_items(fact['number_pages']):
                raise ValueError('SPL-NUMBER-COLLISION: do not overwrite an existing item')
            if not checker.create_required_fields(contract) <= payload.keys():
                raise ValueError('SPL-CREATE: current required loader inputs missing')
            row = {'rowId': request['row_id'], 'payload': payload, 'learningItemTypeIntent': request['inputs'].get('learningItemTypeIntent'),
                   'learningItemTypeResolution': fact.get('owner_findings', {}).get('parent_type')}
            issues = checker.validate_type_resolution(row, contract, request['environment'], now or datetime.now(timezone.utc))
            if issues:
                raise ValueError('; '.join(issues))
        else:
            status = ('ORA_DRAFT' if request['operation'] == 'activate' else
                      'ORA_ACTIVE' if request['operation'] == 'deactivate' else parent.get('learningItemStatus'))
            if (not PRESERVE <= parent.keys() or status not in ('ORA_DRAFT', 'ORA_ACTIVE')
                    or parent['learningItemStatus'] != status or parent['learningItemNumber'] != payload['learningItemNumber']
                    or item_id(parent['learningItemId']) != item_id(request['object_id'])
                    or parent['learningItemVisibility'] not in ('PUBLIC', 'PRIVATE')
                    or parent['learningItemProvider'] is not None or parent['learningItemProviderType'] is not None
                    or parent['learningItemCatalogProfileNumber'] != request.get('cap_number')):
                raise ValueError('SPL-BASELINE: exact Draft/Active Open/Private non-provider item and current CAP required')
            from self_paced_existing_content import ready as existing_content_ready
            existing_content_ready(fact)
            existing_readiness(request, fact, now)
            impact(request, fact, payload, now)
            if request['operation'] == 'deactivate':
                if request.get('deactivation_discovery') is not None:
                    from self_paced_deactivation_intake import validate_request as validate_deactivation_intake
                    validate_deactivation_intake(request, now)
                deactivation.assess(request, fact, now)
        for k, v in payload.items():
            if k not in ('RestAction', 'effectiveOf', 'learningItemNumber'):
                fields.metadata(k, v, contract['restAttributes'].get(k, {}), payload['RestAction'])
        merged = fields.grouped(payload, parent, enrollment_rules=contract_version >= 2)
        refs = {k: v for k, v in {**merged, **payload}.items() if k in fields.REFERENCES | fields.CODES and v is not None}
        if 'learningItemParentNumber' in payload:
            refs['learningItemParentNumber'] = payload['learningItemParentNumber']
        if cap_replacement.applies(request):
            cap_replacement.assess(request, fact.get('cap_replacement'),
                fact.get('owner_findings', {}).get('cap_replacement_access'), now)
        elif 'learningItemCatalogProfileNumber' in payload and payload['learningItemCatalogProfileNumber'] != request.get('cap_number'):
            raise ValueError('SPL-CAP: payload and separately resolved CAP differ')
        semantics = {k: v for k, v in {**merged, **payload}.items()
                     if (k in fields.FLAGS | fields.CODES or k in merged and k not in fields.DATES
                         or contract_version >= 2 and k in merged and k in fields.ENROLL_GROUP) and v is not None}
        fields.owner_checks(request, fact.get('owner_findings'), 'field_references', refs, baseline_digest(fact), now)
        fields.owner_checks(request, fact.get('owner_findings'), 'field_semantics', semantics, baseline_digest(fact), now)
        projection = None
        qualification = fact.get('owner_findings', {}).get('derived_readback')
        if qualification is not None:
            from self_paced_derived import QualifiedEffects
            projection = QualifiedEffects(request, fact, qualification, now).language_projection(payload)
        if validate_projections and projection is None and fields.LANGUAGES in payload and request['operation'] != 'create':
            projection = fields.content_language_projection(payload, parent, page_items(fact['collections']['content']))
        matches = page_items(fact['title_pages']) if 'title_pages' in fact and 'learningItemTitle' in payload else []
        indexed = fact.get('catalog_title_search', {})
        if (indexed.get('source') == catalog_search.SOURCE and indexed.get('complete') is True
                and indexed.get('qualification') == 'qualified'):
            matches += indexed['candidates']
        if any(row.get('learningItemTitle') != payload['learningItemTitle'] for row in matches):
            raise ValueError('SPL-TITLE: non-exact title result')
        warnings = ['Other items have the exact title; use technical identity for all writes'] if any(
            request['operation'] == 'create' or item_id(r.get('learningItemId')) != item_id(request['object_id']) for r in matches) else []
        if 'learningItemTitle' in payload and not matches and fact.get('title_search', {}).get('status') != 'not_found':
            warnings.append('Title search unavailable/inconclusive; no title-absence or uniqueness claim. Number/ID checks remain authoritative.')
        return {'status': 'satisfied', 'reason': 'Exact snapshot, mapping, content and field/impact findings verified',
                'warnings': warnings, 'derived_changes': (fields.enrollment(payload, parent)['derived_changes'] if contract_version >= 2 else [])
                    + ([projection] if projection is not None else [])}
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        return {'status': 'unverified', 'reason': str(exc), 'warnings': []}


def validate_artifact(request, facts, artifact_bytes, now=None):
    try:
        fact = facts.get('self_paced_snapshot')
        result = assess(request, fact, now)
        if result['status'] != 'satisfied':
            return [result['reason']]
        if not isinstance(artifact_bytes, bytes) or hashlib.sha256(artifact_bytes).hexdigest() != request.get('artifact_sha256'):
            return ['SPL-ARTIFACT: exact immutable bytes required']
        payload = proposed(request)
        rows = content.artifact_rows(artifact_bytes)
        parent_rows = [d for a, s, d in rows if a == 'MERGE' and s == ROOT]
        allowed_sections = (ROOT, 'content', 'contentBinaries') if content.binary_applies(request) else (ROOT, 'content')
        if parent_rows != [create_linkage.parent_row(request, payload)] or any(a != 'MERGE' or s not in allowed_sections for a, s, d in rows):
            return ['SPL-ARTIFACT: exact parent intent required; optional child writes remain unqualified']
        checked = checker.validate_contract(checker_input(request, facts), artifact_bytes, now)
        if checked['status'] != checker.ELIGIBLE:
            return ['SPL-ARTIFACT: existing assisted write checker found unresolved parent mapping']
        if request['operation'] == 'create':
            return content.validate_artifact(request, facts.get('child_eligibility'), artifact_bytes, now)
        if len(rows) != 1:
            return ['SPL-ARTIFACT: activation/maintenance must preserve content and other children']
        return []
    except (ValueError, KeyError, TypeError, AttributeError, UnicodeError, csv.Error, zipfile.BadZipFile, RuntimeError):
        return ['SPL-ARTIFACT: final structure cannot be validated']


def checker_input(request, facts):
    fact = facts['self_paced_snapshot']
    payload = proposed(request)
    identity = ({create_linkage.KEY: request['inputs'][create_linkage.KEY]} if create_linkage.generated(request)
                else {'learningItemNumber': payload['learningItemNumber']})
    row = {'rowId': request['row_id'], 'identity': identity,
           'payload': create_linkage.parent_row(request, payload), 'descriptionIntent': {k: v for k, v in request['inputs'].items()
               if k in ('description', checker.LONG, checker.SHORT, checker.PLAIN)}}
    if request.get('plainDescriptionRemap') is not None:
        row['plainDescriptionRemap'] = deepcopy(request['plainDescriptionRemap'])
    if request['operation'] == 'create':
        row.update(learningItemTypeIntent=request['inputs'].get('learningItemTypeIntent'),
                   learningItemTypeResolution=fact.get('owner_findings', {}).get('parent_type'))
    else:
        row['effectiveDateIntent'] = request['inputs'].get('effectiveDateIntent')
    return {'environment': request['environment'], 'artifactSha256': request.get('artifact_sha256'),
            'rows': [row], 'loaderContract': deepcopy(fact['loaderContract'])}
