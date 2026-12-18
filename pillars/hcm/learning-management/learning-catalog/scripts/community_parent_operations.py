"""Community parent reads and preparation assessment using existing providers."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import json
import sys
from urllib.parse import urlsplit, unquote

from community_parent_proposal import (TASK, SUBTYPE, FIELDS, ContractError, require,
                                         fingerprint, desired_fields, subtype)
AREA = Path(__file__).resolve().parents[1]
TASK_DIR = AREA / TASK
sys.path.insert(0, str(AREA / 'scripts'))
import community_create_resolver as R
import community_registration_contract as registration_contract
import catalog_component_contract as components
import catalog_access as access
import catalog_preflight as preflight
import catalog_foundations as foundations


def source_fingerprint(task=TASK):
    task_dir = AREA / task
    files = [task_dir / 'SKILL.md', *task_dir.glob('scripts/*.py'), *task_dir.glob('references/*'),
             *task_dir.glob('ora-resource/*')]
    return fingerprint({'task': {str(p.relative_to(task_dir)): fingerprint(p.read_text()) for p in files},
                        'shared': R.contract_fingerprint(),
                        'parent_engine': {p.name: fingerprint(p.read_text()) for p in (AREA / 'scripts').glob('community_parent_*.py')}})


def safe_link(link, host, parent=None):
    require(isinstance(link, str) and bool(link), 'Returned link is missing.', 'catalog mismatch')
    parsed = urlsplit(link)
    require(not parsed.netloc or parsed.scheme == 'https' and parsed.hostname == urlsplit(host).hostname
            and (parsed.port or 443) == (urlsplit(host).port or 443),
            'Returned link has a different origin.', 'catalog mismatch')
    require(not parsed.query and not parsed.fragment and not parsed.username and not parsed.password,
            'Item/child links must not carry query, fragment or credentials.', 'catalog mismatch')
    path = unquote(parsed.path)
    require(path.startswith(R.ROOT + '/') and not any(p in ('.', '..', '') for p in path.split('/')[1:]),
            'Returned link is outside the exact community resource.', 'catalog mismatch')
    require('\\' not in path and all(ord(c) >= 32 for c in path), 'Invalid returned link.', 'catalog mismatch')
    if parent:
        require(path == unquote(urlsplit(parent).path) + '/child/userAccess',
                'Manager child link does not belong to this parent.', 'catalog mismatch')
    else:
        require('/' not in path[len(R.ROOT) + 1:], 'Expected one parent item link.', 'catalog mismatch')
    return parsed.path


def returned_link(row, rel, name=None):
    candidates = row.get('links', []) + row.get('@context', {}).get('links', [])
    links = [x.get('href') for x in candidates if x.get('rel') == rel and (name is None or x.get('name') == name)]
    require(len(set(links)) == 1 and isinstance(links[0], str), 'One returned ' + (name or rel) + ' link is required.', 'catalog mismatch')
    return links[0]


def quote(value):
    return "'" + value.replace("'", "''") + "'"


def administrative_context(fields):
    """Carry the resolved parent context into readback without renaming children."""
    names = [name for name in ('persona', 'dataSecurityPrivilege') if name in fields]
    require(len(names) <= 1, 'Ambiguous parent administrative context.', 'catalog mismatch')
    if not names:
        return {}
    name = names[0]
    require(fields[name] == 'ORA_SPECIALIST', 'Unsupported administrative read context.')
    return {'security_context': fields[name], 'context_field': name}


def find(reads, selector, security_context=None, *, context_field='dataSecurityPrivilege', task=None):
    expected_subtype = subtype(task or getattr(reads, 'task', TASK))
    filters = ['learningItemSubType=' + quote(expected_subtype)]
    if security_context is not None:
        require(security_context == 'ORA_SPECIALIST', 'Unsupported administrative read context.')
        require(context_field in ('persona', 'dataSecurityPrivilege'), 'Unsupported administrative context field.')
        filters.append(context_field + '=' + quote(security_context))
    fields = {'id': 'learningItemId', 'number': 'learningItemNumber', 'title': 'learningItemTitle'}
    filters += [fields[k] + '=' + quote(v) for k, v in selector.items()]
    rows = reads.pages(R.ROOT, {'q': ' AND '.join(filters)})
    require(isinstance(rows, list) and all(isinstance(x, dict) for x in rows), 'Malformed collection rows.', 'catalog mismatch')
    for item in rows:
        require(item.get('learningItemSubType') == expected_subtype, 'Collection returned a different subtype.', 'catalog mismatch')
        require(all(str(item.get(fields[k])) == v for k, v in selector.items()), 'Collection did not honor exact selection.', 'catalog mismatch')
    identities = [str(x.get('learningItemId')) for x in rows]
    require(len(identities) == len(set(identities)) and all(x != 'None' for x in identities),
            'Duplicate or missing parent identity in paginated results.', 'catalog mismatch')
    if not selector:
        return rows
    require(len(rows) == 1, 'Exact selected community subtype selection returned ' + str(len(rows)) + ' matches.', 'catalog mismatch')
    item_link = safe_link(returned_link(rows[0], 'self'), reads.host)
    item = reads.get(item_link)
    require(isinstance(item, dict), 'Malformed parent item.', 'catalog mismatch')
    require(item.get('learningItemSubType') == expected_subtype and str(item.get('learningItemId')) == identities[0]
            and all(str(item.get(fields[k])) == v for k, v in selector.items()),
            'Parent changed or wrong identity on item read.', 'catalog mismatch')
    return item


def managers(reads, parent):
    item_link = safe_link(returned_link(parent, 'self'), reads.host)
    link = safe_link(returned_link(parent, 'child', 'userAccess'), reads.host, item_link)
    rows = reads.pages(link)
    require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows), 'Malformed role collection.', 'catalog mismatch')
    ids = [str(r.get('userAccessNumber')) for r in rows]
    require(len(ids) == len(set(ids)) and all(x != 'None' for x in ids), 'Incomplete or duplicate role identities.', 'catalog mismatch')
    return [r for r in rows if r.get('userAccessType') == 'ORA_CMNTY_MANAGER'
            and r.get('userAccessStatus') == 'ORA_ASSN_REC_ACTIVE']


def snapshot(parent, active):
    return {'parent': {k: v for k, v in parent.items() if k != 'links'},
            'managers': sorted(({k: r.get(k) for k in ('userAccessNumber', 'userAccessPersonId', 'userAccessType', 'userAccessStatus')}
                                for r in active), key=lambda r: str(r['userAccessNumber']))}


def validate_fields(fields, describe, schema, operation, task=TASK):
    result = components.assess(task, 'learningCommunities', operation, fields, describe, schema)
    require(not result['errors'], '; '.join(e['message'] for e in result['errors']), 'catalog mismatch')
    attrs = R.attributes(R.resource(describe, 'learningCommunities'))
    for key, value in fields.items():
        require(value is not None, 'Clear intent retained for ' + key + ': loader null encoding is not confirmed.', 'catalog mismatch')
        require(isinstance(value, str), 'Expected scalar text for ' + key)
        attr = attrs[key]
        limit = min(4000, int(attr.get('maxLength', 4000))) if key == 'learningItemDescription' else int(attr.get('maxLength', 1000000))
        require(len(value) <= limit, key + ' exceeds source/target length.')
    return result


def assess_update_transport(request, evidence, loaded):
    """Assess live transport columns; never invent a core-owner certificate.

    Missing public DateEffectivity is unknown, not a negative capability.
    Supplied owner evidence cannot be replaced by this template assessment.
    """
    schema, registration = loaded
    names = list(schema.sections_by_discriminator['learningCommunities'].attribute_names)
    require(all(names.count(n) == 1 for n in ('learningItemNumber', 'RestAction', 'effectiveOf')),
            'PATCH template requires exactly one learningItemNumber, effectiveOf and RestAction.', 'catalog mismatch')
    public = schema.attributes['learningCommunities']
    require(sum(a['AttributeName'] == 'learningItemNumber' for a in public) == 1
            and sum(a['AttributeName'] == 'effectiveOf' for a in public) <= 1,
            'Ambiguous PATCH identity or effectiveOf mapping.', 'catalog mismatch')
    date_type = schema.components['learningCommunities'].get('DateEffectivity')
    require(date_type in (None, '', 'EFFECTIVE_DATED'),
            'Current loader DateEffectivity conflicts with the supported UPDATE contract.', 'catalog mismatch')
    digest = R.loader_fingerprint(schema, registration)
    if 'date_effective' in evidence:
        proof = evidence['date_effective']
        require(access.validate_envelope(request, proof) and proof.get('provider') == 'core.data-loader'
                and proof.get('source') and proof.get('mode') == 'RangeMode=UPDATE'
                and proof.get('metadata_fingerprint') == digest
                and proof.get('date_type') == 'EFFECTIVE_DATED' and proof.get('payload_excluded') is True,
                'Supplied loader-owner effectiveOf mapping evidence is invalid or stale.', 'catalog mismatch')
        return {'status': 'owner_verified', 'metadata_fingerprint': digest, 'mode': 'RangeMode=UPDATE'}, []
    return {
        **{k: evidence[k] for k in ('binding', 'checked_at', 'expires_at')},
        'status': 'assessed', 'provider': 'learning-catalog.' + request['task'],
        'source': 'Live registered template and references/parent-workflow.md#update-transport-assessment',
        'metadata_fingerprint': digest, 'mode': 'RangeMode=UPDATE',
        'observed_date_type': date_type, 'runtime_mapping_verified': False,
        'checks': ['unique_template_transport_columns', 'registered_parent_number', 'no_conflicting_date_type'],
    }, ['Date-effective transport is assessed from the current loader template and maintained backend contract; '
         'deployed batch mapping is not independently verified. Confirm the approved load and exact parent readback.']


def assess_topic_contributions(auth, parent, fields, describe, loaded):
    """Current field assessment, distinct from supplied owner proof or runtime success."""
    request, evidence = auth['request'], auth['evidence']
    require(request['task'] == 'manage-topics' and request['operation'] == 'update'
            and parent.get('learningItemSubType') == 'ORA_TOPIC_COMMUNITY'
            and str(parent.get('learningItemId')) == request.get('object_key'),
            'Topic contribution assessment requires the exact update parent.', 'catalog mismatch')
    if 'topic_contributions' in evidence:
        proof = evidence['topic_contributions']
        require(access.validate_envelope(request, proof)
                and proof.get('provider') == 'learning-catalog.manage-topics'
                and proof.get('source') and proof.get('supported') is True
                and proof.get('field') == 'allowMemberUploads'
                and proof.get('enabled_value') == 'Y' and proof.get('disabled_value') == 'N',
                'Supplied Topic contribution capability evidence is invalid or stale.', 'catalog mismatch')
        return
    require(access.validate_envelope(request, evidence), 'Current Topic identity evidence is stale.', 'auth/authz')
    require(parent.get('allowMemberUploads') in ('Y', 'N') and fields.get('allowMemberUploads') in ('Y', 'N'),
            'Topic contribution values must be current Y/N values.', 'catalog mismatch')
    schema, registration = loaded
    field = 'allowMemberUploads'
    attrs = [a for a in R.resource(describe, 'learningCommunities').get('attributes', []) if a.get('name') == field]
    columns = list(schema.sections_by_discriminator['learningCommunities'].attribute_names)
    registered = [a for a in schema.attributes['learningCommunities'] if a.get('AttributeName') == field]
    require(len(attrs) == len(registered) == columns.count(field) == 1,
            'Topic contributions require one Describe, registered attribute and template column.', 'catalog mismatch')
    require(attrs[0].get('type') == 'string', 'Topic contributions require a text field.', 'catalog mismatch')
    validate_fields({field: fields[field]}, describe, schema, 'update', 'manage-topics')
    evidence['topic_contributions_assessment'] = {
        **{k: evidence[k] for k in ('binding', 'checked_at', 'expires_at')},
        'status': 'assessed', 'provider': 'learning-catalog.manage-topics',
        'source': 'references/topic-contribution-assessment.md',
        'field': field, 'requested_value': fields[field], 'observed_value': parent[field],
        'metadata_fingerprint': R.loader_fingerprint(schema, registration),
        'describe_fingerprint': fingerprint(describe), 'runtime_mapping_verified': False,
    }
    auth['warnings'].append('Topic contribution mapping is assessed from current field metadata and the maintained source contract; '
                            'verify the approved Data Loader result and exact parent readback.')


def enforce_preflight(bound, evidence, result):
    """Preserve all gates and distinguish an incomplete read from an access denial."""
    blockers = [c for c in result['blockers'] if c['requirement'] != 'final_artifact']
    failures = evidence.get('read_failures', [])
    if (any(c['requirement'] == 'loader_access' and c['status'] == 'unverified' for c in blockers)
            and access.validate_envelope(bound, evidence) and failures
            and not evidence.get('knownDenial') and 'access_audit' not in evidence
            and not any(c['status'] == 'missing' for c in blockers)):
        # Only local requirement names and classified actions enter the public
        # row error; owner reports and remote messages can contain private data.
        allowed = {r['id'] for r in preflight.requirements(bound['task'])['requirements']}
        stages = sorted({f['requirement'] for f in failures if isinstance(f, dict)
                         and f.get('requirement') in allowed})
        classes = {f.get('failure_class') for f in failures if isinstance(f, dict)}
        failure_class, action = 'catalog mismatch', 'Refresh the current prerequisite metadata through its owning workflow, then resolve this row again.'
        if classes & {'auth_authz', 'auth/authz'}:
            failure_class, action = 'auth/authz', 'Restore the selected Core session or metadata read access, then resolve this row again.'
        elif classes & {'transport_environment', 'transport/environment'}:
            failure_class, action = 'transport/environment', 'Restore the target connection and refresh the prerequisite reads, then resolve this row again.'
        elif classes & {'fusion_api', 'Fusion API'}:
            failure_class, action = 'Fusion API', 'Resolve the failed prerequisite API read through its owner, then resolve this row again.'
        require(False, 'loader_access: Current prerequisite reads are incomplete (' +
                ', '.join(stages or ['metadata']) + '). ' + action, failure_class)
    require(not blockers, '; '.join(c['requirement'] + ': ' + c['next_action'] for c in blockers), 'auth/authz')


class LiveProvider(R.SharedReads):
    """Only the selected community workflow's declared GET operations."""
    read_roots = ('/hcmRestApi/scim/Users', f'/hcmRestApi/resources/{R.VERSION}/workers')

    def __init__(self, project, owner_evidence=None, task=TASK):
        subtype(task)
        self.task = task
        super().__init__(project)
        self.owner_evidence = owner_evidence or {}

    def parent_scope(self):
        """One bounded read budget per parent validation, including revalidation.

        Do not reset a reader's counter or carry stale responses between rows.
        A batch can contain twenty parents; each runs the same single-parent
        checks with a newly bound reader. Association subclasses intentionally
        use the narrower parent owner here.
        """
        previous = getattr(self, '_parent_scope_reader', self)
        require(self.session_failure is None and previous.session_failure is None,
                'Authentication failed; restore the Core session before another parent read.', 'auth/authz')
        fresh = LiveProvider(self.project, owner_evidence=self.owner_evidence, task=self.task)
        require((fresh.host, fresh.environment, fresh.runbook_ref) ==
                (self.host, self.environment, self.runbook_ref),
                'Parent validation environment or Run Book changed.', 'auth/authz')
        self._parent_scope_reader = fresh
        return fresh

    def authorize(self, row, fields, loaded=None, active=None, parent=None):
        task = getattr(self, 'task', TASK)
        req = {'task': task, 'operation': row['operation'], 'environment': self.environment,
               'host': self.host, 'runbook_ref': self.runbook_ref, 'principal': '',
               'row_id': row['row_id'], 'inputs': row['inputs'], 'selector': row['selector'],
               'children': row['children'], 'scope': {'ui_readiness': row['inputs'].get('require_redwood_summary_equivalence', False)},
               'execution_route': 'data_loader'}
        if parent:
            req['object_key'] = str(parent['learningItemId'])
        bound, evidence = foundations.collect(req, self.project, self.owner_evidence.get(row['row_id'] + ':' + row['operation']))
        stamp = {k: evidence[k] for k in ('binding', 'checked_at', 'expires_at')}
        facts = evidence.setdefault('foundations', {})
        if loaded:
            facts['loader_registration'] = {**stamp, 'provider': 'core.data-loader',
                'source': 'Community parent metadata and field assessment', 'checks': [
                    {'name': n, 'result': 'pass', 'evidence_ref': R.loader_fingerprint(*loaded)}
                    for n in ('exact_registration', 'operation_supported', 'all_fields_mapped')]}
        if row['operation'] == 'update':
            facts['manager_safety'] = {**stamp, 'provider': 'learning-catalog.' + task,
                'source': 'Returned parent/userAccess GET', 'checks': [
                    {'name': 'retain_manager', 'result': 'pass' if active else 'fail', 'evidence_ref': fingerprint(active)},
                    {'name': 'exact_subtype', 'result': 'pass' if parent.get('learningItemSubType') == subtype(task) else 'fail',
                     'evidence_ref': fingerprint(parent)}]}
        if row['operation'] == 'update' and 'object_access' not in evidence:
            functional = access.assess_access(bound, evidence)
            if functional.get('status') == 'satisfied' and functional.get('privilege') == 'ORA_WLF_MANAGE_CATALOG_LEARNING_COMMUNITY':
                person = self.session_person(bound['principal'])
                evidence['object_access'] = {**stamp, 'owner': 'learning-catalog.community-manager',
                    'source': 'CommunitiesSecurityUtil.canManageCommunity', 'object_key': str(parent['learningItemId']),
                    'principal': bound['principal'], 'operation': 'update', 'identity_source': 'exact_scim_worker',
                    'person_id': person, 'complete': True, 'community_subtype': subtype(task),
                    'manager_rows': [{k: m.get(k) for k in ('userAccessPersonId', 'userAccessType', 'userAccessStatus')}
                                     for m in active]}
        result = preflight.assess(bound, evidence)
        enforce_preflight(bound, evidence, result)
        if row['operation'] == 'update':
            observation, warnings = assess_update_transport(bound, evidence, loaded)
            evidence['update_transport_assessment'] = observation
            result['warnings'].extend(warnings)
        return {'request': bound, 'evidence': evidence, 'preflight': result, 'warnings': result['warnings']}

    def session_person(self, principal):
        from catalog_identity import exact_user_roles
        page = self.get('/hcmRestApi/scim/Users', {'filter': 'userName eq ' + json.dumps(principal), 'count': '2'})
        exact_user_roles(page, principal)
        info = page['Resources'][0].get('urn:scim:schemas:extension:fa:2.0:faUser', {}).get('workerInformation', {})
        number = info.get('personNumber')
        # PersonNumber is a text business key, not the numeric PersonId.
        # Keep the exact SCIM value and let the exact worker match establish it.
        require(isinstance(number, str) and bool(number.strip())
                and all(ord(c) >= 32 for c in number),
                'Session worker number is unverified.', 'auth/authz')
        rows = self.pages(f'/hcmRestApi/resources/{R.VERSION}/workers', {'q': 'PersonNumber=' + quote(number)})
        if not rows:
            # Learning users can be visible through workersLov while workers is
            # empty. Resolve the exact SCIM business key through its shared owner.
            # Failed reads and ambiguous workers results never enter this route.
            owner = R.module('community_operator_person_owner',
                             'pillars/hcm/learning-management/learning-audience/scripts/person_lookup.py')
            lookup = owner.SharedPersonReads(R.REPO / 'core/auth/fusionEnv.properties',
                                            self.host, self.environment)
            resolved = owner.lookup(lookup.get, {'kind': 'person_number', 'value': number},
                                    {'origin': self.host, 'environment': self.environment})
            worker = resolved.get('person', {})
            require(resolved.get('status') == 'resolved' and worker.get('PersonNumber') == number
                    and isinstance(worker.get('PersonId'), str) and worker['PersonId'].isascii()
                    and worker['PersonId'].isdecimal(),
                    'Shared lookup did not verify the exact SCIM person identity.', 'auth/authz')
            return worker['PersonId']
        require(len(rows) == 1 and str(rows[0].get('PersonNumber')) == number and rows[0].get('PersonId') is not None,
                'Session person cannot be resolved uniquely.', 'auth/authz')
        return str(rows[0]['PersonId'])


def resolve_row(row, reads):
    task = getattr(reads, 'task', TASK)
    op = row['operation']
    parent, active, state = None, [], None
    if op != 'create':
        # Authorization precedes collection reads. Update additionally needs exact object scope below.
        read_row = {**row, 'operation': 'read', 'inputs': {}}
        reads.authorize(read_row, {})
        parent = find(reads, row['selector'])
        if op == 'read':
            return {'status': 'read_complete', 'items': parent if isinstance(parent, list) else [parent],
                    'pagination_complete': True, 'binding': {'host': reads.host, 'environment': reads.environment, 'runbook_ref': reads.runbook_ref}}
        require(parent.get('learningItemStatus') == 'ORA_ACTIVE', 'Only Active parent updates are supported.')
        active = managers(reads, parent)
        require(active, 'At least one active manager is required before update.')
        state = snapshot(parent, active)
    fields = desired_fields(row, parent, task)
    describe = reads.get(R.ROOT + '/describe')
    loaded = reads.loader()
    schema, registration = loaded
    if op == 'create':
        base_inputs = {k: v for k, v in row['inputs'].items() if k not in ('featured_start', 'featured_end')}
        req = {'task': task, 'inputs': base_inputs}
        result = R.validate(req, reads, getattr(reads, 'owner_evidence', {}).get(row['row_id'] + ':create_resolution'))
        require(result['full_request_ready'], '; '.join(c['message'] for c in result['blockers']))
        fields = {**result['resolved_fields'], **{k: v for k, v in fields.items() if k in ('learningItemFeatureStartDate', 'learningItemFeatureEndDate')}}
    else:
        if 'learningItemVisibility' in fields:
            attrs = R.attributes(R.resource(describe, 'learningCommunities'))
            path = R.lookup_path(attrs['learningItemVisibility'])
            R.lookup_metadata(reads.get(path + '/describe'))
            values = reads.pages(path, {'finder': 'LookupTypeFinder;LookupType=ORA_WLF_SS_CMNTY_VISIBILITY'})
            if values and all('EnabledFlag' not in x for x in values):
                codes = reads.pages(f'/fscmRestApi/resources/{R.VERSION}/commonLookups/ORA_WLF_SS_CMNTY_VISIBILITY/child/lookupCodes')
                by_code = {x['LookupCode']: x for x in codes}
                require(len(by_code) == len(codes), 'Duplicate visibility codes.')
                values = [{**v, **{k: val for k, val in by_code.get(v['LookupCode'], {}).items() if k in ('EnabledFlag', 'StartDateActive', 'EndDateActive')}} for v in values]
            requested = fields['learningItemVisibility']
            exact_code = requested if any(v.get('LookupCode') == requested for v in values) else None
            fields['learningItemVisibility'] = R.resolve_lookup(values, exact_code, requested)
        require(not row['inputs'].get('require_redwood_summary_equivalence'),
                'Update Redwood Summary parity requires its unresolved UI business-rule contract.')
    validate_fields(fields, describe, schema, op, task)
    # Existing assessor establishes exact registration, root MERGE and RestAction; PATCH is checked separately above.
    registration_contract.resolve_parent_post(schema, registration, 'learningCommunities', 'ORA_HCM_REST')
    columns = set(schema.sections_by_discriminator['learningCommunities'].attribute_names)
    attrs = {a['AttributeName'] for a in schema.attributes['learningCommunities']}
    if op == 'update':
        template_names = list(schema.sections_by_discriminator['learningCommunities'].attribute_names)
        attribute_names = [a['AttributeName'] for a in schema.attributes['learningCommunities']]
        require(all(template_names.count(name) == 1 for name in
                    ('learningItemNumber', 'effectiveOf', 'RestAction')),
                'PATCH template requires exactly one learningItemNumber, effectiveOf and RestAction.', 'catalog mismatch')
        require(attribute_names.count('learningItemNumber') == 1,
                'PATCH requires exactly one registered learningItemNumber.', 'catalog mismatch')
        require(attribute_names.count('effectiveOf') <= 1,
                'PATCH has duplicate registered effectiveOf mappings.', 'catalog mismatch')
        # effectiveOf is generated by MdmVo, outside the public attribute list.
        # Live transport assessment and any supplied owner evidence are checked below.
        require(isinstance(parent.get('learningItemNumber'), str) and bool(parent['learningItemNumber']), 'Parent number is missing.')
    auth = reads.authorize(row, fields, loaded, active, parent)
    if task == 'manage-topics' and op == 'update' and 'member_contributions' in row['inputs']:
        assess_topic_contributions(auth, parent, fields, describe, loaded)
    changed = fields if op == 'create' else {k: v for k, v in fields.items() if parent.get(k) != v}
    creator = reads.session_person(auth['request']['principal']) if op == 'create' else None
    now = datetime.now(timezone.utc)
    loader_fields = {**changed, 'RestAction': 'POST' if op == 'create' else 'PATCH'}
    if op == 'update':
        loader_fields.update(learningItemNumber=parent['learningItemNumber'], effectiveOf='RangeMode=UPDATE')
    return {'status': 'ready_for_preparation' if changed else 'no_op', 'intended_fields': fields,
            'loader_fields': loader_fields, 'changes': {k: {'old': None if parent is None else parent.get(k), 'new': v} for k, v in changed.items()},
            'defaults': ({k: v for k, v in fields.items() if k not in {FIELDS[x] for x in row['inputs'] if x in FIELDS}} if op == 'create' else {}),
            'expected_effects': ['Active ' + R.TASKS[task][0] + ' parent', 'Separate creator-manager readback'] if op == 'create' else ['Only selected parent fields change'],
            'creator_person_id': creator, 'parent_identity': None if parent is None else {k: parent[k] for k in ('learningItemId', 'learningItemNumber')},
            'state_fingerprint': fingerprint(state), 'state': state, 'metadata_fingerprint': R.loader_fingerprint(*loaded),
            'describe_fingerprint': fingerprint(describe), 'source_fingerprint': source_fingerprint(task),
            'authorization': auth, 'binding': {k: getattr(reads, k) for k in ('host', 'environment', 'runbook_ref')},
            'checked_at': now.isoformat(), 'expires_at': (now + timedelta(minutes=10)).isoformat(),
            'warnings': auth.get('warnings', []) + (result.get('warnings', []) if op == 'create' else [])
                        + ['No atomic post-approval concurrency protection is established.']}
