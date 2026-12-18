"""Native Community CSV criteria through Data Loader, with exact person readback.

One CSV remains one criterion and one attachment. Create the criterion without
an invented surrogate, then attach the file to its verified generated identity.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import base64
import hashlib
import os
import catalog_platform as platform_support
import re
import sys
from pathlib import Path
from urllib.parse import unquote

import community_selection_contract as C
import community_group_membership_live as G
import community_group_membership_readback as B

M, require, fingerprint = G.M, C.require, C.fingerprint
TYPE = 'ORA_DEST_PERSON_FILE'
MAX_BYTES = 1024 * 1024
UPDATE_RANGE = 'RangeMode=UPDATE'

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
from person_file_content import prepare_inline_file, decode_inline_file


def parse(data, kind):
    """Reuse the native Learning file subset and shared exact person selectors."""
    owner = M.O.R.module('community_native_csv_parser',
        'pillars/hcm/learning-management/learning-catalog/manage-catalog-administration-profiles/scripts/cap_native_file.py')
    require(kind in ('person_number', 'email'), 'Choose person_number or email for the CSV entries.')
    result = owner.validate_bytes(data, 'person_number_file' if kind == 'person_number' else 'work_email_file')
    require(result['rowCount'] <= 100, 'Use at most 100 people in a Community CSV qualification load.')
    return {'kind': kind, 'rows': result['rows'], 'length': len(data),
            'sha256': hashlib.sha256(data).hexdigest()}


def read_file(path, filename, kind):
    path = Path(path).expanduser()
    require(path.is_absolute() and not path.is_symlink() and path.name == filename
            and path.is_file() and platform_support.owned(path),
            'Select the supplied CSV explicitly; workbook names cannot select filesystem paths.')
    with path.open('rb') as stream:
        data = stream.read(MAX_BYTES + 1)
    return data, parse(data, kind)


def attachment_mapping(discovery):
    child = discovery['components']['personAttachment']
    fields = ('membershipCriteriaId', 'RestAction', 'DatatypeCode', 'FileName', 'FileContents')
    require(child.get('registered') is True and child.get('parent') == 'membershipCriteria'
            and child.get('key_candidates') == {'PARENT': ['membershipCriteriaId'], 'LOCAL': ['AttachedDocumentId']}
            and child.get('supported_actions') in ('MERGE', 'MERGE_DELETE')
            and 'POST' in child.get('collection_methods', []),
            'Current criterion-to-personAttachment create mapping is required.', 'catalog mismatch')
    for name in fields:
        require(child['template_columns'].count(name) == 1
                and sum(a.get('AttributeName') == name for a in child['attributes']) == 1,
                'Missing or ambiguous attachment field: ' + name, 'catalog mismatch')
    for name in fields[2:]:
        matches = [a for a in child['describe_attributes'] if a['name'] == name]
        require(len(matches) == 1 and matches[0].get('updatable') is True
                and matches[0].get('allowChanges') in ('always', 'inCreate'),
                'Attachment create field is unavailable: ' + name, 'catalog mismatch')
    return {'fields': list(fields), 'metadata_fingerprint': fingerprint(child)}


def attachment_update_mapping(discovery):
    """Preflight the second stage before creating an otherwise unusable criterion."""
    component = discovery['components']['membershipCriteria']
    matches = [a for a in component['attributes'] if a.get('AttributeName') == 'effectiveOf']
    require('PATCH' in component.get('item_methods', [])
            and component['template_columns'].count('effectiveOf') == 1 and len(matches) == 1,
            'CSV attachment requires the membershipCriteria date-effective PATCH mapping and '
            'registered effectiveOf header. Publish/reconcile that existing component before retrying; '
            'do not recreate an already verified criterion.', 'catalog mismatch')
    limit = matches[0].get('DataLength')
    require(limit is None or str(limit).isdecimal() and int(limit) >= len(UPDATE_RANGE),
            'The registered effectiveOf length cannot hold RangeMode=UPDATE.', 'catalog mismatch')
    return UPDATE_RANGE


def prepare(discovery, parent, roles, criteria, intent, data, kind, people, *, prior_files=None):
    intent, notes = C.normalize(intent)
    require(intent['method'] == 'CSV', 'Use the native file route only for CSV.')
    parsed = parse(data, kind)
    require(isinstance(people, list) and len(people) == len(parsed['rows'])
            and all(C.positive_id(p.get('PersonId')) for p in people)
            and len({p['PersonId'] for p in people}) == len(people),
            'Resolve every file entry exactly once to a distinct accessible person.')
    field = 'PersonNumber' if kind == 'person_number' else 'WorkEmailAddress'
    require(all(p.get(field) == value for p, value in zip(people, parsed['rows'])),
            'Resolved people differ from the exact CSV identifiers.')
    mapping = C.assess(discovery, 'CSV', intent['evaluation'])
    require(mapping['status'] == 'mapping_available', ' '.join(mapping['gaps']), 'catalog mismatch')
    attachment = attachment_mapping(discovery)
    attachment_update_mapping(discovery)
    attrs = {a['AttributeName']: a for a in discovery['components']['membershipCriteria']['attributes']}
    require('membershipCriteriaId' in discovery['components']['membershipCriteria']['template_columns']
            and attrs['membershipCriteriaId'].get('AttributeMapKeyReferenceType') == 'LOCAL'
            and 'PATCH' in discovery['components']['membershipCriteria'].get('item_methods', []),
            'The generated criterion key and existing-item PATCH must support the later attachment stage.',
            'catalog mismatch')
    prior_files = prior_files or []
    existing = [c for c in criteria if c.get('membershipCriteriaType') in
                (TYPE, 'ORA_DEST_PERSON_NUMBERS', 'ORA_DEST_PERSON_EMAILS')
                and c.get('membershipType') == C.G.CRITERIA_TYPES[intent['role']]]
    require(len(prior_files) == len(existing)
            and {p['criterion']['membershipCriteriaId'] for p in prior_files}
                == {str(c['membershipCriteriaId']) for c in existing},
            'Reconcile every existing same-role file criterion with its completed attachment checkpoint.')
    require(all(p['file']['sha256'] != parsed['sha256']
                and set(p['person_ids']) != {person['PersonId'] for person in people}
                for p in prior_files),
            'This CSV or audience already belongs to a saved file criterion; do not repeat its creation.')
    values = {'learningItemNumber': parent['learningItemNumber'], 'RestAction': 'POST',
              'membershipCriteriaType': TYPE, 'membershipType': C.G.CRITERIA_TYPES[intent['role']],
              'processingRule': C.G.EVALUATIONS[intent['evaluation']],
              'withdrawOnProcessing': 'Y' if intent['withdraw'] == 'Yes' else 'N'}
    values = {f: values[f] for f in mapping['fields']}
    for name, value in values.items():
        limit = attrs[name].get('DataLength')
        require(not any(c in value for c in '|\r\n\x00'), 'Invalid criterion value.')
        if name == 'processingRule':
            require(not C.G.processing_rule_gaps(value, attrs[name]), 'Invalid processing rule mapping.')
        elif limit is not None:
            require(str(limit).isdecimal() and int(limit) > 0 and len(value) <= int(limit),
                    'Criterion field exceeds its explicit metadata length: ' + name)
    file_attrs = {a['AttributeName']: a for a in discovery['components']['personAttachment']['attributes']}
    limit = file_attrs['FileName'].get('DataLength')
    require(limit is None or str(limit).isdecimal() and len(intent['reference']['value']) <= int(limit),
            'Filename exceeds the registered length.')
    sections = [{'discriminator': 'membershipCriteria', 'headers': list(values), 'rows': [list(values.values())]}]
    return {'status': 'ready_for_session_validation', 'intent': intent, 'notes': notes,
            'mapping': mapping, 'attachment_mapping': attachment, 'baseline': B.baseline(parent, roles),
            'prior_criterion_ids': sorted(str(c['membershipCriteriaId']) for c in criteria),
            'file': {'filename': intent['reference']['value'], **{k: parsed[k] for k in ('kind', 'length', 'sha256')}},
            'person_ids': [p['PersonId'] for p in people], 'sections': sections,
            'prior_files': prior_files,
            'file_stage': 'criterion', 'load_row_count': 1, 'write_eligible': False}


def selected_criterion(case, parent, roles, criteria):
    current = B.baseline(parent, roles)
    require(current['parent'] == case['baseline']['parent'], 'Community identity or state changed.')
    now = {r['userAccessNumber']: r for r in current['roles']}
    require(all(now.get(r['userAccessNumber']) == r for r in case['baseline']['roles']),
            'An existing Community role changed.')
    require(set(case['prior_criterion_ids']) <= {str(c['membershipCriteriaId']) for c in criteria},
            'A prior membership criterion is missing.')
    added = [c for c in criteria if str(c['membershipCriteriaId']) not in case['prior_criterion_ids']
             and c.get('membershipCriteriaType') == TYPE
             and c.get('membershipType') == C.G.CRITERIA_TYPES[case['intent']['role']]]
    require(len(added) == 1, 'The generated CSV criterion is missing or ambiguous; do not replay creation.')
    row = added[0]
    require(C.positive_id(str(row.get('membershipCriteriaId', '')))
            and C.positive_id(str(row.get('membershipCriteriaTypeId', ''))),
            'Fusion must return both generated criterion and file destination IDs.')
    require(row.get('processingRule') == C.G.EVALUATIONS[case['intent']['evaluation']]
            and row.get('withdrawOnProcessing') == ('Y' if case['intent']['withdraw'] == 'Yes' else 'N'),
            'Saved CSV evaluation settings differ.')
    require(row.get('membershipCriteriaStatus') in ('ORA_ASSIGN_NEW', 'ORA_ASSIGN_ACTIVE'),
            'Reconcile the failed or unsupported CSV criterion state before attaching its file.')
    return row


def prepare_attachment(discovery, parent, roles, criteria, case, data):
    """Use an accepted/read-back criterion identity, never a proposed source ID."""
    from copy import deepcopy
    row = selected_criterion(case, parent, roles, criteria)
    require(case.get('file_stage') == 'criterion' and case.get('load_row_count') == 1,
            'Start from the retained criterion-creation stage.')
    require({'length': len(data), 'sha256': hashlib.sha256(data).hexdigest()} ==
            {k: case['file'][k] for k in ('length', 'sha256')}, 'The selected CSV changed between stages.')
    component = discovery['components']['membershipCriteria']
    mapping = C.assess(discovery, 'CSV', case['intent']['evaluation'])
    require(mapping['status'] == 'mapping_available' and 'PATCH' in component.get('item_methods', []),
            'Current criterion create and existing-item PATCH mappings are required.', 'catalog mismatch')
    attachment = attachment_mapping(discovery)
    effective_of = attachment_update_mapping(discovery)
    key = str(row['membershipCriteriaId'])
    parent_values = {'learningItemNumber': parent['learningItemNumber'], 'RestAction': 'PATCH',
                     'membershipCriteriaId': key, 'effectiveOf': effective_of}
    file_values = {'membershipCriteriaId': key, 'RestAction': 'POST',
                   **prepare_inline_file(data, case['file']['filename'], max_bytes=MAX_BYTES)}
    result = deepcopy(case)
    result.update(file_stage='attachment', load_row_count=2, criterion_id=key,
                  destination_id=str(row['membershipCriteriaTypeId']), mapping=mapping,
                  attachment_mapping=attachment, attachment_baseline=B.baseline(parent, roles),
                  sections=[{'discriminator': name, 'headers': list(values), 'rows': [list(values.values())]}
                    for name, values in (('membershipCriteria', parent_values), ('personAttachment', file_values))])
    return result


def retained_file(project, checkpoint, stage):
    """Read receipt-bound private stage data; this never restores load approval."""
    import json
    import community_membership_session_runner as H
    path = Path(checkpoint)
    require(path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents))
            and path.parent == project / 'state/community-membership/attempts'
            and path.stat().st_size <= H.MAX_EVENT_BYTES, 'Select the file-stage checkpoint from this project.')
    public = json.loads(path.read_text())
    require(public.get('status') == 'complete' and public.get('file_stage') == stage
            and public.get('load', {}).get('status') == 'succeeded'
            and public.get('processing', {}).get('file', {}).get('status') ==
                ('criterion_created' if stage == 'criterion' else 'verified'),
            'The selected file stage must have a successful load and completed readback.')
    saved = H.private_manifest(public['private_state_path'])
    require(fingerprint(saved) == public.get('private_state_sha256')
            and saved.get('batch_contract') == 'community_file_membership_v2'
            and all(saved.get(k) == public.get(k) for k in
                    ('receipt', 'binding_sha256', 'source_sha256', 'target', 'task', 'runbook_ref')),
            'Retained criterion receipt or private state changed.')
    case = saved['file_case']
    require(fingerprint(case) == saved.get('binding_sha256') and case.get('file_stage') == stage
            and saved.get('load_row_count') == (1 if stage == 'criterion' else 2),
            'Retained file intent changed.')
    return case, public['processing']['file']


def retained_criterion(project, checkpoint):
    return retained_file(project, checkpoint, 'criterion')


def prior_file(case):
    """Retain only the completed file's exact identity, settings and audience."""
    return {'criterion': {'membershipCriteriaId': case['criterion_id'],
                'membershipCriteriaTypeId': case['destination_id'],
                'membershipCriteriaType': TYPE,
                'membershipType': C.G.CRITERIA_TYPES[case['intent']['role']],
                'processingRule': C.G.EVALUATIONS[case['intent']['evaluation']],
                'withdrawOnProcessing': 'Y' if case['intent']['withdraw'] == 'Yes' else 'N'},
            'file': dict(case['file']), 'person_ids': list(case['person_ids']),
            'role': case['intent']['role']}


def verify_prior_files(reads, parent, roles, criteria, files):
    """Recheck saved bytes and active people before approval and after each stage."""
    for prior in files:
        expected = prior['criterion']
        matches = [row for row in criteria
                   if str(row.get('membershipCriteriaId')) == expected['membershipCriteriaId']]
        require(len(matches) == 1, 'A reconciled file criterion is missing or ambiguous.')
        row = matches[0]
        require(all(str(row.get(key)) == str(value) for key, value in expected.items())
                and row.get('membershipCriteriaStatus') == 'ORA_ASSIGN_ACTIVE',
                'A reconciled file criterion changed or is no longer active.')
        require(attachment_identity(reads, parent, row, prior['file']) ==
                {key: prior['file'][key] for key in ('length', 'sha256')},
                'A reconciled file attachment changed.')
        require(all(sum(str(role.get('userAccessPersonId')) == pid
                        and role.get('userAccessType') == C.G.ROLES[prior['role']]
                        and role.get('userAccessStatus') == B.ACTIVE for role in roles) == 1
                    for pid in prior['person_ids']),
                'A reconciled file audience is no longer uniquely active.')


def prepare_membership(project, task, number, intent, file_path, person_kind, *,
                       criterion_checkpoint=None, existing_file_checkpoints=None,
                       factory=M.O.LiveProvider):
    intent, _ = C.normalize(intent)
    data, parsed = read_file(file_path, intent['reference']['value'], person_kind)
    project = Path(project).resolve()
    checkpoints = [] if existing_file_checkpoints is None else existing_file_checkpoints
    require(isinstance(checkpoints, list) and len(checkpoints) <= 100
            and all(isinstance(path, str) for path in checkpoints)
            and len(set(checkpoints)) == len(checkpoints),
            'Supply distinct completed attachment checkpoint paths for existing same-role CSV criteria.')
    reads = factory(project, task=task)
    binding = M.W.binding(project, reads)
    parent = M.O.find(reads, {'number': number})
    roles = M.child_rows(reads, parent, 'userAccess')
    criteria = M.child_rows(reads, parent, 'membershipCriteria')
    request = {'task': task, 'operation': 'membership', 'membership_operation': 'add_member',
        'environment': reads.environment, 'host': reads.host, 'runbook_ref': reads.runbook_ref,
        'principal': '', 'object_key': str(parent['learningItemId']), 'inputs': intent,
        'scope': {}, 'execution_route': 'data_loader'}
    bound, evidence = M.O.foundations.collect(request, project)
    M.authorize(bound, evidence, reads.session_person(bound['principal']), roles)
    schema, registration = reads.loader()
    discovery = M.M.assess(schema, registration, reads.get(M.O.R.ROOT + '/describe'))
    evidence.setdefault('read_observations', {})['loader_registration'] = M.O.preflight.loader_observation(evidence, schema, registration)
    access = M.O.preflight.assess_loader_access(bound, evidence)
    require(access['status'] == 'satisfied' or M.O.preflight.permits_loader_assessment(access),
            'Loader privilege assessment incomplete.', 'auth/authz')
    owner = M.O.R.module('community_file_people',
        'pillars/hcm/learning-management/learning-audience/scripts/person_lookup.py')
    client = owner.SharedPersonReads(reads.properties, reads.host, reads.environment)
    people = []
    for value in parsed['rows']:
        resolved = owner.lookup(client.get, {'kind': person_kind, 'value': value},
                                {'origin': reads.host, 'environment': reads.environment})
        require(resolved.get('status') == 'resolved', 'Resolve every CSV entry uniquely before loading.')
        people.append(resolved['person'])
    if criterion_checkpoint is None:
        prior_files = []
        for checkpoint in checkpoints:
            case, observed = retained_file(project, checkpoint, 'attachment')
            require(case['binding'] == binding and case['task'] == task and case['number'] == number
                    and case['intent']['role'] == intent['role']
                    and observed.get('criterion_id') == case['criterion_id'],
                    'Existing CSV checkpoint belongs to a different Community, role or target.')
            prior_files.append(prior_file(case))
        verify_prior_files(reads, parent, roles, criteria, prior_files)
        result = prepare(discovery, parent, roles, criteria, intent, data, person_kind, people,
                         prior_files=prior_files)
    else:
        require(not checkpoints, 'The criterion continuation already retains its prior-file reconciliation.')
        case, observed = retained_criterion(project, criterion_checkpoint)
        require(case['binding'] == binding and case['task'] == task and case['number'] == number
                and case['intent'] == intent and case['file']['kind'] == person_kind
                and case['person_ids'] == [p['PersonId'] for p in people], 'CSV continuation intent or target changed.')
        row = selected_criterion(case, parent, roles, criteria)
        require(str(row['membershipCriteriaId']) == observed['criterion_id']
                and str(row['membershipCriteriaTypeId']) == observed['destination_id'],
                'Generated criterion identity changed after readback.')
        require(not attachment_rows(reads, parent, row)[1],
                'The criterion already has an attachment; reconcile it before another load.')
        verify_prior_files(reads, parent, roles, criteria, case.get('prior_files', []))
        result = prepare_attachment(discovery, parent, roles, criteria, case, data)
    require(M.W.binding(project, reads) == binding, 'CSV target or active Run Book changed.')
    return reads, {**result, 'task': task, 'number': number, 'binding': binding,
                   'environment': reads.environment}


def verify(case, parent, roles, criteria, attachment):
    current = B.baseline(parent, roles)
    require(current['parent'] == case['baseline']['parent'], 'Community identity or state changed.')
    now = {r['userAccessNumber']: r for r in current['roles']}
    preserved = all(now.get(r['userAccessNumber']) == r for r in case['baseline']['roles'])
    require(set(case['prior_criterion_ids']) <= {str(c['membershipCriteriaId']) for c in criteria},
            'A prior membership criterion is missing.')
    added = [c for c in criteria if str(c['membershipCriteriaId']) not in case['prior_criterion_ids']
             and c.get('membershipCriteriaType') == TYPE
             and c.get('membershipType') == C.G.CRITERIA_TYPES[case['intent']['role']]]
    require(len(added) == 1, 'The new file criterion is missing or ambiguous; do not replay the load.')
    row = added[0]
    if case.get('file_stage') == 'attachment':
        require(str(row.get('membershipCriteriaId')) == case['criterion_id']
                and str(row.get('membershipCriteriaTypeId')) == case['destination_id'],
                'The attached criterion or file destination changed.')
        preserved = preserved and all(now.get(r['userAccessNumber']) == r
                                       for r in case['attachment_baseline']['roles'])
    require(row.get('membershipCriteriaStatus') in ('ORA_ASSIGN_NEW', 'ORA_ASSIGN_ACTIVE'),
            'The CSV criterion has an unsupported or failed state; reconcile it before processing.')
    require(row.get('processingRule') == C.G.EVALUATIONS[case['intent']['evaluation']]
            and row.get('withdrawOnProcessing') == ('Y' if case['intent']['withdraw'] == 'Yes' else 'N'),
            'Saved CSV evaluation settings differ.')
    require(attachment == {k: case['file'][k] for k in ('length', 'sha256')},
            'Saved attachment bytes differ from the captured CSV.')
    outcomes = []
    for pid in case['person_ids']:
        matched = [r for r in roles if str(r.get('userAccessPersonId')) == pid
                   and r.get('userAccessType') == C.G.ROLES[case['intent']['role']]]
        active = [r for r in matched if r.get('userAccessStatus') == B.ACTIVE]
        outcomes.append({'status': 'active' if len(active) == 1 else 'ambiguous_role' if len(active) > 1
                         else 'nonactive_role' if matched else 'missing_role'})
    criterion_active = row.get('membershipCriteriaStatus') == 'ORA_ASSIGN_ACTIVE'
    return {'status': 'verified' if preserved and criterion_active and all(r['status'] == 'active' for r in outcomes)
            else 'pending', 'criterion_id': str(row['membershipCriteriaId']), 'criterion_verified': criterion_active,
            'criterion_status': row.get('membershipCriteriaStatus'), 'attachment_bytes_verified': True,
            'participant_outcomes': outcomes, 'expected_count': len(outcomes), 'preserved': preserved,
            'load_attribution_verified': False, 'write_eligible': False}


def _attachment_collection(reads, parent, criterion):
    parent_path = M.O.safe_link(M.O.returned_link(parent, 'self'), reads.host)
    root = M.V.safe_path(M.O.returned_link(criterion, 'self'), reads.host,
                         unquote(parent_path) + '/child/membershipCriteria', item=True)
    child = M.V.safe_path(M.O.returned_link(criterion, 'child', 'personAttachment'),
                         reads.host, unquote(root) + '/child/personAttachment')
    rows = reads.pages(child)
    require(isinstance(rows, list) and all(isinstance(row, dict) for row in rows),
            'Incomplete file attachment readback.')
    if not rows:
        from community_file_profile_readback import collection
        alternate = collection(reads, parent, criterion)
        if alternate is not None:
            return alternate
    return reads, child, rows


def attachment_rows(reads, parent, criterion):
    _, child, rows = _attachment_collection(reads, parent, criterion)
    return child, rows


def attachment_identity(reads, parent, criterion, expected, *, download=None):
    reads, child, rows = _attachment_collection(reads, parent, criterion)
    require(len(rows) == 1, 'Expected one attachment on the new file criterion.')
    row = rows[0]
    require(row.get('FileName') == expected['filename'] and row.get('DatatypeCode') == 'FILE'
            and not row.get('ErrorStatusCode') and not row.get('ErrorStatusMessage'),
            'Saved file identity or attachment processing differs.')
    item = M.V.safe_path(M.O.returned_link(row, 'self'), reads.host, unquote(child), item=True)
    detail = reads.get(item, {'onlyData': 'false'})
    aid = str(row.get('AttachedDocumentId', ''))
    require(re.fullmatch(r'[0-9]{1,30}', aid) is not None
            and str(detail.get('AttachedDocumentId')) == aid
            and detail.get('FileName') == expected['filename'],
            'Attachment item differs from its selected criterion.')
    encoded = detail.get('FileContents')
    if isinstance(encoded, str):
        require(len(encoded) <= 4 * ((expected['length'] + 2) // 3), 'Oversized attachment readback.')
        data = decode_inline_file(encoded, max_bytes=expected['length'])
        return {'length': len(data), 'sha256': hashlib.sha256(data).hexdigest()}
    require(encoded is None, 'Malformed attachment bytes.')
    href = M.O.returned_link(detail, 'enclosure', 'FileContents')
    # Attachments may return AttachedDocumentId,DocumentId as their canonical
    # item key. Bind the enclosure to that returned item and the same criterion.
    canonical = M.V.safe_path(M.O.returned_link(detail, 'canonical', 'personAttachment'),
                              reads.host, unquote(child), item=True)
    require(re.fullmatch(re.escape(aid) + r'(?:,[0-9]{1,30})?',
                        unquote(canonical).rsplit('/', 1)[-1]) is not None,
            'Attachment canonical identity differs from the selected file.')
    enclosure = M.V.safe_path(href, reads.host, unquote(canonical) + '/enclosure/FileContents')
    if download is None:
        owner = M.O.R.module('community_attachment_download',
            'pillars/hcm/learning-management/learning-management-common/scripts/attachment_upload.py')
        transport = owner.Transport(learning_security.checked_properties(owner.auth.read_properties(reads.properties)))
        download = transport.download_identity
    return download(reads.host + enclosure, expected['length'], framework_version='9')
