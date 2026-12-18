"""Operation-specific live contract diagnostics. Never approval or execution."""
from community_create_resolver import resource, attributes, ResolutionError
from catalog_access import fingerprint


def inspect(schema,registration,describe):
    root=resource(describe,'learningEvents')
    child=root.get('children',{}).get('activities',{})
    result={}
    exact=(registration.get('BusObjTopDiscriminator')=='learningEvents'
           and registration.get('RestTopResource')=='learningEvents'
           and registration.get('ObjectType')=='ADF_REST')
    operations={'create':('learningEvents',root,'collection','POST'),
                'update':('learningEvents',root,'item','PATCH'),
                'activate':('learningEvents',root,'item','PATCH'),
                'activity_add':('activities',child,'collection','POST'),
                'activity_update':('activities',child,'item','PATCH'),
                'activity_remove':('activities',child,'item','DELETE')}
    for name,(component,node,scope,method) in operations.items():
        issues=[]
        registered=schema.components.get(component,{})
        actions=registered.get('SupportedActionsCode')
        if not exact:issues.append('Exact Events ADF REST registration required')
        if component not in schema.sections_by_discriminator:issues.append('Registered source section missing')
        if component=='activities' and registered.get('ParentBusObjFileDiscriminator')!='learningEvents':issues.append('Exact activity parent linkage required')
        if actions not in (('MERGE_DELETE',) if method=='DELETE' else ('MERGE','MERGE_DELETE')):issues.append('Registered '+method+' action unavailable')
        expected_action={'POST':'create','PATCH':'update','DELETE':'delete'}[method]
        if not any(a.get('method')==method and a.get('name',expected_action)==expected_action
                   and not a.get('header') for a in node.get(scope,{}).get('actions',[])):
            issues.append('Current Describe does not advertise '+method+' on this resource')
        if name=='activity_add':
            from event_activity_add_contract import collect as qualify_add
            try:qualify_add(schema)
            except ValueError as error:issues.append(str(error))
        if name=='activity_update' and list(getattr(schema.sections_by_discriminator.get('activities'),'attribute_names',[])).count('effectiveOf')!=1:
            issues.append('Activities PATCH requires its own registered effectiveOf transport control; parent header is insufficient')
        result[name]={'metadata_status':'blocked' if issues else 'available','issues':issues,
                      'execution_enabled':False,'required_next':'Operation-specific state/access, exact source capture, Core approval and readback'}
    copy=next((a for a in root.get('collection',{}).get('actions',[]) if a.get('name')=='copy'),{})
    result['duplicate']={'metadata_status':'blocked','issues':[
        'copy advertises batchEnabled=false' if copy.get('batchEnabled') is False else 'No verified Data Loader copy-action mapping'],
        'owner':'Learning Events backend / Data Loader registration','execution_enabled':False}
    # Source-backed UI lifecycle uses status upsert POST, including logical
    # deletion. Missing named actions or physical DELETE do not disprove it.
    # Describe alone still cannot qualify batch header defaults or learner effects.
    upserts=[a for a in root.get('collection',{}).get('actions',[])
             if a.get('name')=='upsert' and a.get('method')=='POST'
             and a.get('header')=='Upsert-Mode=true']
    headers=list(getattr(schema.sections_by_discriminator.get('learningEvents'),'attribute_names',[]))
    for name in ('cancel','reactivate','close','delete'):
        candidate={'method':'POST','header':'Upsert-Mode=true',
                   'effective_of':'RangeMode=UPDATE','advertised':len(upserts)==1,
                   'batch_enabled':upserts[0].get('batchEnabled') if len(upserts)==1 else None,
                   'registered_effective_of':headers.count('effectiveOf')==1,
                   'scope':'Candidate only; status/learner/history/notification semantics are not qualified'}
        issues=['No qualified operation-specific Data Loader lifecycle adapter',
                'Upsert-Mode header/default qualification is not established by this report',
                'State eligibility, explicit learner/history outcomes and notification effects require qualification']
        if not exact:issues.append('Exact Events ADF REST registration required')
        if not candidate['advertised']:issues.append('Current Describe does not establish the exact upsert POST candidate')
        elif candidate['batch_enabled'] is False:issues.append('upsert advertises batchEnabled=false')
        if not candidate['registered_effective_of']:issues.append('Current registered parent effectiveOf transport control required')
        result[name]={'metadata_status':'blocked','issues':issues,'transport_candidate':candidate,
                      'owner':'Learning Events lifecycle / Data Loader / assignment / notification owners',
                      'execution_enabled':False}
    result['clear_fields']={'metadata_status':'blocked','issues':['No verified explicit-null Data Loader transport; blank cells preserve omissions'],
                            'owner':'Data Loader / Events backend','execution_enabled':False}
    # Report mapping readiness without interpreting it as provider or learner
    # acceptance. Each actual proposal still needs delivery/account/LOV evidence.
    columns=list(getattr(schema.sections_by_discriminator.get('activities'),'attribute_names',[]))
    metadata_issues=[]
    try:
        meta=attributes(child)
    except ResolutionError:
        meta={}
        metadata_issues.append('Current activity Describe attributes are incomplete')
    for name,fields in (
            ('vilt_meeting_url', ('onlineMeetingType','virtualClassroomURL')),
            ('vilt_instructor_account', ('onlineMeetingType','providerType','providerInstructorAccountId')),
            ('vilt_breakout_rooms', ('onlineMeetingType','providerType','providerInstructorAccountId','enableBreakoutRooms'))):
        issues=list(result['create']['issues'])+metadata_issues
        if schema.components.get('activities',{}).get('ParentBusObjFileDiscriminator')!='learningEvents':
            issues.append('Exact parent/activity linkage required')
        if not any(a.get('name')=='create' and a.get('method')=='POST' and not a.get('header')
                   for a in child.get('collection',{}).get('actions',[])):
            issues.append('Current activity create action required')
        for field in fields:
            attr=meta.get(field,{})
            if (columns.count(field)!=1 or attr.get('updatable') is not True
                    or attr.get('allowChanges') not in ('always','inCreate')):
                issues.append('Missing writable registered delivery field: '+field)
        result[name]={'metadata_status':'blocked' if issues else 'available','issues':issues,
            'execution_enabled':False,
            'required_next':'Fresh enabled meeting LOV, delivery qualification, resources, provider account validation where required, exact Core approval and complete readback; Teams breakout rooms additionally require effective advanced meeting profile Y'}
    result['vilt_template_providers']={'metadata_status':'blocked','execution_enabled':False,
        'issues':['No qualified Event product-template mapping or provider-specific behavior contract'],
        'owner':'Learning Resources / provider / Events backend'}
    result['vilt_meeting_maintenance']={'metadata_status':'blocked','execution_enabled':False,
        'issues':['Existing provider meeting replacement/rescheduling/cancellation requires qualified child transport, provider effects and enrollment/notification impact'],
        'owner':'Events / provider / Data Loader / assignment / notification owners'}
    return {'source':'event_capabilities.inspect','business_object_id':str(schema.business_object_id),
            'describe_fingerprint':fingerprint(describe),'capabilities':result,
            'execution_enabled':False,'scope':'Metadata evidence only; method presence does not establish business eligibility'}
