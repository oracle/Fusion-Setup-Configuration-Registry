"""Private Events intake, current contract qualification and learner readback.

All writes belong to the separate retained Core audience Data Loader session.
"""
from copy import deepcopy
from catalog_access import validate_envelope, fingerprint
from community_create_resolver import resource, attributes
from catalog_audience_reads import (ROOT, PATH, DIRECTORIES, literal, numeric_id,
                                require_audience_finder, validate_metadata)
from self_paced_visibility import SOURCE_TYPES

SOURCE = 'event_audience.collect'
FIELDS = {'learningItemId', 'learningItemType', 'sourceType', 'sourceTypeId'}


def selections(request, *, complete=True):
    event = request.get('inputs', {}).get('event', {})
    selected = request.get('audience_intent', [])
    private = event.get('learningItemVisibility', 'PUBLIC') == 'PRIVATE'
    if not isinstance(selected, list):
        raise ValueError('EVT-AUDIENCE: audience must be a list of Person/User Group references')
    if selected and (not private or request.get('operation') not in ('create','activate')):
        raise ValueError('EVT-AUDIENCE: selections apply only to a new Private event; retain and correct them')
    if private and request.get('operation') in ('create','activate') and complete and not selected:
        raise ValueError('EVT-AUDIENCE: select at least one Person or User Group')
    if len(selected) > 100:
        raise ValueError('EVT-AUDIENCE: at most 100 references per event')
    seen = set()
    for row in selected:
        if (not isinstance(row, dict) or set(row) != {'type', 'reference'}
                or not isinstance(row['type'], str) or row['type'] not in SOURCE_TYPES):
            raise ValueError('EVT-AUDIENCE: each selection requires Person or User Group and a reference')
        ref = row['reference']
        allowed = ('number','name','email') if row['type'] == 'Person' else ('number', 'name')
        if (not isinstance(ref, dict) or set(ref) != {'kind', 'value'} or ref['kind'] not in allowed
                or not isinstance(ref['value'], str) or not ref['value'].strip()
                or ref['value'] != ref['value'].strip() or any(ord(c) < 32 or c == '|' for c in ref['value'])):
            raise ValueError('EVT-AUDIENCE: use a person number/name/work email or exact group name/number')
        key = (row['type'], ref['kind'], ref['value'])
        if key in seen:
            raise ValueError('EVT-AUDIENCE: duplicate audience reference')
        seen.add(key)
    return deepcopy(selected)


def email_rows(reads, path, field, value, identifier):
    """Two exact distinct people prove ambiguity without exhausting pagination.

    A partial page can never prove a unique or missing person. Such responses
    still use the existing complete collection reader and its fail-closed bound.
    """
    query = {'q': field+'='+literal(value)}
    page = reads.get(path, {**query, 'offset': '0', 'limit': '2'})
    if (not isinstance(page, dict) or not isinstance(page.get('items'), list)
            or type(page.get('hasMore')) is not bool or page.get('offset', 0) != 0
            or len(page['items']) > 2 or any(not isinstance(row, dict) for row in page['items'])):
        raise ValueError('EVT-AUDIENCE: incomplete work-email lookup page')
    distinct = {numeric_id(row.get(identifier)) for row in page['items'] if row.get(field) == value}
    if len(distinct) > 1:
        raise ValueError('EVT-AUDIENCE: ambiguous work email; select an exact person number')
    return page['items'] if page['hasMore'] is False else reads.pages(path, query)


def resolve(request, reads):
    """Read-only identity resolution; not authority to create associations."""
    result, seen = [], set()
    for choice in selections(request):
        path, name, key, filters = DIRECTORIES[choice['type']]
        ref = choice['reference']; field = filters[ref['kind']]
        if attributes(resource(reads.get(path+'/describe'), name)).get(field, {}).get('queryable') is not True:
            raise ValueError('EVT-AUDIENCE: exact reference lookup not supported')
        rows = (email_rows(reads, path, field, ref['value'], key)
                if choice['type'] == 'Person' and ref['kind'] == 'email'
                else reads.pages(path, {'q': field+'='+literal(ref['value'])}))
        if len(rows) != 1:
            raise ValueError(f"EVT-AUDIENCE: missing or ambiguous reference ({len(rows)} accessible matches); select an exact number")
        if rows[0].get(field) != ref['value']:
            raise ValueError('EVT-AUDIENCE: exact lookup returned a different reference; no audience selected')
        row = rows[0]
        if choice['type'] == 'User Group' and (row.get('status') != 'ORA_ACTIVE'
                or row.get('processingStatus') != 'ORA_PROCESSING_SUCCEEDED'):
            raise ValueError('EVT-AUDIENCE: group must be active and successfully processed')
        pair = (SOURCE_TYPES[choice['type']], numeric_id(row.get(key)))
        if pair in seen:
            raise ValueError('EVT-AUDIENCE: multiple references resolve to the same audience')
        seen.add(pair)
        result.append({'selection': choice, 'sourceType': pair[0], 'sourceTypeId': pair[1]})
    return result


def inspect(schema, registration, describe):
    """Report actual metadata gaps, never interpret registration as write access."""
    issues = []
    if (registration.get('BusObjTopDiscriminator') != ROOT
            or registration.get('RestTopResource') != ROOT
            or registration.get('ObjectType') != 'ADF_REST'):
        issues.append('Exact standalone ADF REST audience registration is required')
    section = schema.sections_by_discriminator.get(ROOT)
    component = schema.components.get(ROOT, {})
    if not section or not FIELDS | {'RestAction'} <= set(section.attribute_names):
        issues.append('Audience template is missing required parent/source fields')
    if component.get('ParentBusObjFileDiscriminator') or component.get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE'):
        issues.append('Standalone MERGE create component is required')
    desc = resource(describe, ROOT)
    try:
        validate_metadata(desc)
    except ValueError as error:
        issues.append(str(error).replace('SPL-AUDIENCE:', 'EVT-AUDIENCE:'))
    # POST omits these exact server-generated fields. Core upload validation
    # explicitly does not make mandatory metadata a blanket DAT requirement.
    from catalog_audience_reads import server_defaulted
    attrs=attributes(desc)
    keys={a.get('AttributeName'):a for a in getattr(schema,'attributes',{}).get(ROOT,[])}
    if (keys.get('learnRelationId',{}).get('AttributeType')!='ORA_SURROGATE_KEY'
            or keys.get('learnRelationId',{}).get('AttributeMapKeyReferenceType')!='LOCAL'
            or keys.get('learnRelationId',{}).get('UserKeyAttrNames')!='learnRelationNumber'
            or keys.get('learnRelationNumber',{}).get('AttributeType')!='ORA_USER_KEY'
            or any(not server_defaulted(k,attrs.get(k,{})) for k in ('learnRelationId','learnRelationNumber','createdById'))):
        issues.append('Generated relation mapping or task/Run Book server-field contract differs from reviewed source')
    # Qualify the local audience task adapter before allowing the parent Draft,
    # rather than discovering a new unsupported rule after it has been created.
    from community_create_handoff import shared, REPO
    from event_task_contract import SKILL, TASK, MESSAGES
    try:
        core=shared('event_audience_precreate_rules','core/data-loader/task-validator/scripts/task_rule_execution.py')
        plan=core.resolve_task_rules(repository_root=REPO,skill_path=SKILL,
                                    task_name='Manage Events',task_code=TASK)
        if not plan.get('ruleResources') or any(r['file'] not in MESSAGES for r in plan['ruleResources']):
            raise ValueError('uncovered task rule')
    except (ValueError,KeyError,TypeError):
        issues.append('Current Events audience task/Run Book rule coverage required')
    return {'status': 'blocked' if issues else 'qualified', 'business_object_id': str(schema.business_object_id),
            'issues': issues, 'metadata_fingerprint': fingerprint(describe),
            'automaticRetry': False, 'execution_enabled': not issues, 'audience_type':'ORA_ELEARNING'}


def collect(request, envelope, reads, now=None):
    from catalog_access_audit import audit_check
    selected = selections(request)
    if not callable(getattr(reads,'audience_loader',None)):
        raise ValueError('EVT-AUDIENCE: current registered audience loader required')
    schema, registration = reads.audience_loader()
    metadata = inspect(schema, registration, reads.get(PATH+'/describe'))
    access = audit_check(request, envelope, 'audience_access', ROOT, 'create')
    # Direct learningItemAudiences create grant in reviewed hcmLearn JAZN;
    # this is independent of parent/CAP privileges. Never override an audit.
    scim=envelope.get('scim',{})
    if (access['status']=='unverified' and 'access_audit' not in envelope
            and not envelope.get('knownDenial') and not envelope.get('read_failures')
            and envelope.get('identity')=={'userName':request['principal'],'source':'verified_oauth_subject'}
            and scim.get('userName')==request['principal'] and scim.get('active') is True
            and scim.get('complete') is True and scim.get('resource')=='/hcmRestApi/scim/Users'
            and 'ORA_WLF_LEARNING_SPECIALIST_JOB' in scim.get('roles',[])):
        access={'status':'satisfied','basis':'direct_audience_delivered_role',
                'source':'manage-events/references/private-audience-source.md#direct-create-grant'}
    issues = list(metadata['issues'])
    # A root-resource allow/role grant cannot waive a failed directory, person
    # scope or loader owner finding. Retain it before attempting resolution.
    if envelope.get('knownDenial') or envelope.get('read_failures') or envelope.get('identity_failure'):
        issues.append('Resolve existing identity, access or read failures before audience execution')
    audit=envelope.get('access_audit')
    if audit is not None:
        if (not isinstance(audit,dict) or audit.get('owner')!='hcm-security'
                or not audit.get('report_reference') or not isinstance(audit.get('rows'),list)):
            issues.append('Current attributable audience/directory audit required')
        else:
            for row in audit['rows']:
                if (not isinstance(row,dict) or row.get('userName')!=request['principal']
                        or row.get('decision') not in ('allow','deny')):
                    issues.append('Invalid audience/directory access audit');break
                if row['decision']=='deny' and row.get('resource') in (
                        ROOT,'publicWorkers','workers','learningOrganizations','person_data_scope','core.data-loader'):
                    issues.append('Explicit audience dependency denial: '+row['resource'])
    for name in ('person_data_scope','audience_access','loader_access'):
        owner=envelope.get('foundations',{}).get(name,{})
        if (validate_envelope(request,owner,now) and (owner.get('status') in ('missing','denied','failed')
                or any(c.get('result')=='fail' for c in owner.get('checks',[]) if isinstance(c,dict)))):
            issues.append('Explicit failed owner finding: '+name)
    rows = []
    if access['status'] != 'satisfied':
        issues.append('Separate learningItemAudiences create access: '+access['status'])
    elif len(issues)==len(metadata['issues']):
        rows = resolve(request, reads)
    fact = {**{k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')},
            'source': SOURCE, 'provider': 'learning-catalog.manage-events',
            'selection': selected, 'rows': rows, 'metadata': metadata,
            'access': access, 'issues': issues, 'execution_enabled': not issues}
    if request.get('phase')=='audience' or request.get('operation')=='activate':
        from event_owner_reads import read_event
        parent,activities=read_event(reads,request.get('object_key'))
        if (str(parent.get('learningItemId'))!=str(request.get('object_id'))
                or parent.get('learningItemStatus')!='ORA_DRAFT' or parent.get('learningItemVisibility')!='PRIVATE'):
            fact['issues'].append('Exact Private Draft parent required')
        fact['parent_snapshot']={'parent':parent,'activities':activities}
        from event_readback import verify
        if verify(reads,request,request['object_key'],expected_status='ORA_DRAFT')['status']!='verified':
            fact['issues'].append('Draft parent/activity graph must match the approved proposal')
        if request.get('operation')=='activate' and rows:
            fact['audience_readback']=readback(reads,parent,rows,audience_type='ORA_ELEARNING')
            if fact['audience_readback']['status']!='verified':fact['issues'].append('Complete exact audience readback required before activation')
        elif request.get('phase')=='audience':
            existing=reads.pages(PATH,{'finder':'findAudienceByLearningItemId;learningItemId='+str(numeric_id(parent['learningItemId']))})
            if existing:fact['issues'].append('Existing audience associations require reconciliation; no automatic replay')
    fact['execution_enabled']=not fact['issues']
    fact['fingerprint'] = fingerprint(fact)
    return fact


def assess(request, fact, now=None):
    try:
        selected = selections(request)
        if (not validate_envelope(request, fact, now) or fact.get('source') != SOURCE
                or fact.get('fingerprint') != fingerprint({k:v for k,v in fact.items() if k != 'fingerprint'})
                or fact.get('selection') != selected):
            raise ValueError('Fresh request-bound audience owner evidence is required')
        return {'status':'satisfied' if fact.get('execution_enabled') is True and not fact['issues'] else 'unverified',
                'reason':'; '.join(fact['issues']) or 'Current audience route, references and access qualified'}
    except (ValueError, KeyError, TypeError) as error:
        return {'status': 'unverified', 'reason': str(error)}


def readback(reads, parent, rows, *, audience_type):
    """Independent complete learner-only readback; no CAP inference or mutation."""
    if (parent.get('learningItemVisibility') != 'PRIVATE' or not rows
            or not isinstance(audience_type, str) or not audience_type.strip()
            or audience_type == 'ORA_LEARN_ADMIN_CATALOG'):
        raise ValueError('EVT-AUDIENCE: Private parent and nonempty resolved audience required')
    item_id = numeric_id(parent.get('learningItemId'))
    require_audience_finder(resource(reads.get(PATH+'/describe'), ROOT))
    actual_rows = reads.pages(PATH, {'finder': 'findAudienceByLearningItemId;learningItemId='+str(item_id)})
    expected = {(r['sourceType'], numeric_id(r['sourceTypeId'])) for r in rows}
    if len(expected) != len(rows) or any(k not in SOURCE_TYPES.values() for k, _ in expected):
        raise ValueError('EVT-AUDIENCE: duplicate or unsupported expected audience')
    actual = set()
    for row in actual_rows:
        pair = (row.get('sourceType'), numeric_id(row.get('sourceTypeId')))
        if (numeric_id(row.get('learningItemId')) != item_id or pair in actual
                or pair[0] not in SOURCE_TYPES.values()
                or row.get('learningItemType') != audience_type):
            raise ValueError('EVT-AUDIENCE: wrong parent/type, CAP contributor, or duplicate association')
        actual.add(pair)
    return {'status': 'verified' if actual == expected else 'partial' if actual < expected else 'mismatch',
            'expected_count': len(expected), 'actual_count': len(actual), 'automaticRetry': False}
