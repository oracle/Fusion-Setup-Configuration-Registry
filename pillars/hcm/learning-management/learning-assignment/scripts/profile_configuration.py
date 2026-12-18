"""Private renewal/validity preparation, Core-capture comparison and readback.

No transport, source capture, payload serialization, approval or submission.
The host supplies genuine current Core schema/Describe/choice observations;
these checks cannot attest the authority of caller-provided dictionaries.
Keep preparations, payload values and integrity digests in memory only.
"""
from collections.abc import Mapping
from copy import deepcopy
from datetime import date, datetime
import hashlib
import json
import math

import profile_renewal as rules
import profile_choices as lookups
import assignment_policy as policy
import profile_item_defaults as item_defaults
import profile_values as values

ROOT='learningAssignmentProfiles'
RENEWAL_FIELDS=frozenset({'renewalPeriod','renewalOption','reassignNumber','reassignUOM',
    'reassignOnDay','reassignOnMonth','dueInNumber','dueInUOM','dueOnDay','dueMonth'})
EXPIRY_FIELDS=frozenset({'validityPeriodExpiryRule','validityPeriodExpiryNumber',
    'validityPeriodExpiryUOM','validityPeriodExpiryFrom','validityPeriodExpiryDay','validityPeriodExpiryMonth'})
PRIOR_FIELDS=frozenset({'retakeRule','retakeInNumber','retakeInUnitOfMeasure',
    'retakeWhenCompletedBeforeDate','existingCompletionValidityRule'})
FIELDS=RENEWAL_FIELDS|EXPIRY_FIELDS|PRIOR_FIELDS|{'enableRenewals','validityPeriodBeginRule'}
NUMBERS=values.CONFIGURATION_NUMBERS
PRIOR_CODES={'Reassign regardless':'ORA_RETAKE_LEARNING',"Don't reassign":'ORA_EXEMPT_LEARNING',
    'Before date':'ORA_RETAKE_WITH_EXEMPT_DATE','Older than duration':'ORA_RETAKE_LEARN_COMPL_BEFORE'}
BEGIN_CODES={'Completion date':'ORA_AFT_COMP','Due date':'ORA_AFT_DUEDATE'}
EXISTING_CODES={'After learner completes new assignment':'ORA_FORCE_RETAKE_EXP_COMPL_CD',
    'On new assignment due date':'ORA_FORCE_RETAKE_EXP_COMPL_DD',
    'On new assignment start date':'ORA_FORCE_RETAKE_EXP_COMPL_AD',
    'Calculate from renewal values':'ORA_FORCE_RETAKE_EXP_COMPL_RN'}
CHOICE_FIELDS={
    **{f:'assignmentDueInUnits' for f in ('dueInUOM','reassignUOM','validityPeriodExpiryUOM')},
    **{f:'validityPeriodExpiryMonth' for f in ('dueMonth','reassignOnMonth','validityPeriodExpiryMonth')},
    **{f:f for f in ('renewalPeriod','renewalOption','validityPeriodBeginRule',
        'validityPeriodExpiryFrom','validityPeriodExpiryRule','retakeRule',
        'retakeInUnitOfMeasure','existingCompletionValidityRule')}}


def _digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()


def _present(value):
    return value is not None and (not isinstance(value,str) or bool(value.strip()))


def _same(field,expected,actual):
    if isinstance(actual,bool):return False
    if field=='runAsPersonId':
        return policy.positive_id(expected) and policy.positive_id(actual) and int(expected)==int(actual)
    if field in NUMBERS:
        return values.numeric_equal(expected,actual)
    if field=='retakeWhenCompletedBeforeDate':
        try:
            a=date.fromisoformat(expected)
            b=datetime.fromisoformat(actual.replace('Z','+00:00')).date() if 'T' in actual else date.fromisoformat(actual)
            return a==b
        except (TypeError,ValueError,AttributeError):return False
    return type(actual) is str and str(expected)==actual


def _age(observed,now,maximum):
    if (not isinstance(now,datetime) or now.utcoffset() is None
            or type(maximum) not in (int,float) or not math.isfinite(maximum) or not 0<=maximum<=1800):
        raise ValueError('Bound current evidence to an aware time and at most 30 minutes')
    stamp=datetime.fromisoformat(observed.replace('Z','+00:00'))
    if stamp.utcoffset() is None or not 0<=(now-stamp).total_seconds()<=maximum:
        raise ValueError('Stale or future configuration evidence')


def models_from_defaults(profile, *, renewal_model=None, validity_model=None, choices=None):
    """Translate the effective native defaults into the existing business models.

    Called only for a validated selected-item observation. User structured
    models override the inherited groups; raw user fields already won during
    default resolution and remain subject to explicit-conflict checks. Missing
    values stay missing for ordinary field validation, never invented policy.
    """
    units = {v: k for k, v in rules.NATIVE_UNITS.items()}
    months = {v: i+1 for i, v in enumerate(rules.NATIVE_MONTHS)}
    timing = {v: k for k, v in rules.NATIVE_TIMING.items()}
    begin = {v: k for k, v in BEGIN_CODES.items()}
    def duration(number, unit, when=None):
        group = {'number': profile.get(number), 'unit': units.get(profile.get(unit))}
        if when is not None:
            group['when'] = when
        return group
    renewal = deepcopy(renewal_model)
    if renewal is None and profile.get('enableRenewals') == 'Y':
        rule = {v: k for k, v in rules.NATIVE_PERIODS.items()}.get(profile.get('renewalPeriod'))
        renewal = {'rule': rule}
        if rule == rules.FIXED_START:
            renewal.update(cadence=duration('reassignNumber', 'reassignUOM'),
                due=duration('dueInNumber', 'dueInUOM', 'After start date'),
                calendar={'day': profile.get('reassignOnDay')})
            if profile.get('reassignUOM') != 'ORA_MONTHS':
                renewal['calendar']['month'] = months.get(profile.get('reassignOnMonth'))
        else:
            renewal['start'] = duration('reassignNumber', 'reassignUOM',
                timing.get(profile.get('renewalOption'), ''))
            if rule == rules.FIXED_DUE:
                renewal.update(cadence=duration('dueInNumber', 'dueInUOM'),
                    calendar={'day': profile.get('dueOnDay'), 'month': months.get(profile.get('dueMonth'))})
            else:
                renewal['due'] = duration('dueInNumber', 'dueInUOM', 'After most recent completion date')
    model = {'begin': begin.get(profile.get('validityPeriodBeginRule'))}
    if renewal is not None:
        model['validity'] = {'mode': 'Derived from renewals'}
    else:
        mode = {'ORA_EXP_NEVER': 'Never', 'ORA_EXP_RELATIVE_DATE': 'Relative date',
                'ORA_EXP_DATE': 'Calendar date'}.get(profile.get('validityPeriodExpiryRule'))
        validity = {'mode': mode}
        if mode == 'Relative date':
            validity.update(number=profile.get('validityPeriodExpiryNumber'),
                unit=units.get(profile.get('validityPeriodExpiryUOM')),
                anchor=begin.get(profile.get('validityPeriodExpiryFrom')))
        elif mode == 'Calendar date':
            validity.update(number=profile.get('validityPeriodExpiryNumber'),
                unit='Calendar Years' if profile.get('validityPeriodExpiryUOM') == 'ORA_CAL_YEARS' else None,
                day=profile.get('validityPeriodExpiryDay'), month=months.get(profile.get('validityPeriodExpiryMonth')))
        model['validity'] = validity
    prior = {v: k for k, v in PRIOR_CODES.items()}.get(profile.get('retakeRule'))
    model['prior'] = {'rule': prior}
    if prior == 'Before date':
        model['prior']['date'] = profile.get('retakeWhenCompletedBeforeDate')
    elif prior == 'Older than duration':
        matches = [r.get('meaning') for r in (choices or {}).get('retakeInUnitOfMeasure', {}).get('choices', [])
                   if r.get('code') == profile.get('retakeInUnitOfMeasure')]
        model['prior'].update(number=profile.get('retakeInNumber'), unit=matches[0] if len(matches) == 1 else None)
    if prior != "Don't reassign":
        model['expire_current'] = {v: k for k, v in EXISTING_CODES.items()}.get(profile.get('existingCompletionValidityRule'))
    if validity_model is not None:
        # Each provided business group replaces its inherited group. Preserve
        # invalid/unknown input for the existing validator instead of repairing it.
        if not isinstance(validity_model, dict):
            return renewal, deepcopy(validity_model)
        model.update(deepcopy(validity_model))
        if isinstance(model.get('prior'), dict) and model['prior'].get('rule') == "Don't reassign" and 'expire_current' not in validity_model:
            model.pop('expire_current', None)
    return renewal, model


def _validity_fields(model, *, assignment_type, renewals, product_date, choices, origin):
    errors=rules.validate_validity_and_prior(model,assignment_type=assignment_type,
        renewals=renewals,product_date=product_date)
    if errors:return {},errors
    result={};begin=model.get('begin')
    if begin not in BEGIN_CODES:
        return {},[{'code':'VALIDITY_BEGIN_REQUIRED','field':'validity.begin'}]
    if assignment_type=='Voluntary' and begin!='Completion date':
        return {},[{'code':'VOLUNTARY_DUE_ANCHOR','field':'validity.begin'}]
    result['validityPeriodBeginRule']=BEGIN_CODES[begin]
    validity=model['validity'];mode=validity['mode']
    if not renewals:
        result['validityPeriodExpiryRule']={'Never':'ORA_EXP_NEVER',
            'Relative date':'ORA_EXP_RELATIVE_DATE','Calendar date':'ORA_EXP_DATE'}[mode]
        if mode=='Relative date':
            result.update(validityPeriodExpiryNumber=values.integer(validity['number']),
                validityPeriodExpiryUOM=rules.NATIVE_UNITS[validity['unit']],
                validityPeriodExpiryFrom=BEGIN_CODES[validity['anchor']])
        elif mode=='Calendar date':
            result.update(validityPeriodExpiryNumber=values.integer(validity['number']),
                validityPeriodExpiryUOM='ORA_CAL_YEARS',validityPeriodExpiryDay=values.integer(validity['day']),
                validityPeriodExpiryMonth=rules.NATIVE_MONTHS[values.integer(validity['month'])-1])
    prior=model['prior'];result['retakeRule']=PRIOR_CODES[prior['rule']]
    if prior['rule']=='Before date':result['retakeWhenCompletedBeforeDate']=prior['date']
    if prior['rule']=='Older than duration':
        result['retakeInNumber']=values.integer(prior['number'])
        try:
            result['retakeInUnitOfMeasure']=lookups.code_for_meaning(choices['retakeInUnitOfMeasure'],
                prior['unit'],attribute='retakeInUnitOfMeasure',origin=origin,product_date=product_date)
        except (KeyError,TypeError,ValueError):
            errors.append({'code':'CURRENT_RETAKE_UNIT_REQUIRED','field':'prior.unit'})
    if prior['rule']!="Don't reassign":
        expiry=model.get('expire_current')
        if expiry not in EXISTING_CODES:errors.append({'code':'EXISTING_COMPLETION_RULE_REQUIRED','field':'expire_current'})
        else:result['existingCompletionValidityRule']=EXISTING_CODES[expiry]
    elif 'expire_current' in model:
        errors.append({'code':'INAPPLICABLE_PRIOR_EXPIRY','field':'expire_current'})
    return result,errors


def prepare_configuration(profile, *, origins, renewal_model, validity_model,
        schema, describe, choices, context, product_date, now, time_zone, max_age_seconds=300, family=None):
    """Resolve an exact profile configuration before normal Core source creation.

    Explicit native conflicts block. Inherited obsolete fields are removed and
    reported; origin information survives. Passing here permits Core capture,
    not loading. Current choices must originate in declared owner reads.
    """
    if (not all(isinstance(v,Mapping) for v in (profile,origins,context,choices))
            or not isinstance(now,datetime) or now.utcoffset() is None or type(product_date) is not date):
        raise ValueError('Current mappings, aware observation time and product date required')
    original=deepcopy(profile);merged=deepcopy(profile);errors=[];blockers=[];warnings=[]
    field_origins=deepcopy(origins);expected={};timeline=None
    def fail(code,field='configuration'):blockers.append({'code':code,'field':field})
    try:
        if not isinstance(context,dict) or any(not context.get(k) for k in ('origin','environment','principal','learning_item')):
            raise ValueError()
        _age(now.isoformat(),now,max_age_seconds)
        if type(product_date) is not date:raise ValueError()
    except (TypeError,ValueError,AttributeError):fail('CURRENT_CONFIGURATION_CONTEXT_REQUIRED')
    assignment_type={'ORA_REQUIRE_ASSIGNMENT':'Required','ORA_JOIN_ASSIGNMENT':'Voluntary'}.get(profile.get('assignmentType'))
    if assignment_type is None:fail('CURRENT_ASSIGNMENT_TYPE_REQUIRED','assignmentType')
    renewals=renewal_model is not None
    expected['enableRenewals']='Y' if renewals else 'N'
    if renewal_model is None and profile.get('enableRenewals')=='Y':
        fail('RENEWAL_BUSINESS_MODEL_REQUIRED')
    if renewals:
        family=({'course':'Course','learning_path':'Learning Path','self_paced':'Self-Paced Learning','event':'Event'}.get(family)
                or {'ORA_COURSE':'Course','ORA_SPECIALIZATION':'Learning Path','ORA_ELEARNING':'Self-Paced Learning'}.get(profile.get('learningItemType')))
        checked=rules.validate_renewal(renewal_model,assignment_type=assignment_type,family=family,
            validation_at=now,time_zone=time_zone)
        errors+=checked['issues'];warnings+=checked.get('warnings',[]);timeline=checked.get('timeline')
        if timeline is None or timeline.get('status')!='Validated':fail('CURRENT_RENEWAL_TIMELINE_REQUIRED')
        expected.update(checked.get('native_candidate',{}))
    if validity_model is None:fail('COMPLETION_POLICY_MODEL_REQUIRED')
    else:
        fields,findings=_validity_fields(validity_model,assignment_type=assignment_type,renewals=renewals,
            product_date=product_date,choices=choices,origin=context.get('origin'))
        expected.update(fields);errors+=findings
    if not errors and not blockers:
        try:
            attrs=describe['Resources'][ROOT]['attributes'];attrs_by_name={a['name']:a for a in attrs}
            allowed=set(schema.sections_by_discriminator[ROOT].attribute_names)
            if (schema.discriminator!=ROOT or schema.object_type!='ADF_REST' or len(attrs_by_name)!=len(attrs)
                    or not set(expected)<=allowed or any(attrs_by_name[f].get('updatable') is not True for f in expected)):
                raise ValueError()
            for field,value in expected.items():
                if field not in CHOICE_FIELDS:continue
                attribute=CHOICE_FIELDS[field];observed=choices[attribute]
                _age(observed['observed_at'],now,max_age_seconds)
                if (observed.get('attribute')!=attribute or observed.get('origin')!=context['origin']
                        or observed.get('product_date')!=product_date.isoformat()
                        or observed.get('lookup_type')!=lookups.lookup_type(attribute)
                        or observed.get('complete') is not True):raise ValueError()
                matches=[r for r in observed['choices'] if r.get('code')==value]
                if len(matches)!=1:raise ValueError()
        except (KeyError,AttributeError,TypeError,ValueError):fail('CURRENT_CONFIGURATION_SCHEMA_OR_CHOICES_REQUIRED')
    removed=[]
    observed_times=sorted({choices[a]['observed_at'] for f,a in CHOICE_FIELDS.items()
        if f in expected and isinstance(choices.get(a),Mapping) and 'observed_at' in choices[a]})
    for field in FIELDS:
        if field in expected:
            if field in profile and not _same(field,str(expected[field]),profile[field]):
                if origins.get(field)=='User-provided':
                    errors.append({'code':'CONFIGURATION_NATIVE_CONFLICT','field':field})
                    continue
            merged[field]=expected[field]
            if not _same(field,str(expected[field]),profile.get(field)):
                field_origins[field]='Resolved: business configuration'
        elif field in merged:
            if origins.get(field)=='User-provided':
                errors.append({'code':'OBSOLETE_EXPLICIT_CONFIGURATION','field':field})
            else:
                merged.pop(field);field_origins.pop(field,None);removed.append(field)
    body={'profile':merged,'origins':field_origins,'expected':expected,'context':deepcopy(context),
        'prepared_at':now.isoformat(),'product_date':product_date.isoformat(),'timeline':timeline,
        'choice_observed_at':observed_times,'max_age_seconds':max_age_seconds,
        'removed_inherited_fields':sorted(removed),'renewal_model':deepcopy(renewal_model),
        'validity_model':deepcopy(validity_model)}
    return {'status':'Needs input' if errors else 'Blocked' if blockers else 'Prepared',
        'issues':errors+blockers,'warnings':warnings,'body':body,'digest':_digest(body),
        'requires_core_capture_and_approval':True,'source_changed':original!=merged}


def validate_preparation(prepared, *, context, now, max_age_seconds=300):
    try:
        if prepared.get('status')!='Prepared' or prepared.get('issues'):raise ValueError()
        body=prepared['body']
        if _digest(body)!=prepared['digest'] or body['context']!=context:raise ValueError()
        maximum=min(max_age_seconds,body['max_age_seconds'])
        _age(body['prepared_at'],now,maximum)
        for stamp in body['choice_observed_at']:_age(stamp,now,maximum)
        if body.get('evaluate_as_observation') is not None:
            import profile_evaluate_as
            person=profile_evaluate_as.validate_observation(body['evaluate_as_observation'],
                context=context,now=now,max_age_seconds=min(maximum,300))
            if str(body['profile'].get('runAsPersonId'))!=person['PersonId']:raise ValueError()
        if body.get('learning_default_observation') is not None:
            observation=body['learning_default_observation']
            item_defaults.validate_observation(observation,catalog_item=observation['body']['identity'],
                family=observation['body']['family'],assignment_type=body['profile']['assignmentType'],
                context=context,now=now,max_age_seconds=min(maximum,300))
        if body['timeline']:
            stamp=datetime.fromisoformat(body['timeline']['validation_at'])
            # Calendar comparisons must be recalculated on another local date.
            from zoneinfo import ZoneInfo
            zone=ZoneInfo(body['timeline']['time_zone'])
            if stamp.astimezone(zone).date()!=now.astimezone(zone).date():raise ValueError()
    except (KeyError,TypeError,ValueError,AttributeError):
        return [{'code':'CURRENT_CONFIGURATION_PREPARATION_REQUIRED','field':'configuration'}]
    return []


def validate_configuration_capture(prepared, captured_records, *, context, now, max_age_seconds=300, controlled_fields=None):
    """Compare an exact selected batch with Core awaiting_task_rules records.

    Call with every configured root in the selected batch, not an edited source
    reread from disk. This validates input equality only; Core owns capture trust.
    """
    errors=[];expected={}
    for item in prepared:
        errors+=validate_preparation(item,context=context,now=now,max_age_seconds=max_age_seconds)
        if not isinstance(item,Mapping):continue
        body=item.get('body',{});key=body.get('profile',{}).get('AssignmentProfileImportKey')
        if not isinstance(key,str) or not key or key in expected:
            errors.append({'code':'CONFIGURATION_CAPTURE_IDENTITY','field':'AssignmentProfileImportKey'})
        expected[key]=body.get('profile',{})
    try:
        rows=[]
        for source in captured_records:
            for section in source['sections']:
                if section['discriminator']!=ROOT:continue
                headers=section['headers']
                if len(set(headers))!=len(headers):raise ValueError()
                for row in section['rows']:
                    if len(row)!=len(headers):raise ValueError()
                    rows.append(dict(zip(headers,row)))
        keys=[r.get('AssignmentProfileImportKey') for r in rows]
        if not expected or len(keys)!=len(set(keys)) or set(keys)!=set(expected):raise ValueError()
        for row in rows:
            wanted=expected[row['AssignmentProfileImportKey']]
            for field in FIELDS if controlled_fields is None else controlled_fields:
                if (_present(wanted.get(field)) and not _same(field,str(wanted[field]),row.get(field))
                        or not _present(wanted.get(field)) and _present(row.get(field))):
                    errors.append({'code':'CONFIGURATION_CAPTURE_MISMATCH','field':field})
    except (KeyError,TypeError,ValueError,AttributeError):
        errors.append({'code':'CONFIGURATION_CAPTURE_SHAPE_OR_SCOPE','field':'configuration'})
    return errors


def bind_configuration_population(prepared, population, *, import_key, context, now, max_age_seconds=300, controlled_fields=None):
    """Bind a private preparation to its exact native source root before capture.

    Reuse the existing Person/FILE/hierarchy source builder. This does not change
    its rows or serialize them. A source key is technical linkage, not a generated
    Fusion profile ID/number. Build the final proposal after this binding.
    """
    errors=validate_preparation(prepared,context=context,now=now,max_age_seconds=max_age_seconds)
    if errors:raise ValueError(errors[0]['code'])
    if not isinstance(import_key,str) or not import_key.strip():raise ValueError('CONFIGURATION_CAPTURE_IDENTITY')
    roots=[r for r in population.get(ROOT,[]) if r.get('AssignmentProfileImportKey')==import_key]
    if len(roots)!=1:raise ValueError('CONFIGURATION_CAPTURE_IDENTITY')
    root=roots[0];body=deepcopy(prepared['body']);expected=body['profile']
    if root.get('RestAction')!='POST':raise ValueError('CONFIGURATION_CREATE_REQUIRED')
    for field,value in expected.items():
        if field in ('RestAction','AssignmentProfileImportKey'):continue
        if str(value)!=str(root.get(field)) and not (
                field in values.NUMBERS and values.equal(field,value,root.get(field))
                or field in FIELDS and _same(field,str(value),root.get(field))):
            raise ValueError('CONFIGURATION_POPULATION_MISMATCH')
    for field in (FIELDS if controlled_fields is None else controlled_fields)-set(expected):
        if _present(root.get(field)):raise ValueError('CONFIGURATION_POPULATION_MISMATCH')
    if expected.get('AssignmentProfileImportKey') not in (None,import_key):raise ValueError('CONFIGURATION_CAPTURE_IDENTITY')
    body['profile']['AssignmentProfileImportKey']=import_key
    result=deepcopy(prepared);result['body']=body;result['digest']=_digest(body)
    return result


def _readback_identity_matches(expected, saved, context, receipt_id, resolved_number):
    if (not isinstance(saved, Mapping) or not policy.positive_id(saved.get('assignmentProfileId'))
            or str(saved.get('learningItemId')) != str(context.get('learning_item'))
            or saved.get('assignmentType') != expected.get('assignmentType')):
        return False

    # A supplied number and an independently resolved generated number use the
    # same public identity. Neither requires an ID in a loader-level receipt.
    numbers = [expected['assignmentProfileNumber']] if _present(expected.get('assignmentProfileNumber')) else []
    if resolved_number is not None:
        numbers.append(resolved_number)
    for number in numbers:
        if (not isinstance(number, str) or not number.strip() or len(number) > 30
                or number != number.strip() or any(ord(c) < 32 or ord(c) == 127 for c in number)
                or saved.get('assignmentProfileNumber') != number):
            return False

    # Retain ID-based callers and reject every supplied conflicting identity,
    # even when another supplied identity matches. An import RequestId is not
    # a profile ID and must never be passed here.
    ids = [expected['assignmentProfileId']] if _present(expected.get('assignmentProfileId')) else []
    if receipt_id is not None:
        ids.append(receipt_id)
    for profile_id in ids:
        if (not policy.positive_id(profile_id)
                or str(saved['assignmentProfileId']) != str(profile_id)):
            return False
    return bool(numbers or receipt_id is not None)


def reconcile_configuration(prepared, saved_profile, *, context, now, load_succeeded,
        profile_complete, receipt_profile_id=None, resolved_profile_number=None, controlled_fields=None):
    """Verify saved settings against the original capture and resolved identity.

    For a generated number, the host may supply resolved_profile_number after
    exact-number resolution and a canonical item read under the original
    target/principal. Discovery and correlation to the successful load remain
    host checks; copying a number from an arbitrary saved row is insufficient.
    The original preparation stays unchanged. No write or approval is implied.
    """
    # Readback compares what was captured for that load, even after a long job.
    # It does not re-authorize execution or require old lookup choices to remain
    # current. The host retains the original Core receipt and resolved item.
    errors=[]
    if not isinstance(prepared,Mapping):prepared={}
    try:
        if (prepared.get('status')!='Prepared' or prepared.get('issues')
                or _digest(prepared.get('body'))!=prepared.get('digest')
                or prepared.get('body',{}).get('context')!=context):raise ValueError()
    except (TypeError,ValueError,AttributeError):
        errors.append({'code':'CONFIGURATION_READBACK_BASELINE','field':'configuration'})
    body=prepared.get('body',{})
    if not isinstance(body,Mapping):body={}
    expected=body.get('profile',{})
    if not isinstance(expected,Mapping):expected={}
    if load_succeeded is not True or profile_complete is not True:
        errors.append({'code':'CONFIGURATION_READBACK_INCOMPLETE','field':'configuration'})
    if not _readback_identity_matches(expected, saved_profile, context,
            receipt_profile_id, resolved_profile_number):
        errors.append({'code':'CONFIGURATION_READBACK_IDENTITY','field':'configuration'})
    else:
        # Readback has a different shape from the create payload. The server's
        # AssignmentProfilesProcessor stores renewal windows in expiry columns;
        # the public row getters return those columns alongside renewal fields.
        # Do not send these derived fields on create (the server rejects them).
        returned_expected=dict(expected)
        if expected.get('enableRenewals')=='Y':
            period=expected.get('renewalPeriod')
            unit=expected.get('dueInUOM')
            if period=='ORA_ANNUAL_DUE_DATE':
                returned_expected.update(validityPeriodExpiryRule='ORA_EXP_DATE',
                    validityPeriodExpiryUOM='ORA_CAL_YEARS')
            elif period in ('ORA_REL_TO_PRIOR_COMPLETION','ORA_START_SPECIFIC_DATE'):
                returned_expected.update(validityPeriodExpiryRule='ORA_EXP_RELATIVE_DATE',
                    validityPeriodExpiryUOM=unit)
                if unit=='ORA_MONTHS':
                    returned_expected['validityPeriodExpiryNumber']=expected.get('dueInNumber')
        for field in FIELDS if controlled_fields is None else controlled_fields:
            if _present(returned_expected.get(field)):
                if not _same(field,str(returned_expected[field]),saved_profile.get(field)):
                    errors.append({'code':'CONFIGURATION_READBACK_MISMATCH','field':field})
            elif _present(saved_profile.get(field)):
                # Public GET can expose the explicit no-renewal option.
                if field=='renewalOption' and expected.get('enableRenewals')=='N' and saved_profile[field]=='ORA_RENEW_NONE':continue
                # Create validation supplies this exact default for Don't reassign.
                if (field=='existingCompletionValidityRule' and expected.get('retakeRule')=='ORA_EXEMPT_LEARNING'
                        and saved_profile[field]=='ORA_ALLOW_LEARNER_CLAIM_COMPL'):continue
                errors.append({'code':'CONFIGURATION_READBACK_STALE_FIELD','field':field})
    return {'status':'VERIFIED_CONFIGURATION' if not errors else 'UNVERIFIED',
        'configuration_verified':not errors,'errors':errors,'result_code':int(bool(errors)),
        'assignment_generation_verified':False,'future_renewals_verified':False,
        'ingestion_eligible':False}
