"""Add one Evaluation to an existing SPL through Core Data Loader only."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import re
import json
from urllib.parse import urlsplit, unquote

from catalog_access import assess_access, fingerprint
from catalog_identity import collect as identity
from community_create_resolver import loader_fingerprint, resource
import self_paced_evaluation as evaluation
import self_paced_state as state

SOURCE = 'self_paced_existing_evaluation.collect'
OWNER = (evaluation.ROOT, SOURCE, evaluation.PROVIDER,
         lambda r: intent(r), 'learningItemNumber')
VOLATILE = {'links', '@context', 'learningItemLastModifiedDate',
            'learningItemNeedsKnowledgeIndexing', 'learningItemKnowledgeIndexingStatus'}
COLLECTIONS = ('content', 'learnerFeedback', 'assets', 'relatedMaterials', 'learningItemDFF')


def intent(request):
    if (request.get('task') != 'manage-self-paced-learning'
            or request.get('operation') != 'update'
            or request.get('workflow') != 'existing_evaluation'
            or request.get('execution_route') != 'data_loader'
            or set(request.get('inputs', {})) != {'learningItemNumber', 'evaluation'}
            or not re.fullmatch(r'[A-Za-z0-9_.-]+', request['inputs']['learningItemNumber'])):
        raise ValueError('SPL-EVALUATION-INPUT: one existing item and Evaluation intent required')
    return evaluation.validate_intent(request['inputs']['evaluation'])


def canonical(value):
    if isinstance(value, dict):
        return {k: canonical(v) for k, v in value.items() if k not in VOLATILE}
    if isinstance(value, list):
        return [canonical(v) for v in value]
    return value


def digest_rows(rows):
    return fingerprint(sorted((canonical(r) for r in rows), key=fingerprint))


def baseline(reads, number, *, allow_feedback=False):
    parent = state.resolve(reads, number_value=number)
    if (parent.get('learningItemProviderType') not in (None, 'ORA_INTERNAL')
            or parent.get('learningItemStatus') != 'ORA_ACTIVE'
            or parent.get('learningItemDraftExists') != 'N'
            or parent.get('learningItemPublishedExists') != 'Y'):
        raise ValueError('SPL-EVALUATION-STATE: internal Active/published item without Draft required')
    rows = {name: state.page_items(state.pages(reads, state.returned(reads, parent, 'child', name)))
            for name in (*COLLECTIONS, 'metrics', 'whereUsed', 'messages', 'changeRequests')}
    if (not rows['content'] or any(r.get('status') != 'ORA_ACTIVE' for r in rows['content'])
            or any(rows[name] for name in ('whereUsed', 'messages', 'changeRequests'))):
        raise ValueError('SPL-EVALUATION-STATE: usable content and no pending work/usage required')
    if not rows['metrics'] or any(str(r.get(k)) != '0' for r in rows['metrics'] for k in state.METRICS):
        raise ValueError('SPL-EVALUATION-USAGE: complete zero-usage metrics required')
    feedback = [{k: r.get(k) for k in ('feedbackId', *evaluation.FIELDS)}
                for r in rows['learnerFeedback']]
    if feedback and not allow_feedback:
        if len(feedback) != 1 or not unconfigured(feedback[0]):
            raise ValueError('SPL-EVALUATION-CONFLICT: existing configured feedback requires its separate edit workflow')
    rest_key = None
    if len(feedback) == 1 and not allow_feedback:
        from self_paced_binary_readback import nested_link
        collection = state.returned(reads, parent, 'child', 'learnerFeedback')
        href = nested_link(reads, rows['learnerFeedback'][0], 'self', collection)
        independent = reads.get(href)
        if any(str(independent.get(k)) != str(feedback[0][k]) for k in ('feedbackId', *evaluation.FIELDS)):
            raise ValueError('SPL-EVALUATION-IDENTITY: independent feedback record differs')
        rest_key = urlsplit(href).path.rsplit('/', 1)[-1]
    protected = {'parent': fingerprint(canonical(parent)),
                 **{name: digest_rows(rows[name]) for name in COLLECTIONS if name != 'learnerFeedback'}}
    return {'number': parent['learningItemNumber'], 'id': str(parent['learningItemId']),
            'title': parent['learningItemTitle'], 'protected': protected,
            'feedback': feedback, 'feedback_rest_key': rest_key}


def unconfigured(row):
    return (str(row.get('feedbackId', '')).isdecimal() and row.get('feedbackType') == 'ORA_NONE'
            and row.get('questionnaireCode') is None and row.get('requireFeedback') == 'N'
            and row.get('feedbackCondition') in (None, 'ORA_NONE'))


def patch_locator(schema, before, *, mapping=None):
    """Never put a composite key in the numeric feedbackId column or guess a URL."""
    row = before['feedback'][0]
    key = before.get('feedback_rest_key')
    if key == str(row['feedbackId']):
        return {'feedbackId': str(row['feedbackId'])}
    component = schema.components['learnerFeedback']
    raw = component.get('MetadataOverride') or component.get('metadata_override')
    override = json.loads(raw) if isinstance(raw, str) else raw
    if override is None and mapping is not None:
        override = mapping['override']
    expected = '/learningSelfPacedItems/<learningItemNumber>/child/learnerFeedback/<FeedbackRestKey>'
    helpers = [a for a in schema.attributes['learnerFeedback'] if a.get('AttributeName') == 'FeedbackRestKey']
    if (not isinstance(override, dict) or override.get('PatchUrl') != expected
            or override.get('EffectiveDated') != 'Y'
            or not {'FeedbackRestKey', 'feedbackId'} <= set(override.get('ExcludeInPayload', '').split(','))
            or len(helpers) != 1 or helpers[0].get('DataType') != 'String'
            or helpers[0].get('MandatoryStatusCode') != 'ORA_N'
            or 'FeedbackRestKey' not in schema.sections_by_discriminator['learnerFeedback'].attribute_names
            or 'effectiveOf' not in schema.sections_by_discriminator['learnerFeedback'].attribute_names):
        raise ValueError('SPL-EVALUATION-COMPOSITE-KEY: existing feedback requires a qualified FeedbackRestKey PATCH URL, '
                         'body-excluded feedbackId/helper, and effective-date mapping; current registration cannot route this update')
    if not isinstance(key, str) or not key or re.search(r'[/|<>\r\n]', unquote(key)):
        raise ValueError('SPL-EVALUATION-KEY: unsafe returned feedback key')
    decoded = unquote(key)
    declared_limit = helpers[0].get('DataLength')
    if len(decoded) > 2000 or declared_limit is not None and len(decoded) > int(declared_limit):
        raise ValueError('SPL-EVALUATION-KEY: published helper is too short for the returned key')
    return {'feedbackId': str(row['feedbackId']), 'FeedbackRestKey': decoded, 'effectiveOf': 'RangeMode=UPDATE'}


def authorize(request, reads):
    verified, envelope = identity(request, properties=reads.properties, token_cache=reads.token_cache)
    if (verified['principal'] != request['principal']
            or assess_access(verified, envelope)['status'] != 'satisfied'):
        raise ValueError('SPL-EVALUATION-AUTH: current same-principal Learning access required')
    if any(request[k] != getattr(reads, k) for k in ('environment', 'host', 'runbook_ref')):
        raise ValueError('SPL-EVALUATION-TARGET: selected project target differs')
    return envelope


def qualify(request, envelope, schema, registration, describe, reads, *, before=None, mapping=None):
    intent(request)
    from community_registration_contract import resolve_parent_post
    resolve_parent_post(schema, registration, evaluation.ROOT, 'ORA_HCM_REST')
    fact = evaluation.collect(request, envelope, schema, describe, reads, owner=OWNER)
    decision = evaluation.assess(request, fact, owner=OWNER)
    if decision['status'] != 'satisfied':
        raise ValueError('SPL-EVALUATION-CATALOG: ' + decision['reason'])
    root = resource(describe, evaluation.ROOT)
    child = root.get('children', {}).get('learnerFeedback', {})
    if 'learningItemNumber' in {a.get('name') for a in child.get('attributes', [])}:
        raise ValueError('SPL-EVALUATION-CATALOG: parent locator must not be a business field')
    for section, kind, reference in ((evaluation.ROOT, 'ORA_SURROGATE_KEY', 'LOCAL'),
                                     ('learnerFeedback', 'ORA_PARENT_SURROGATE_KEY', 'PARENT')):
        attrs = [a for a in schema.attributes.get(section, []) if a.get('AttributeName') == 'learningItemNumber']
        if (len(attrs) != 1 or attrs[0].get('AttributeType') != kind
                or attrs[0].get('AttributeMapKeyReferenceType') != reference
                or schema.sections_by_discriminator[section].attribute_names.count('learningItemNumber') != 1
                or section == 'learnerFeedback' and (
                    str(attrs[0].get('IncludeInPayload')).lower() in ('true', 'y', '1')
                    or str(attrs[0].get('ExcludeInPayload')).lower() in ('false', 'n', '0'))):
            raise ValueError('SPL-EVALUATION-CATALOG: qualified number-based LOCAL/PARENT keys required')
    row = {'learningItemNumber': request['inputs']['learningItemNumber'],
           **decision['values'], 'RestAction': 'POST'}
    if before and before['feedback']:
        if len(before['feedback']) != 1 or not unconfigured(before['feedback'][0]):
            raise ValueError('SPL-EVALUATION-CONFLICT: refuse replacement of configured feedback')
        if not any(a.get('name') == 'update' and a.get('method') == 'PATCH' for a in child.get('item', {}).get('actions', [])):
            raise ValueError('SPL-EVALUATION-CATALOG: child PATCH is not advertised')
        from community_create_resolver import attributes
        from self_paced_fields import metadata
        attrs = attributes(child)
        for name, value in decision['values'].items():
            metadata(name, value, attrs.get(name, {}), 'PATCH')
        local = [a for a in schema.attributes['learnerFeedback'] if a.get('AttributeName') == 'feedbackId']
        if (len(local) != 1 or local[0].get('AttributeType') != 'ORA_SURROGATE_KEY'
                or local[0].get('AttributeMapKeyReferenceType') != 'LOCAL'):
            raise ValueError('SPL-EVALUATION-CATALOG: exact feedback LOCAL key required')
        row.update(patch_locator(schema, before, mapping=mapping), RestAction='PATCH')
    return {'fact': fact, 'row': row, 'registration': loader_fingerprint(schema, registration),
            'describe': fingerprint(describe)}


def collect(request, reads, *, now=None, mapping_source=None, publication_confirmation=None):
    intent(request)
    now = now or datetime.now(timezone.utc)
    envelope = authorize(request, reads)
    before = baseline(reads, request['inputs']['learningItemNumber'])
    schema, registration = reads.loader()
    describe = reads.get(state.PATH + '/describe')
    mapping = None
    if mapping_source is not None or publication_confirmation is not None:
        if mapping_source is None or publication_confirmation is None:
            raise ValueError('SPL-EVALUATION-MAPPING: both complete source and publication confirmation required')
        from self_paced_evaluation_mapping import qualify as qualify_mapping
        mapping = qualify_mapping(reads.project, mapping_source, publication_confirmation,
                                  request, schema, registration, describe)
    qualified = qualify(request, envelope, schema, registration, describe, reads, before=before, mapping=mapping)
    if mapping is not None:
        qualified['mapping_evidence'] = {k: v for k, v in mapping.items() if k != 'override'}
    from self_paced_workbook import section_contract
    qualified['sections'] = {name: [h for h in entry['headers'] if name != 'learnerFeedback' or h in qualified['row']]
                             for name, entry in section_contract(schema, describe).items()}
    return {'request': deepcopy(request), 'before': before, **qualified,
            'expires_at': min(envelope['expires_at'], (now + timedelta(minutes=15)).isoformat())}, schema, describe


def unchanged(plan, current):
    keys = ('request', 'before', 'row', 'registration', 'describe', 'sections')
    if any(plan[k] != current[k] for k in keys):
        raise ValueError('SPL-EVALUATION-DRIFT: identity, content, feedback or configuration changed')
    if plan.get('mapping_evidence') != current.get('mapping_evidence'):
        raise ValueError('SPL-EVALUATION-DRIFT: publication qualification changed')
    if datetime.now(timezone.utc) >= datetime.fromisoformat(plan['expires_at']):
        raise ValueError('SPL-EVALUATION-EXPIRED: refresh the current preview')


def prepare_workbook(schema, describe, row, output):
    from self_paced_workbook import section_contract, validate_sections
    from community_create_handoff import shared
    contract = section_contract(schema, describe)
    records = {}
    for name, entry in contract.items():
        populated = name == 'learnerFeedback'
        headers = tuple(c for c in entry['headers'] if c in row) if populated else tuple(entry['headers'])
        if populated and set(headers) != set(row):
            raise ValueError('SPL-EVALUATION-CATALOG: exact feedback fields missing from template')
        records[name] = (headers, tuple(row[h] for h in headers) if populated else None)
    validate_sections([(name, r[0]) for name, r in records.items()], contract)
    if output.exists() or output.is_symlink():
        raise ValueError('SPL-EVALUATION-PATH: preserve existing source; use a new attempt')
    shared('spl_feedback_workbook', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_workbook.py').write_sample_workbook(schema, records, output)


def validate_capture(plan, event):
    if (event.get('state') != 'awaiting_task_rules'
            or event.get('sourceContentIsUntrusted') is not True or event.get('nativeSources')
            or event.get('taskValidation', {}).get('taskCode') != 'CUSTOM_SELF_PACED_LEARNING'
            or event['taskValidation'].get('taskValidationStatus') != 'ready'
            or len(event.get('records', [])) != 1):
        raise ValueError('SPL-EVALUATION-CAPTURE: exact ready Core task capture required')
    record = event['records'][0]
    if record.get('setCommands'):
        raise ValueError('SPL-EVALUATION-CAPTURE: SET commands are not selected')
    found, names = [], set()
    sections = record.get('sections', [])
    expected_names = list(plan['sections'])
    # Core omits a header-only root when a child is the sole populated section.
    # Accept only that precise normalization; a populated root still fails below.
    if evaluation.ROOT not in [s.get('discriminator') for s in sections]:
        expected_names.remove(evaluation.ROOT)
    if ([s.get('discriminator') for s in sections] != expected_names
            or any(s.get('headers') != plan['sections'][s['discriminator']] for s in sections)):
        raise ValueError('SPL-EVALUATION-CAPTURE: complete qualified headers/order required')
    for section in sections:
        name, headers = section.get('discriminator'), section.get('headers', [])
        if name in names or len(headers) != len(set(headers)):
            raise ValueError('SPL-EVALUATION-CAPTURE: duplicate section or column')
        names.add(name)
        if section.get('rows'):
            if name != 'learnerFeedback' or set(headers) != set(plan['row']):
                raise ValueError('SPL-EVALUATION-CAPTURE: only exact feedback row is permitted')
            for values in section['rows']:
                if len(values) != len(headers):
                    raise ValueError('SPL-EVALUATION-CAPTURE: malformed row')
                found.append(dict(zip(headers, values)))
            if section.get('directives') not in (None, ['MERGE'], ('MERGE',)):
                raise ValueError('SPL-EVALUATION-CAPTURE: unexpected directive')
    if found != [plan['row']]:
        raise ValueError('SPL-EVALUATION-CAPTURE: captured feedback differs from approved intent')
    return True


def verify(plan, current):
    if (current['number'] != plan['before']['number'] or current['id'] != plan['before']['id']
            or current['protected'] != plan['before']['protected']):
        raise ValueError('SPL-EVALUATION-PRESERVATION: protected item/content changed; reconcile receipt')
    feedback = current['feedback']
    if (len(feedback) != 1 or not feedback[0].get('feedbackId')
            or plan['row']['RestAction'] == 'PATCH' and str(feedback[0]['feedbackId']) != plan['row']['feedbackId']
            or any(str(feedback[0].get(k)) != plan['row'][k] for k in evaluation.FIELDS)):
        raise ValueError('SPL-EVALUATION-READBACK: missing or mismatched persisted feedback')
    return {'status': 'verified', 'number': current['number'],
            'feedback_id': str(feedback[0]['feedbackId']), 'preservation': 'verified',
            'learner_evaluation_execution': 'not_performed'}
