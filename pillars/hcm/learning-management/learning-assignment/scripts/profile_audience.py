"""Private audience-definition review and secured population comparison.

Provider callbacks must already be selected by the active workflow. There is no
transport, discovery, privilege change or execution approval in this module.
Strict dynamic/BI evaluation requires its selected preview reader. The separate
native-hierarchy preparation preserves the released Fusion-expanded route without
claiming a verified population. A callback is not itself proof of authority.
Keep returned membership and identities in memory only.
"""
from collections import Counter
from copy import deepcopy
from datetime import datetime
import hashlib
import json
import math

import assignment_policy as policy
import profile_loader_keys as loader_keys

TYPES=frozenset(t for values in policy.AUDIENCE_TYPES.values() for t in values)

def prepare_native_hierarchy(criteria, *, manager_observation, context, now, max_age_seconds):
    """Prepare the released Fusion-expanded route, never a verified population.

    The host supplies the current resolve_assignment_person owner observation.
    This pure helper checks its binding/freshness; it cannot attest a real read.
    No learner IDs or eligible count can be derived from the manager's identity.
    """
    try:
        if (not isinstance(criteria, (list, tuple)) or len(criteria)!=1
                or criteria[0].get('assignmentProfileCriteriaType') not in {'ORA_DEST_DIRECT','ORA_DEST_ORG'}):
            raise ValueError()
        defs=definition(criteria)
        if (not isinstance(context,dict) or any(not context.get(k) for k in ('environment','principal','evaluate_as','learning_item'))
                or not isinstance(now,datetime) or now.tzinfo is None
                or type(max_age_seconds) not in (int,float) or not math.isfinite(max_age_seconds) or max_age_seconds<0):
            raise ValueError()
        obs=manager_observation
        if (not isinstance(obs,dict) or obs.get('owner')!='resolve_assignment_person'
                or obs.get('context')!=context or obs.get('status')!='resolved'):
            raise ValueError()
        timestamp=datetime.fromisoformat(obs['observed_at'].replace('Z','+00:00'))
        if timestamp.tzinfo is None or not 0<=(now-timestamp).total_seconds()<=max_age_seconds:
            raise ValueError()
        person=obs['person']; criterion=criteria[0]
        if (not policy.positive_id(person.get('PersonId'))
                or str(int(person['PersonId']))!=defs[0]['identity']
                or not isinstance(person.get('PersonNumber'),str) or not person['PersonNumber'].strip()
                or len(person['PersonNumber'])>255
                or any(ord(c)<32 or ord(c)==127 for c in person['PersonNumber'])
                or criterion.get('assignmentProfileCriteriaTypeNumber')!=person['PersonNumber']
                or policy.present(criterion.get('assignmentProfileCriteriaId'))):
            raise ValueError()
    except (KeyError,TypeError,ValueError,AttributeError,OverflowError):
        return {'status':'Blocked','issues':[{'code':'CURRENT_HIERARCHY_REFERENCE_REQUIRED','field':'audience'}]}
    body={'context':deepcopy(context),'definition':defs,'manager_observed_at':timestamp.isoformat(),
          'eligible_member_count':None,'verification_basis':'native_hierarchy_after_processing'}
    return {'status':'Native hierarchy prepared','issues':[],
            'warnings':[{'code':'PRE_SUBMIT_POPULATION_UNVERIFIED',
                'message':'Fusion will determine the reports during processing. Eligible learner count is not verified before creation; complete result checks are required afterward.'}],
            'evidence':body,'evidence_digest':digest(body),
            'pre_submit_population_verified':False,'assignment_generation_verified':False,
            'requires_complete_business_readback':True,'fdd_audience_compliance':'partial'}

def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()

def definition(criteria):
    if not isinstance(criteria,(list,tuple)) or not criteria:raise ValueError('Audience criteria are required')
    normalized=[]
    for row in criteria:
        typ=row.get('assignmentProfileCriteriaType')
        if typ not in TYPES:raise ValueError('Unsupported audience type')
        if typ=='ORA_DEST_PERSON_FILE':
            identity=row.get('content_sha256')
            if not isinstance(identity,str) or len(identity)!=64:raise ValueError('Bind the reviewed file content digest')
        elif typ=='ORA_DEST_ANALYSIS':
            identity=row.get('reportPath')
            if not isinstance(identity,str) or not identity:raise ValueError('Resolve the exact accessible saved analysis path')
        else:
            identity=row.get('assignmentProfileCriteriaTypeId')
            if not policy.positive_id(identity):raise ValueError('Resolve each criterion to its stable scoped identity')
            identity=str(int(identity))
        normalized.append({'type':typ,'identity':identity})
    return normalized

def evaluate(criteria, *, context, providers, now):
    """Evaluate every selected source under one effective security context.

    providers maps criteria type to its declared preview reader. Each reader
    receives its criterion/context and returns context, criterion_digest,
    evaluated_at (aware ISO timestamp), complete=True and person_ids. Complete
    means the owner has verified its own pagination, eligibility and security.
    This function only verifies the envelope and aggregates, not those assertions.
    """
    defs=definition(criteria)
    if not isinstance(context,dict) or any(not context.get(k) for k in ('environment','principal','evaluate_as','learning_item')):
        raise ValueError('Bind target, caller, selected learning and effective Evaluate As')
    if not isinstance(now,datetime) or now.tzinfo is None:raise ValueError('An aware observation time is required')
    issues=[];warnings=[];counts=Counter();observations=[]
    repeated=[i for i,d in enumerate(defs,1) if defs[:i-1].count(d)]
    if repeated:
        return {'status':'Blocked','issues':[{'code':'RECIPIENT_ALREADY_ADDED','positions':repeated}]}
    for index,(criterion,normalized) in enumerate(zip(criteria,defs),1):
        provider=providers.get(normalized['type'])
        if not callable(provider):
            issues.append({'code':'AUDIENCE_PREVIEW_PROVIDER_REQUIRED','position':index});continue
        try:
            observed=provider(deepcopy(criterion),deepcopy(context))
            timestamp=datetime.fromisoformat(observed['evaluated_at'].replace('Z','+00:00'))
            ids=observed['person_ids']
            if (observed.get('context')!=context or observed.get('criterion_digest')!=digest(normalized)
                    or observed.get('complete') is not True or timestamp.tzinfo is None or timestamp>now
                    or not isinstance(ids,list) or any(not policy.positive_id(p) for p in ids)):
                raise ValueError()
            ids={str(int(p)) for p in ids}
            if normalized['type']=='ORA_DEST_INDIVIDUAL' and ids and ids!={normalized['identity']}:
                raise ValueError()
            if normalized['type']=='ORA_DEST_PERSON_FILE':
                expected=criterion.get('expected_person_ids')
                if (not isinstance(expected,list) or any(not policy.positive_id(p) for p in expected)
                        or ids!={str(int(p)) for p in expected}):raise ValueError()
            counts.update(ids)
            observations.append({'position':index,'definition':normalized,'evaluated_at':timestamp.isoformat(),
                                 'person_ids':sorted(ids),'count':len(ids)})
            if not ids:warnings.append({'code':'EMPTY_CRITERION','position':index})
        except Exception:
            issues.append({'code':'AUDIENCE_PREVIEW_UNVERIFIED','position':index})
    if not counts:issues.append({'code':'EMPTY_OR_UNVERIFIED_AUDIENCE'})
    body={'context':deepcopy(context),'definition':defs,'observations':observations,
          'person_ids':sorted(counts),'eligible_member_count':len(counts),
          'overlapping_member_count':sum(1 for n in counts.values() if n>1)}
    return {'status':'Blocked' if issues else 'Evaluated','issues':issues,'warnings':warnings,
            'evidence':body,'evidence_digest':digest(body),
            'assignment_generation_verified':False}

def validate_evaluation(result, criteria, *, context, now, max_age_seconds):
    """Compare retained private evidence before proposal/capture, not approval."""
    try:
        if result.get('status')!='Evaluated' or result.get('issues'):raise ValueError()
        body=result['evidence']
        if body['context']!=context or body['definition']!=definition(criteria) or digest(body)!=result['evidence_digest']:
            raise ValueError()
        if body['eligible_member_count']<1 or not body['observations']:raise ValueError()
        if (not isinstance(now,datetime) or now.tzinfo is None or type(max_age_seconds) not in (int,float)
                or not math.isfinite(max_age_seconds) or max_age_seconds<0):
            raise ValueError()
        for observed in body['observations']:
            elapsed=(now-datetime.fromisoformat(observed['evaluated_at'])).total_seconds()
            if elapsed<0 or elapsed>max_age_seconds:raise ValueError()
    except (KeyError,TypeError,ValueError,AttributeError):
        return [{'code':'CURRENT_SECURED_AUDIENCE_REQUIRED','field':'audience'}]
    return []

def compare_evaluations(previous,current):
    """Any definition/security/membership change requires affected proposal revision."""
    if previous.get('status')!='Evaluated' or current.get('status')!='Evaluated':return 'Blocked'
    if any(digest(r.get('evidence'))!=r.get('evidence_digest') for r in (previous,current)):return 'Blocked'
    keys=('context','definition','person_ids')
    return 'Unchanged' if all(previous['evidence'][k]==current['evidence'][k] for k in keys) else 'Revise proposal'

def build_individual_population(profile, people, *, schema):
    """Construct one native root and all Person criteria using current Core keys.

    people contains independent current PersonId/PersonNumber results. No generated
    criterion IDs or attachment descendants are added. Core owns capture and the
    final approval. Secured nonempty evaluation must pass separately.
    """
    if not people or len(people)>10000:raise ValueError('Supply the complete bounded resolved Person collection')
    if profile.get('RestAction','POST')!='POST':raise ValueError('Only a new profile POST is supported')
    criteria=[]
    for person in people:
        if not policy.positive_id(person.get('PersonId')) or not isinstance(person.get('PersonNumber'),str) or not person['PersonNumber'].strip():
            raise ValueError('Current person identities are required')
        criteria.append({'RestAction':'POST','AssignmentProfileImportKey':profile.get('AssignmentProfileImportKey'),
            'assignmentProfileCriteriaType':'ORA_DEST_INDIVIDUAL','assignmentProfileCriteriaTypeId':str(int(person['PersonId'])),
            'assignmentProfileCriteriaTypeNumber':person['PersonNumber']})
    if len({r['assignmentProfileCriteriaTypeId'] for r in criteria})!=len(criteria):raise ValueError('Recipient already added')
    root=dict(profile,RestAction='POST');root_name='learningAssignmentProfiles';child='learningAssignmentProfileCriteria'
    errors=policy.validate_execution_scope('create',root,criteria)
    errors+=policy.validate_profile('create',{k:v for k,v in root.items() if k not in ('RestAction','AssignmentProfileImportKey')})
    if errors:raise ValueError(errors[0]['code'])
    try:
        parent=loader_keys.parent_key(schema, child)
        if (schema.discriminator!=root_name or schema.object_type!='ADF_REST'
                or schema.components[child]['ParentBusObjFileDiscriminator']!=root_name
                or parent['AttributeMapKeyReferenceType']!='PARENT' or parent['UserKeyAttrNames']!='AssignmentProfileImportKey'
                or not isinstance(root.get('AssignmentProfileImportKey'),str) or not root['AssignmentProfileImportKey'].strip()
                or not set(root)<=set(schema.sections_by_discriminator[root_name].attribute_names)
                or any(not set(c)<=set(schema.sections_by_discriminator[child].attribute_names) for c in criteria)):
            raise ValueError()
    except (KeyError,AttributeError,StopIteration,ValueError):raise ValueError('CURRENT_PERSON_CRITERIA_MAPPING_REQUIRED') from None
    return {root_name:[deepcopy(root)],child:criteria}


def reconcile_individuals(expected_profile, people, catalog_item, saved_profile,
        criteria, records, *, family, load_succeeded, criteria_complete, records_complete):
    """Verify multiple saved Person criteria and exact generated learner outcomes.

    Core receipts and current complete returned links must be checked by the host.
    This attests a snapshot only, never future Continuous cycles or ESS/search.
    """
    import direct_reports as shared
    import person_list_attachment as file_checks
    def blocked(code):return {'status':'UNVERIFIED','result_code':1,'errors':[{'code':code}],
                              'future_processing_verified':False,'ingestion_eligible':False}
    if load_succeeded is not True or criteria_complete is not True or records_complete is not True:
        return blocked('PERSON_READBACK_INCOMPLETE')
    try:
        expected={str(int(p['PersonId'])):p['PersonNumber'] for p in people}
        if (not expected or len(expected)!=len(people) or any(not policy.positive_id(p['PersonId'])
                or not isinstance(p.get('PersonNumber'),str) or not p['PersonNumber'].strip() for p in people)):
            return blocked('PERSON_BASELINE_REQUIRED')
        if policy.validate_catalog_item(expected_profile,catalog_item,family=family):return blocked('PERSON_CATALOG_MISMATCH')
        profile_id=saved_profile['assignmentProfileId'];item_id=catalog_item['learningItemId']
        if (not policy.positive_id(profile_id) or saved_profile.get('assignmentProfileStatus')!='ORA_ASSIGN_ACTIVE'
                or str(saved_profile.get('learningItemId'))!=str(item_id)
                or saved_profile.get('learningItemType')!=policy.PROFILE_ITEM_TYPES[family]
                or any(not shared._same_profile_value(k,v,saved_profile.get(k)) for k,v in expected_profile.items()
                    if k not in shared.CONTROL_FIELDS|{'assignmentProfileStatus'})):
            return blocked('PERSON_PROFILE_MISMATCH')
        saved={};criterion_ids=set()
        for criterion in criteria:
            if not policy.positive_id(criterion.get('assignmentProfileCriteriaTypeId')):return blocked('PERSON_CRITERIA_MISMATCH')
            pid=str(int(criterion['assignmentProfileCriteriaTypeId']))
            cid=criterion.get('assignmentProfileCriteriaId')
            if (criterion.get('assignmentProfileCriteriaType')!='ORA_DEST_INDIVIDUAL'
                    or str(criterion.get('assignmentProfileId'))!=str(profile_id)
                    or not policy.positive_id(cid) or str(int(cid)) in criterion_ids or pid in saved):
                return blocked('PERSON_CRITERIA_MISMATCH')
            saved[pid]=criterion.get('assignmentProfileCriteriaTypeNumber');criterion_ids.add(str(int(cid)))
        if saved!=expected:return blocked('PERSON_CRITERIA_MISMATCH')
        if expected_profile.get('assignmentType')=='ORA_REQUIRE_ASSIGNMENT' and expected_profile.get('assignmentDueDateType')=='ORA_SPECIFIC_DATE':
            if any(r.get('assignmentStatus')=='ORA_ASSN_REC_ACTIVE' and not shared._same_profile_value(
                    'assignmentDueDate',expected_profile.get('assignmentDueDate'),r.get('assignmentDueDate')) for r in records):
                return blocked('PERSON_DUE_DATE_MISMATCH')
        # The public VO outer-joins assignment records. For an Active profile
        # it emits ORA_ERROR when that join has no row; record/person/item IDs
        # and reason can therefore all be null. Do not invent IDs from criteria
        # or interpret these placeholders as identified learner failures.
        if records and all(isinstance(r,dict)
                and str(r.get('assignmentProfileId'))==str(profile_id)
                and r.get('assignmentProcessingStatus')=='ORA_ERROR'
                and r.get('assignmentStatus') is None
                and all(r.get(f) is None for f in ('assignmentRecordId','assignedToId','learningItemId'))
                for r in records):
            return dict(blocked('PERSON_ASSIGNMENT_IDENTITY_UNAVAILABLE'),profile_verified=True,
                criteria_verified=True,business_status='unverified',expected_people=len(expected),
                observed_records=len(records),unidentified_processing_entries=len(records),
                verified_assignment_count=0)
        result=file_checks.reconcile_assignments({'expected_people':tuple(expected.items())},records,
            profile_id=str(profile_id),learning_item_id=str(item_id),
            assignment_type=expected_profile['assignmentType'],complete=True)
        return dict(result,profile_verified=True,criteria_verified=True,
                    verification_basis='captured_people_and_complete_person_criteria',ingestion_eligible=False)
    except (KeyError,TypeError,ValueError,AttributeError):return blocked('PERSON_READBACK_SHAPE')
