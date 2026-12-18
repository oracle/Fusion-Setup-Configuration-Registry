"""Connect defaulting, business validation, population evidence and proposals.

This is local preapproval preparation over host-supplied current evidence, not
an executor. Core still owns native source capture, task rules and final approval.
Inputs and results contain private data and must not be persisted in projects.
"""
from copy import deepcopy

import assignment_policy as policy
import profile_defaults as defaults
import profile_audience as audience
import profile_renewal as renewal
import profile_configuration as configuration
import profile_item_defaults as item_defaults
import profile_processing as processing
import profile_evaluate_as as evaluate_as
import worker_filtered_lists as lists
import profile_values as numeric
from assignment_intake import AudienceDraft

ADVANCED_NATIVE=frozenset({'renewalOption','renewalPeriod','reassignNumber','reassignOnDay',
    'reassignOnMonth','reassignUOM','dueInNumber','dueInUOM','dueMonth','dueOnDay',
    'retakeRule','retakeInNumber','retakeInUnitOfMeasure','retakeWhenCompletedBeforeDate',
    'existingCompletionValidityRule','validityPeriodBeginRule','validityPeriodExpiryDay',
    'validityPeriodExpiryFrom','validityPeriodExpiryMonth','validityPeriodExpiryNumber',
    'validityPeriodExpiryRule','validityPeriodExpiryUOM'})


def review_with_item_defaults(*, learning_item_describe, core_get, **request):
    """Declared reference-read -> default resolution -> existing proposal review.

    Use only after normal workflow identity, task readiness and read privileges
    pass. This performs one bounded Core GET; no writes or approval are selected.
    Always pass original user inputs, never a prior resolved profile as `user`.
    Read failures propagate and keep the draft unresolved, without fallback.
    """
    if 'learning_default_observation' in request or 'learning_defaults' in request:
        raise ValueError('The connected reader owns the selected-item defaults')
    baseline=defaults.resolve_defaults(request['user'],resolved=request.get('resolved_values'),
        tenant=request.get('tenant_defaults'),delivered=request.get('delivered_defaults'),
        product_date=request['product_date'])['values']
    findings=policy.validate_execution_scope('create',baseline,request['criteria'])
    findings+=policy.validate_catalog_item(baseline,request['catalog_item'],family=request['family'])
    if findings:
        raise item_defaults.ItemDefaultsError(findings[0]['code'],'input_validation')
    observation=item_defaults.read_defaults(request['catalog_item'],family=request['family'],
        assignment_type=baseline['assignmentType'],describe=learning_item_describe,
        context=request['context'],core_get=core_get,now=request['now'])
    return review_for_proposal(**request,learning_default_observation=observation)


def review_for_proposal(*, profile_reference, source, user, product_date,
        criteria, audience_sources, population, context, now, max_age_seconds,
        catalog_item, family, schema, resolved_values=None, learning_defaults=None, tenant_defaults=None,
        delivered_defaults=None, renewal_model=None, validity_model=None,
        optional_children=None, configuration_choices=None, profile_describe=None,
        validation_time_zone=None, audience_policy='released', manager_observation=None,
        mixed_context=None, reference_observations=None, report_definitions=None,
        audience_draft=None, learning_default_observation=None, processing_frequency_meaning=None,
        evaluate_as_observation=None):
    """Produce a row with explicit issues; never omit an unsupported instruction.

    criteria is native business criteria (without attachment content); separate
    audience_sources carries private evaluation definitions including file digest
    and expected IDs. Their order/types must agree. Host readers must supply the
    actual current target/schema/catalog/default/security observations; this pure
    function cannot attest their origin or permission.

    released permits the established Directs/Org Fusion-expanded route and
    single User Groups or mixed Person/FILE/Directs/Org/User Groups through the retained mixed context, with fresh
    source observations when no population preview was attempted.
    fdd_strict requires complete secured population evidence for every audience.
    audience_draft is the retained complete business audience, bound to every
    native criterion/source. It is required even for a single audience; the
    caller must not reconstruct it from the successfully resolved subset.
    """
    default_issues=[]
    if learning_default_observation is not None:
        try:
            # Resolve the requested/default assignment type before selecting
            # applicability; the observed item never chooses that business value.
            assignment_type=next((layer['assignmentType'] for layer in
                (user,resolved_values or {},tenant_defaults or {},delivered_defaults or {})
                if 'assignmentType' in layer),None)
            observed_defaults=item_defaults.validate_observation(learning_default_observation,
                catalog_item=catalog_item,family=family,assignment_type=assignment_type,
                context=context,now=now,max_age_seconds=min(max_age_seconds,300))
            if learning_defaults is not None and not numeric.profile_equal(learning_defaults,observed_defaults):
                raise item_defaults.ItemDefaultsError('ITEM_DEFAULT_VALUES_MISMATCH')
            learning_defaults=observed_defaults
        except item_defaults.ItemDefaultsError as exc:
            default_issues.append({'code':exc.code,'field':'learning_defaults'})
            learning_defaults=None
    result=defaults.resolve_defaults(user,resolved=resolved_values,learning=learning_defaults,tenant=tenant_defaults,
        delivered=delivered_defaults,product_date=product_date)
    profile=result['values'];issues=deepcopy(result['conflicts']);blockers=default_issues
    if (learning_default_observation is not None and not default_issues
            and (bool(ADVANCED_NATIVE&set(profile)) or profile.get('enableRenewals')=='Y'
                 or renewal_model is not None or validity_model is not None)):
        if renewal_model is not None and 'enableRenewals' not in user:
            profile['enableRenewals']='Y'
            result['origins']['enableRenewals']='User-provided'
            if 'retakeRule' not in user:
                profile['retakeRule']='ORA_RETAKE_LEARNING'
                result['origins']['retakeRule']='Inherited/defaulted: product applicability'
        renewal_model,validity_model=configuration.models_from_defaults(profile,
            renewal_model=renewal_model,validity_model=validity_model,choices=configuration_choices)
    intake_review=None
    try:
        if not isinstance(audience_draft,AudienceDraft):
            raise ValueError('INTAKE_AUDIENCE_DRAFT_REQUIRED')
        intake_review=audience_draft.review(criteria=criteria,sources=audience_sources,context=context)
    except ValueError as exc:
        finding={'code':str(exc),'field':'audience'}
        if str(exc) in ('INTAKE_AUDIENCE_DRAFT_REQUIRED','INTAKE_AUDIENCE_NOT_FINISHED'):
            issues.append(finding)
        else:
            blockers.append(finding)
    config_preparation=None
    requested_configuration=(renewal_model is not None or validity_model is not None
        or profile.get('enableRenewals')=='Y' or bool(ADVANCED_NATIVE&set(profile)))
    configuration_supplied=configuration_choices is not None and profile_describe is not None
    if requested_configuration and configuration_supplied:
        try:
            config_preparation=configuration.prepare_configuration(profile,origins=result['origins'],
                renewal_model=renewal_model,validity_model=validity_model,schema=schema,
                describe=profile_describe,choices=configuration_choices,context=context,
                product_date=product_date,now=now,time_zone=validation_time_zone,
                max_age_seconds=max_age_seconds,family=family)
            profile=config_preparation['body']['profile']
            result['origins']=config_preparation['body']['origins']
            if config_preparation['status']=='Needs input':issues+=config_preparation['issues']
            elif config_preparation['status']!='Prepared':blockers+=config_preparation['issues']
            if learning_default_observation is not None and not default_issues:
                config_preparation['body']['learning_default_observation']=deepcopy(learning_default_observation)
                config_preparation['digest']=configuration._digest(config_preparation['body'])
        except (ValueError,TypeError,KeyError):
            blockers.append({'code':'CURRENT_CONFIGURATION_PREPARATION_REQUIRED','field':'configuration'})
    frequency_preparation=None
    if (profile.get('processingRule')==processing.CONTINUOUS or 'processingFrequency' in profile
            or processing_frequency_meaning is not None):
        try:
            frequency_preparation=processing.prepare_frequency(profile,origins=result['origins'],
                schema=schema,describe=profile_describe,
                observation=(configuration_choices or {}).get('processingFrequency'),
                context=context,product_date=product_date,now=now,meaning=processing_frequency_meaning,
                max_age_seconds=max_age_seconds)
            profile=frequency_preparation['body']['profile']
            result['origins']=frequency_preparation['body']['origins']
            if frequency_preparation['status']=='Needs input':issues+=frequency_preparation['issues']
            elif frequency_preparation['status']!='Prepared':blockers+=frequency_preparation['issues']
        except (ValueError,TypeError,KeyError,AttributeError):
            blockers.append({'code':'CURRENT_FREQUENCY_PREPARATION_REQUIRED','field':'processingFrequency'})
    evaluate_as_preparation=None
    if profile.get('processingRule')==processing.CONTINUOUS or 'runAsPersonId' in profile or evaluate_as_observation is not None:
        try:
            if profile.get('processingRule')!=processing.CONTINUOUS:
                raise evaluate_as.EvaluateAsError('EVALUATE_AS_REQUIRES_CONTINUOUS','input_validation')
            evaluate_as_preparation=evaluate_as.prepare_evaluate_as(profile,origins=result['origins'],
                observation=evaluate_as_observation,schema=schema,describe=profile_describe,context=context,
                product_date=product_date,now=now,max_age_seconds=max_age_seconds)
            profile=evaluate_as_preparation['body']['profile']
            result['origins']=evaluate_as_preparation['body']['origins']
            issues+=evaluate_as_preparation['issues']
        except evaluate_as.EvaluateAsError as exc:
            (issues if exc.failure_class=='input_validation' else blockers).append({'code':exc.code,'field':'runAsPersonId'})
        except (KeyError,TypeError,ValueError,AttributeError):
            blockers.append({'code':'CURRENT_EVALUATE_AS_PREPARATION_REQUIRED','field':'runAsPersonId'})
    issues+=policy.validate_profile('create',profile)
    blockers+=policy.validate_execution_scope('create',profile,criteria)
    blockers+=policy.validate_catalog_item(profile,catalog_item,family=family)
    if str(context.get('learning_item'))!=str(catalog_item.get('learningItemId')):
        blockers.append({'code':'AUDIENCE_LEARNING_CONTEXT_MISMATCH','field':'learning'})
    if audience_policy not in {'released','fdd_strict'}:
        raise ValueError('Select released or fdd_strict audience policy')
    group_summaries=[];list_summaries=[];report_summaries=[]
    # Select this route before attempting an unavailable preview. Never suppress
    # an actual empty, denied, stale or failed population result.
    group_request=any(c.get('assignmentProfileCriteriaType')=='ORA_LEARNING_ORGANIZATION' for c in criteria)
    list_request=any(c.get('assignmentProfileCriteriaType') in lists.TYPES for c in criteria)
    mixed_request=len(criteria)>1 and any(c.get('assignmentProfileCriteriaType')!='ORA_DEST_INDIVIDUAL' for c in criteria)
    report_request=any(c.get('assignmentProfileCriteriaType')=='ORA_DEST_ANALYSIS' for c in criteria)
    retained_request=mixed_request or group_request or list_request or report_request
    native_mixed=retained_request and audience_policy=='released' and population is None
    if retained_request:
        from mixed_audience import CapturedMixedAudience
        try:
            if not isinstance(mixed_context,CapturedMixedAudience):raise ValueError()
            mixed_context.check_definition(profile,criteria,audience_sources)
        except (ValueError,TypeError,AttributeError):
            blockers.append({'code':'MIXED_PREPARATION_REQUIRED','field':'audience'})
    native_hierarchy=(audience_policy=='released' and population is None
        and len(criteria)==1 and criteria[0].get('assignmentProfileCriteriaType') in {'ORA_DEST_DIRECT','ORA_DEST_ORG'})
    if native_mixed:
        if isinstance(mixed_context,CapturedMixedAudience):
            population=mixed_context.prepare_review(profile,criteria,audience_sources,
                observations=reference_observations,context=context,now=now,max_age_seconds=max_age_seconds)
            blockers+=population['issues']
            group_summaries=population.get('evidence',{}).get('user_groups',[])
            list_summaries=(population.get('evidence',{}).get('worker_filtered_lists',[])
                            +population.get('evidence',{}).get('learning_filtered_lists',[]))
            report_summaries=population.get('evidence',{}).get('analysis_reports',[])
            audience_compliance=population.get('fdd_audience_compliance','unverified')
        else:
            audience_compliance='unverified'
    elif native_hierarchy:
        population=audience.prepare_native_hierarchy(criteria,manager_observation=manager_observation,
            context=context,now=now,max_age_seconds=max_age_seconds)
        blockers+=population['issues']
        audience_compliance='partial' if population['status']=='Native hierarchy prepared' else 'unverified'
    else:
        population_issues=audience.validate_evaluation(population,audience_sources,context=context,now=now,max_age_seconds=max_age_seconds)
        blockers+=population_issues
        audience_compliance='unverified' if population_issues else 'satisfied'
        # A complete population assertion cannot replace current group identity,
        # rights and nonempty membership checks, including in strict mode.
        if group_request and isinstance(mixed_context,CapturedMixedAudience):
            group_review=mixed_context.prepare_review(profile,criteria,audience_sources,
                observations=reference_observations,context=context,now=now,max_age_seconds=max_age_seconds)
            blockers+=group_review['issues']
            group_summaries=group_review.get('evidence',{}).get('user_groups',[])
            group_population_issues=mixed_context.validate_group_evaluation(population)
            blockers+=group_population_issues
            if group_review['issues'] or group_population_issues:audience_compliance='unverified'
        if list_request and isinstance(mixed_context,CapturedMixedAudience):
            list_issues=mixed_context.validate_list_references(observations=reference_observations,
                context=context,now=now,max_age_seconds=max_age_seconds)
            blockers+=list_issues
            if list_issues:audience_compliance='unverified'
            else:list_summaries=mixed_context.list_summaries(reference_observations)
        if report_request and isinstance(mixed_context,CapturedMixedAudience):
            report_issues=mixed_context.validate_report_references(observations=reference_observations,
                context=context,now=now,max_age_seconds=max_age_seconds)
            blockers+=report_issues
            if report_issues:audience_compliance='unverified'
            else:report_summaries=mixed_context.report_summaries(reference_observations)
    if (len(criteria)!=len(audience_sources) or any(
            a.get('assignmentProfileCriteriaType')!=b.get('assignmentProfileCriteriaType')
            or (a.get('assignmentProfileCriteriaType')!='ORA_DEST_PERSON_FILE' and
                str(a.get('assignmentProfileCriteriaTypeId'))!=str(b.get('assignmentProfileCriteriaTypeId')))
            or (a.get('assignmentProfileCriteriaType')=='ORA_DEST_ANALYSIS' and a.get('reportName')!=b.get('reportName'))
            or (a.get('assignmentProfileCriteriaType') in {'ORA_DEST_DIRECT','ORA_DEST_ORG','ORA_LEARNING_ORGANIZATION'} and
                a.get('assignmentProfileCriteriaTypeNumber')!=b.get('assignmentProfileCriteriaTypeNumber'))
            for a,b in zip(criteria,audience_sources))):
        blockers.append({'code':'AUDIENCE_CAPTURE_DEFINITION_MISMATCH','field':'audience'})
    try:
        if (schema.discriminator!='learningAssignmentProfiles' or schema.object_type!='ADF_REST'
                or not set(profile)<=set(schema.sections_by_discriminator['learningAssignmentProfiles'].attribute_names)):
            raise ValueError()
    except (KeyError,AttributeError,TypeError,ValueError):
        blockers.append({'code':'CURRENT_PROFILE_NATIVE_SCHEMA_REQUIRED','field':'profile'})
    advanced=(profile.get('enableRenewals')=='Y' or bool(ADVANCED_NATIVE&set(profile)))
    renewal_candidate={}
    if renewal_model is not None and not configuration_supplied:
        checked=renewal.validate_renewal(renewal_model,
            assignment_type='Required' if profile.get('assignmentType')=='ORA_REQUIRE_ASSIGNMENT' else 'Voluntary',
            family={'course':'Course','learning_path':'Learning Path','self_paced':'Self-Paced Learning','event':'Event'}.get(family))
        issues+=checked['issues'];advanced=True
        renewal_candidate=deepcopy(checked.get('native_candidate',{}))
        for field,value in renewal_candidate.items():
            if field in profile and not numeric.equal(field,profile[field],value):
                issues.append({'code':'RENEWAL_BUSINESS_NATIVE_CONFLICT','field':field})
    if validity_model is not None and not configuration_supplied:
        issues+=renewal.validate_validity_and_prior(validity_model,
            assignment_type='Required' if profile.get('assignmentType')=='ORA_REQUIRE_ASSIGNMENT' else 'Voluntary',
            renewals=profile.get('enableRenewals')=='Y',product_date=product_date)
        advanced=True
    if config_preparation is not None:
        renewal_candidate={k:v for k,v in config_preparation['body']['expected'].items()
                           if k in configuration.RENEWAL_FIELDS or k=='enableRenewals'}
    if advanced and (config_preparation is None or config_preparation['status']!='Prepared'):
        blockers.append({'code':'ADVANCED_RULE_NATIVE_QUALIFICATION_REQUIRED','field':'renewal_validity',
                         'message':'Qualify current UI/native translation, product timeline/nonoverlap and configuration readback before execution.'})
    if optional_children:
        blockers.append({'code':'OPTIONAL_CHILD_ADAPTER_REQUIRED','field':'optional_children',
                         'message':'Optional children, including Related Materials files and URLs, are unsupported by this skill.'})
    if profile.get('waivePrerequisites')=='Y' or 'assignmentRecordStatus' in profile:
        blockers.append({'code':'INITIAL_STATUS_PREREQUISITE_QUALIFICATION_REQUIRED','field':'initial_assignment',
                         'message':'Qualify current applicability, prerequisite waiver privilege/reason and supported initial-status override before execution.'})
    definition_checks=[]
    definition_warnings=[]
    if report_definitions is not None:
        import analysis_reports
        selected_reports={r['reference']:r for r in report_summaries}
        if not isinstance(report_definitions,dict) or set(report_definitions)-set(selected_reports):
            blockers.append({'code':'REPORT_DEFINITION_REFERENCE_MISMATCH','field':'audience'})
        else:
            for ref,definition in report_definitions.items():
                if (not isinstance(definition,dict)
                        or definition.get('report_path')!=selected_reports[ref]['reportPath']):
                    blockers.append({'code':'REPORT_DEFINITION_REFERENCE_MISMATCH','field':'audience'})
                    continue
                check=analysis_reports.assess_definition(definition.get('content'),
                    person_id_bindings=definition.get('person_id_bindings'))
                definition_checks.append(dict(check,reference=ref))
                finding={'code':check['code'],'field':'audience'}
                if check['status']=='Invalid':blockers.append(finding)
                elif check['status']=='Unable to verify':definition_warnings.append(finding)
    warnings=deepcopy(population.get('warnings',[]) if isinstance(population,dict) else [])
    warnings+=definition_warnings
    for entry in list_summaries:
        for warning in entry.get('warnings',[]):
            if warning not in warnings:warnings.append(deepcopy(warning))
    return {'profile_reference':profile_reference,'source':deepcopy(source),
            'state':'Needs input' if issues else 'Blocked' if blockers else 'Valid',
            'profile':deepcopy(profile),'origins':result['origins'],
            'recommendations':deepcopy(result['recommendations']),
            'audience':deepcopy(audience_sources),'population':deepcopy(population),
            'intake_review':intake_review,
            'user_groups':deepcopy(group_summaries),
            'worker_filtered_lists':deepcopy([s for s in list_summaries if s['criteria_type']==lists.TYPE]),
            'learning_filtered_lists':deepcopy([s for s in list_summaries if s['criteria_type']==lists.LEARNING_TYPE]),
            'analysis_reports':deepcopy(report_summaries),
            'analysis_definitions':definition_checks,
            'renewal':deepcopy(renewal_model),'validity':deepcopy(validity_model),
            'renewal_native_candidate':renewal_candidate,
            'configuration_preparation':deepcopy(config_preparation),
            'frequency_preparation':deepcopy(frequency_preparation),
            'evaluate_as_preparation':deepcopy(evaluate_as_preparation),
            'learning_default_observation':deepcopy(learning_default_observation),
            'optional_children':deepcopy(optional_children),
            'issues':issues+blockers,'warnings':warnings,
            'audience_policy':audience_policy,
            'fdd_audience_compliance':audience_compliance,
            'requires_core_capture_and_approval':True}
