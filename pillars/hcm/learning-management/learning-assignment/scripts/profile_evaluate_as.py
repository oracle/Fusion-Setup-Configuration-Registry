"""Private Evaluate As selection using Core's source-qualified secured V2 read.

No transport, credentials, impersonation or writes. The host selects the declared
reference workflow and supplies same-session Core/identity-owner callbacks.
"""
from copy import deepcopy
from datetime import datetime, timezone
import time
from urllib.parse import urlsplit

import assignment_policy as policy
import profile_configuration as configuration

PATH = '/hcmRestApi/redwood/11.13.18.05/workerSearchesV2'
FIELD = 'runAsPersonId'
FIELDS = frozenset({FIELD, 'processingRule'})
CONTINUOUS = 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'
SCOPE = {'type': 'PersonSearch', 'value': 'EvaluateAsSearch'}
DISPLAY = ['PersonId', 'DisplayName', 'PersonNumber']
FILTERS = [{'name':'AssignmentType','terms':['E','C','N']},
           {'name':'PrimaryAssignmentOnly','value':'True'},
           {'name':'AssignmentStatusType','terms':['ACTIVE','SUSPENDED']}]


class EvaluateAsError(ValueError):
    def __init__(self, code, failure_class='catalog_mismatch'):
        self.code, self.failure_class = code, failure_class
        super().__init__(code)


def _context(context):
    try:
        result = {k:context[k] for k in ('origin','environment','principal','learning_item')}
        if any(not isinstance(v,str) or not v.strip() for v in result.values()): raise ValueError()
        p = urlsplit(result['origin']); p.port
        if (p.scheme!='https' or not p.hostname or p.username or p.password or p.path or p.query
                or p.fragment or any(ord(c)<33 for c in result['origin'])): raise ValueError()
        return result
    except (KeyError,TypeError,ValueError,AttributeError):
        raise EvaluateAsError('EVALUATE_AS_CONTEXT_REQUIRED','input_validation') from None


def _id(value):
    if not policy.positive_id(value): raise EvaluateAsError('EVALUATE_AS_PERSON_ID_REQUIRED','input_validation')
    return str(int(value))


def _text(value):
    if not isinstance(value,str) or not value.strip() or len(value)>255 or any(ord(c)<32 or ord(c)==127 for c in value):
        raise EvaluateAsError('EVALUATE_AS_REFERENCE_REQUIRED','input_validation')
    return value


def _person(row):
    try:
        return {'PersonId':_id(row['PersonId']), 'DisplayName':_text(row['DisplayName']),
                'PersonNumber':_text(row['PersonNumber'])}
    except (KeyError,TypeError,ValueError):
        raise EvaluateAsError('EVALUATE_AS_RESPONSE_INVALID','fusion_api') from None


def resolve(reference, *, context, identity, core_query, current_user=None,
            identity_lookup=None, selected_person_id=None, now=None, clock=time.monotonic):
    """Resolve self/name/number/email/ID, then independently verify scoped eligibility.

    Name searches are fully paged before unique exact matching or explicit
    candidate selection. Number/email use the existing person owner for identity
    discovery only; every identity, including self/IDs, must pass the scoped V2
    PersonId read. Empty results are inconclusive, never proof of access/absence.
    """
    base = _context(context)
    provided_now = now
    now = datetime.now(timezone.utc) if now is None else now
    try:
        if (identity!={'userName':base['principal'],'source':'verified_oauth_subject'}
                or not callable(core_query) or now.utcoffset() is None
                or not isinstance(reference,dict) or set(reference)-{'kind','value'}): raise ValueError()
        kind = reference['kind']
        if kind not in ('current_user','name','person_id','person_number','email'): raise ValueError()
        value = reference.get('value')
        if kind=='current_user' and value is not None: raise ValueError()
        if kind=='person_id': value=_id(value)
        elif kind!='current_user': value=_text(value)
        selected = _id(selected_person_id) if selected_person_id is not None else None
        if selected is not None and kind!='name': raise ValueError()
    except (ValueError,TypeError,KeyError,AttributeError):
        raise EvaluateAsError('EVALUATE_AS_INPUT_REQUIRED','input_validation') from None
    start = clock()
    def read(*, query=None, person_id=None):
        people={};offset=0
        for _ in range(40):
            remaining=60-(clock()-start)
            if remaining<=0: raise EvaluateAsError('EVALUATE_AS_LOOKUP_TIMEOUT','process_timeout')
            filters=deepcopy(FILTERS)
            if person_id is not None: filters.append({'name':'PersonId','terms':[person_id]})
            body={'securityFilters':deepcopy(SCOPE),'displayFields':list(DISPLAY),
                  'filters':filters,'offset':offset,'limit':25}
            if query is not None: body.update(query=query,searchFields=['DisplayName'])
            try:
                payload=core_query(base['origin']+PATH,body,timeout=min(15,remaining))
            except TimeoutError:
                raise EvaluateAsError('EVALUATE_AS_LOOKUP_TIMEOUT','process_timeout') from None
            except Exception as exc:
                status=getattr(exc,'status_code',getattr(exc,'code',None))
                failure=('auth/authz' if isinstance(exc,PermissionError) or status in (401,403)
                         else 'fusion_api' if isinstance(status,int) and 400<=status<600 else 'transport/environment')
                raise EvaluateAsError('EVALUATE_AS_READ_FAILED',failure) from None
            if clock()-start>60: raise EvaluateAsError('EVALUATE_AS_LOOKUP_TIMEOUT','process_timeout')
            try:
                rows=payload['items']
                if (not isinstance(rows,list) or len(rows)>25 or type(payload['hasMore']) is not bool
                        or any(type(payload[k]) is not int for k in ('offset','limit','count'))
                        or payload['offset']!=offset or payload['limit']!=25
                        or payload['count']!=len(rows) or any(payload.get(k) for k in ('error','errors','fault'))): raise ValueError()
                for row in rows:
                    person=_person(row);pid=person['PersonId']
                    if pid in people or person_id is not None and pid!=person_id: raise ValueError()
                    people[pid]=person
                if not payload['hasMore']: return list(people.values())
                if not rows: raise ValueError()
                offset+=len(rows)
            except (KeyError,TypeError,ValueError,AttributeError):
                raise EvaluateAsError('EVALUATE_AS_RESPONSE_INVALID','fusion_api') from None
        raise EvaluateAsError('EVALUATE_AS_LOOKUP_LIMIT','process_timeout')
    if kind=='name':
        candidates=read(query=value)
        if selected is not None:
            matches=[p for p in candidates if p['PersonId']==selected]
        else: matches=[p for p in candidates if p['DisplayName']==value]
        if len(matches)!=1:
            if not candidates: raise EvaluateAsError('EVALUATE_AS_UNRESOLVED')
            return {'status':'selection_required','context':base,'reference':deepcopy(reference),
                    'candidates':candidates,'observed_at':now.isoformat()}
        person=matches[0]
    elif kind=='person_id': person={'PersonId':value}
    else:
        if kind=='current_user':
            if not callable(current_user): raise EvaluateAsError('EVALUATE_AS_SELF_READER_REQUIRED')
            # Reuse Learning Audience person_lookup.current_user, not the UI's
            # userId string or an unverified caller-supplied PersonId.
            own=current_user()
            try:
                configuration._age(own['checked_at'],datetime.now(timezone.utc) if provided_now is None else now,300)
                if (own['validated'] is not True or own['username']!=base['principal']
                        or own['target']!={k:base[k] for k in ('origin','environment')}
                        or not own['source_ref'].startswith('selfDetails/')): raise ValueError()
                person=_person(own['person'])
            except (KeyError,TypeError,ValueError,AttributeError):
                raise EvaluateAsError('EVALUATE_AS_SELF_IDENTITY_REQUIRED') from None
        else:
            if not callable(identity_lookup): raise EvaluateAsError('EVALUATE_AS_IDENTITY_READER_REQUIRED')
            own=identity_lookup({'kind':kind,'value':value})
            if not isinstance(own,dict) or own.get('status')!='resolved': raise EvaluateAsError('EVALUATE_AS_IDENTITY_UNRESOLVED')
            person=_person(own.get('person'))
    first=read(person_id=_id(person['PersonId']))
    if len(first)!=1: raise EvaluateAsError('EVALUATE_AS_UNRESOLVED')
    if any(person.get(k)!=first[0][k] for k in person): raise EvaluateAsError('EVALUATE_AS_IDENTITY_CHANGED')
    if read(person_id=first[0]['PersonId'])!=first: raise EvaluateAsError('EVALUATE_AS_IDENTITY_CHANGED')
    if provided_now is None: now=datetime.now(timezone.utc)
    effective=dict(base,evaluate_as=first[0]['PersonId'])
    body={'context':effective,'person':first[0],'path':PATH,'securityFilters':deepcopy(SCOPE),
          'observed_at':now.isoformat(),'origin':'Inherited/defaulted: current user' if kind=='current_user' else 'User-provided',
          'reference':deepcopy(reference),'selection_verified':True}
    return {'status':'resolved','body':body,'digest':configuration._digest(body)}


def validate_observation(observation, *, context, now, max_age_seconds=300):
    try:
        base=_context(context); body=observation['body'];person=_person(body['person'])
        if (observation['status']!='resolved' or configuration._digest(body)!=observation['digest']
                or any(body['context'].get(k)!=v for k,v in dict(base,evaluate_as=person['PersonId']).items())
                or context.get('evaluate_as')!=person['PersonId'] or body['path']!=PATH
                or body['securityFilters']!=SCOPE or body['selection_verified'] is not True
                or body['origin'] not in ('Inherited/defaulted: current user','User-provided')): raise ValueError()
        configuration._age(body['observed_at'],now,min(max_age_seconds,300))
    except (KeyError,TypeError,ValueError,AttributeError):
        raise EvaluateAsError('CURRENT_EVALUATE_AS_REQUIRED') from None
    return deepcopy(person)


def prepare_evaluate_as(profile, *, origins, observation, schema, describe, context, product_date, now, max_age_seconds=300):
    person=validate_observation(observation,context=context,now=now,max_age_seconds=max_age_seconds)
    if profile.get('processingRule')!=CONTINUOUS: raise EvaluateAsError('EVALUATE_AS_REQUIRES_CONTINUOUS','input_validation')
    attrs=[a for a in describe['Resources'][configuration.ROOT]['attributes'] if a.get('name')==FIELD]
    if (len(attrs)!=1 or attrs[0].get('updatable') is not True or schema.discriminator!=configuration.ROOT
            or schema.object_type!='ADF_REST' or FIELD not in schema.sections_by_discriminator[configuration.ROOT].attribute_names):
        raise EvaluateAsError('CURRENT_EVALUATE_AS_SCHEMA_REQUIRED')
    merged=deepcopy(profile);provenance=deepcopy(origins);errors=[]
    if FIELD in merged and (not policy.positive_id(merged[FIELD]) or _id(merged[FIELD])!=person['PersonId']):
        errors.append({'code':'EVALUATE_AS_NATIVE_CONFLICT','field':FIELD})
    else:
        merged[FIELD]=person['PersonId'];provenance[FIELD]=origins.get(FIELD,observation['body']['origin'])
    body={'profile':merged,'origins':provenance,'expected':{FIELD:person['PersonId']},'context':deepcopy(context),
          'prepared_at':now.isoformat(),'product_date':product_date.isoformat(),'timeline':None,
          'choice_observed_at':[observation['body']['observed_at']],'max_age_seconds':min(max_age_seconds,300),
          'evaluate_as_observation':deepcopy(observation)}
    return {'status':'Needs input' if errors else 'Prepared','issues':errors,'warnings':[],
            'body':body,'digest':configuration._digest(body),'requires_core_capture_and_approval':True}


def bind_evaluate_as_population(prepared, population, **kwargs):
    return configuration.bind_configuration_population(prepared,population,controlled_fields=FIELDS,**kwargs)


def validate_evaluate_as_capture(prepared, records, **kwargs):
    return configuration.validate_configuration_capture(prepared,records,controlled_fields=FIELDS,**kwargs)


def reconcile_evaluate_as(prepared, saved_profile, **kwargs):
    result=configuration.reconcile_configuration(prepared,saved_profile,controlled_fields=FIELDS,**kwargs)
    result['evaluate_as_verified']=result.pop('configuration_verified')
    result['status']='VERIFIED_EVALUATE_AS' if result['evaluate_as_verified'] else 'UNVERIFIED'
    result['recipient_security_verified']=False
    return result
