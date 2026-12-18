"""Assisted exact audience-grant assessment; no role changes or fabricated audits."""
from catalog_access import validate_envelope, assess_access, assess_scope

SOURCE = 'manage-self-paced-learning/references/audience-source-evidence.md#exact-audience-permission'
ROLES = frozenset({'ORA_WLF_LEARNING_SPECIALIST_JOB', 'ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING'})
PRIVILEGE = 'WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV'


def assess(request, evidence, now=None):
    from catalog_preflight import audit_check
    if (request.get('task') != 'manage-learning-paths'
            or request.get('operation') not in ('create', 'update')
            or request.get('execution_route', 'data_loader') != 'data_loader'
            or not validate_envelope(request, evidence, now)
            or evidence.get('identity') != {'userName':request.get('principal'),'source':'verified_oauth_subject'}
            or evidence.get('knownDenial') or evidence.get('read_failures') or evidence.get('identity_failure')):
        raise ValueError('LPT-AUDIENCE-ACCESS: current identity and clean request-bound evidence required')
    has_person = any(v.get('type')=='Person' for v in request.get('audience_intent', []))
    person_scope = evidence.get('foundations', {}).get('person_data_scope', {})
    if has_person and (person_scope.get('status') in ('failed','denied','blocked')
            or any(c.get('result') in ('fail','deny','denied') for c in person_scope.get('checks', []) if isinstance(c,dict))):
        raise ValueError('LPT-AUDIENCE-ACCESS: resolve the explicit selected-person scope denial')
    if 'access_audit' in evidence:
        audit = evidence['access_audit']
        if (not isinstance(audit,dict) or audit.get('owner') != 'hcm-security'
                or not isinstance(audit.get('report_reference'),str) or not audit['report_reference'].strip()
                or not isinstance(audit.get('rows'),list) or not audit['rows']):
            raise ValueError('LPT-AUDIENCE-ACCESS: invalid supplied audit; refresh it before continuing')
        for row in audit['rows']:
            if (not isinstance(row,dict) or row.get('userName') != request['principal']
                    or not isinstance(row.get('resource'),str) or not row['resource'].strip()
                    or not isinstance(row.get('operation'),str) or not row['operation'].strip()
                    or row.get('decision') not in ('allow','deny')):
                raise ValueError('LPT-AUDIENCE-ACCESS: invalid supplied audit row')
            relevant = {('learningItemAudiences','create'),('learningOrganizations','read'),
                        ('learningPaths','read'),('learningPaths',request['operation']),('core.data-loader','create')}
            if any(v.get('type')=='Person' for v in request.get('audience_intent', [])):
                relevant |= {('publicWorkers','read'), ('workers','read'), ('person_data_scope','read')}
            person_denial = has_person and row['resource'] in ('publicWorkers','workers','person_data_scope')
            if row['decision']=='deny' and ((row['resource'],row['operation']) in relevant or person_denial):
                raise ValueError('LPT-AUDIENCE-ACCESS: explicit denial requires security-owner resolution')
    checked = audit_check(request,evidence,'audience_access','learningItemAudiences','create',now)
    if checked['status']=='satisfied':
        return {**checked,'grantsVerified':True,'basis':'effective_access_audit'}
    scim=evidence.get('scim',{})
    if (not isinstance(scim,dict) or scim.get('resource')!='/hcmRestApi/scim/Users'
            or scim.get('userName')!=request['principal'] or scim.get('active') is not True
            or scim.get('complete') is not True or not isinstance(scim.get('roles'),list)
            or any(not isinstance(role,str) or not role.strip() for role in scim['roles'])):
        raise ValueError('LPT-AUDIENCE-ACCESS: collect complete active exact-user SCIM roles or an exact security-owner audit')
    mapped=sorted(ROLES.intersection(scim['roles']))
    if not mapped:
        parent = assess_access(request, evidence, now)
        scope = assess_scope(request, parent, evidence.get('cap'), evidence.get('object_access'))
        if parent['status'] != 'satisfied' or scope['status'] != 'satisfied':
            raise ValueError('LPT-AUDIENCE-ACCESS: establish current path access and scope before continuing')
        return {'status':'satisfied','source':'manage-learning-paths/references/catalog-visibility-and-audience.md#fusion-enforced-audience-permission',
                'basis':'fusion_enforced_assessment','resource':'learningItemAudiences','operation':'create',
                'checked_at':evidence['checked_at'],'grantsVerified':False,'deploymentVerified':False,
                'knownDenial':False,'enforcement':'core.data-loader','assessment_policy':'learning_path_audience',
                'next_action':'Continue exact metadata/group/loader validation and Core approval. Fusion enforces the association; do not retry a denied or uncertain write.',
                'warnings':['Audience-create permission could not be independently verified. Continue through the approved Data Loader operation; Fusion will enforce the permission. Parent access is not an audience grant.']}

    return {'status':'satisfied','source':SOURCE,'basis':'documented_role_chain_assessment',
            'role':mapped[0],'privilege':PRIVILEGE,'resource':'learningItemAudiences','operation':'create',
            'checked_at':evidence['checked_at'],'grantsVerified':False,'deploymentVerified':False,
            'enforcement':'core.data-loader',
            'next_action':'Continue independent metadata/group/loader checks and exact approval; stop on any denial.',
            'warnings':['Audience create is assessed from reviewed JAZN grant evidence and current complete roles; this is not a target-policy export or human security-owner sign-off. Fusion enforces the approved load.']}
