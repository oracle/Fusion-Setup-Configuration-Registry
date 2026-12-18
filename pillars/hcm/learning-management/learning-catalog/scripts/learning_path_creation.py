"""Single Draft Learning Path creation validation; Core owns serialization/writes."""
from copy import deepcopy
import re
from catalog_access import validate_envelope, fingerprint
from catalog_component_contract import assess as component_assess, component_path
import learning_path_activity_resolver as activity_owner

ROOT = 'learningPaths'
SOURCE = 'learning_path_creation.collect'
PROVIDER = 'learning-catalog.manage-learning-paths'
PATHS = {ROOT:ROOT,'activitySections':ROOT+'/activitySections','activities':ROOT+'/activitySections/activities'}
CONTROLS = {ROOT:{'PathImportKey','RestAction'},'activitySections':{'PathImportKey','PathSectionImportKey','RestAction'},'activities':{'PathSectionImportKey','RestAction'}}
OPTIONS = {'activitySections':{'activitySectionStatus','activitySectionCompletionRule','activitySectionCompletionRequirement','activitySectionCompletionAccessRequirement'},
           'activities':{'activityCompletionRequirement','activityCompletionAccessRequirement'}}


def routing_fields(component):
    # The section number reference locates its parent; it is not section data
    # or an import user key. Root learningItemNumber remains a business field.
    return CONTROLS[component] | ({'learningItemNumber'} if component=='activitySections' else set())


def qualify_parent_number(schema, planned):
    """Qualify existing BO keys; never replace them with SPL key definitions."""
    number=planned[ROOT][0].get('learningItemNumber')
    sections=planned.get('activitySections',[])
    require(all(row.get('learningItemNumber')==number if number is not None
                else 'learningItemNumber' not in row for row in sections),
            'Section parent number differs from the selected creation identity')
    if number is None or not sections:return
    for component,field,kind,reference,user_key in (
        (ROOT,'learningItemId','ORA_SURROGATE_KEY','LOCAL','learningItemNumber'),
        ('activitySections','learningItemId','ORA_PARENT_SURROGATE_KEY','PARENT','learningItemNumber'),
        ('activitySections','learningItemNumber','ORA_FOREIGN_KEY','FOREIGN_USER_KEY_EXCLUDE',None)):
        matches=[a for a in schema.attributes[component] if a.get('AttributeName')==field]
        require(len(matches)==1 and matches[0].get('AttributeType')==kind
                and matches[0].get('AttributeMapKeyReferenceType')==reference
                and (user_key is None or matches[0].get('UserKeyAttrNames')==user_key),
                'Unqualified explicit-number parent routing: '+component+'.'+field)


def applies(request):
    return request.get('task')=='manage-learning-paths' and request.get('operation')=='create' and request.get('execution_route','data_loader')=='data_loader'


def require(condition,message):
    if not condition:raise ValueError('LPT-CREATE: '+message)


def text(value):
    require(isinstance(value,str) and bool(value.strip()) and not any(c in value for c in '|\r\n\x00'),'Nonempty safe literal text required')
    return value


def position(value):
    require(not isinstance(value,bool) and re.fullmatch(r'[1-9][0-9]*',str(value)) is not None,'Positive integer position required')
    return int(value)


def rows(request, activity_fact, now=None):
    require(applies(request),'Use single-path Draft creation through Data Loader')
    inputs=request['inputs'];root=deepcopy(inputs['learning_path'])
    from learning_path_publisher import DEFAULT, FIELD
    if root.get(FIELD) in (None, ''):root[FIELD]=DEFAULT
    require(root.get('learningItemStatus')=='ORA_DRAFT','This adapter creates Draft paths only; activation is separate')
    require(not set(root)-{'PathImportKey','learningItemTitle','learningItemStatus','learningItemVisibility','learningItemShortDescription','learningItemLongDescription','learningItemNumber','learningItemObjective','learningItemIdealLearner','learningItemPublisher','learningItemPublishStartDate','learningItemMinimumEffortInSeconds','learningItemMaximumEffortInSeconds','learningItemCatalogProfileNumber','learningItemSupportedLanguages','RestAction'},'Unsupported parent create fields need their own qualified adapter')
    text(root.get('PathImportKey'));text(root.get('learningItemTitle'))
    require(root.get('RestAction','POST')=='POST','Creation cannot contain parent updates')
    root['RestAction']='POST'
    require('learningItemId' not in root,'Keep generated parent IDs omitted; preserve explicitly supplied path numbers')
    if 'learningItemNumber' in root:
        require(isinstance(root['learningItemNumber'],str)
                and re.fullmatch(r'[A-Za-z0-9_.-]+',root['learningItemNumber']) is not None,
                'Supply one safe exact path number, or omit it for Fusion generation')
    sections=deepcopy(inputs.get('sections',[]));selected=inputs.get('activities',[])
    require(isinstance(sections,list) and isinstance(selected,list),'Section/activity lists required')
    if not sections:
        require(not selected and inputs.get('emptyDraft') is True,'An empty Draft requires explicit emptyDraft intent')
        return {ROOT:[root]}
    require(inputs.get('emptyDraft') is not True,'Empty Draft conflicts with sections')
    decision=activity_owner.assess(request,activity_fact,now) if selected else {'status':'satisfied','resolved':[]}
    require(decision['status']=='satisfied',decision.get('reason','Resolve exact activity identities'))
    resolved={r['row_id']:r for r in decision['resolved']}
    keys=set();orders=[]
    for section in sections:
        require(isinstance(section,dict),'Invalid section')
        require(not set(section)-{'PathImportKey','PathSectionImportKey','activitySectionTitle','activitySectionDisplayOrder','activitySectionDescriptionLong','learningItemNumber','RestAction',*OPTIONS['activitySections']},'Unsupported section field or predecessor mapping')
        key=text(section.get('PathSectionImportKey'));require(key not in keys,'Duplicate section key');keys.add(key)
        require(section.get('PathImportKey',root['PathImportKey'])==root['PathImportKey'],'Section references another path')
        text(section.get('activitySectionTitle'));orders.append(position(section.get('activitySectionDisplayOrder')))
        require(OPTIONS['activitySections'] <= section.keys(),'Explicit section status/completion/access choices required')
        require(section['activitySectionStatus']=='ORA_ACTIVE','New sections must explicitly be Active')
        require(section.get('RestAction','POST')=='POST','Section creation only')
        require(not {'activitySectionId','activitySectionNumber','learningItemId'} & section.keys(),'Do not invent generated section identities')
        if 'learningItemNumber' in section:
            require('learningItemNumber' in root and section['learningItemNumber']==root['learningItemNumber'],
                    'Section parent number differs from the selected creation identity')
        if 'learningItemNumber' in root:section['learningItemNumber']=root['learningItemNumber']
        section.update(PathImportKey=root['PathImportKey'],RestAction='POST')
    require(sorted(orders)==list(range(1,len(sections)+1)),'Section display orders must be unique and contiguous')
    for section in sections:
        require(section['activitySectionCompletionAccessRequirement']!='ORA_SECTION_PREVIOUS' or int(section['activitySectionDisplayOrder'])>1,'Previous access requires a preceding section')
    output=[];edges={};by_id={};per_section={key:[] for key in keys}
    for activity in selected:
        key=text(activity.get('row_id'));require(key not in by_id,'Duplicate activity row ID')
        section=text(activity.get('PathSectionImportKey'));require(section in keys,'Dangling/cross-path section reference')
        require(key in resolved,'Activity identity is unresolved')
        require(OPTIONS['activities'] <= activity.keys(),'Explicit activity completion/access choices required')
        order=position(activity.get('activityDisplayOrder'));per_section[section].append(order)
        require(activity['activityCompletionAccessRequirement']!='ORA_ACTIVITY_PREVIOUS' or order>1,'Previous access requires a preceding activity')
        after=activity.get('after_row_id');require(after!=key,'Self-referencing activity')
        if after is not None:text(after)
        edges[key]=after;by_id[key]=(section,order)
        allowed={'row_id','title','type','number','PathSectionImportKey','activityDisplayOrder','after_row_id',*OPTIONS['activities']}
        require(not set(activity)-allowed,'Unsupported activity field or predecessor mapping')
        output.append({'PathSectionImportKey':section,'elearnId':str(resolved[key]['learningItemId']),
                       'activityDisplayOrder':activity['activityDisplayOrder'],
                       **{k:activity[k] for k in OPTIONS['activities']},'RestAction':'POST'})
    for key,after in edges.items():
        visited={key};cursor=after
        while cursor is not None:
            require(cursor in by_id,'Dangling display predecessor')
            require(cursor not in visited,'Activity dependency cycle');visited.add(cursor)
            require(by_id[cursor][0]==by_id[key][0],'Cross-section display predecessor')
            cursor=edges[cursor]
        if after:require(by_id[after][1]+1==by_id[key][1],'Display predecessor/order disagree')
    for section in sections:
        members=[a for a in selected if a['PathSectionImportKey']==section['PathSectionImportKey']]
        rule=section['activitySectionCompletionRule'];count=section['activitySectionCompletionRequirement']
        if rule=='ORA_COMPLETION_SECTION':
            require(count=='ALL' or re.fullmatch(r'[0-9]+',str(count)) and int(count)<=len(members),'Invalid section completion count')
            require(all(a['activityCompletionRequirement']=='ORA_DEFINED_BY_SECTION' for a in members),'Section-defined completion conflicts with activity flags')
        else:
            require(rule=='ORA_COMPLETION_ACTIVITY' and count=='ORA_COMPLETION_ACTIVITY','Unsupported section completion rule')
            require(all(a['activityCompletionRequirement'] in ('ORA_REQUIRED','ORA_OPTIONAL') for a in members),'Invalid per-activity completion rule')
    for orders in per_section.values():
        require(sorted(orders)==list(range(1,len(orders)+1)),'Activity display orders must be unique and contiguous per section')
    return {ROOT:[root],'activitySections':sections,**({'activities':output} if output else {})}


def qualify(request,envelope,schema,registration,describe,planned,choices,now=None):
    require(validate_envelope(request,envelope,now),'Fresh provider envelope required')
    require(schema.discriminator==ROOT and schema.schema_source=='UCM_TEMPLATE' and registration.get('ObjectType')=='ADF_REST'
            and registration.get('BusObjTopDiscriminator')==ROOT and str(registration.get('BusinessObjectId'))==str(schema.business_object_id),'Exact current REST registration/template required')
    require(validate_envelope(request,choices,now) and choices.get('provider')=='core.fusion-api.apps-common.lookups'
            and choices.get('source')=='learning_path_creation.lookup_observations','Current owner lookup evidence required')
    qualify_parent_number(schema,planned)
    for name,values in planned.items():
        require(component_path(schema,name)==PATHS[name],'Incorrect registered ancestry')
        component=schema.components[name]
        require(component.get('SupportedActionsCode') in ('MERGE','MERGE_DELETE'),'MERGE is not registered')
        columns=list(schema.sections_by_discriminator[name].attribute_names);attrs=schema.attributes[name]
        for key in CONTROLS[name]-{'RestAction'}:
            keys=[a for a in attrs if a.get('AttributeName')==key]
            require(len(keys)==1 and keys[0].get('AttributeType')=='ORA_USER_KEY','Current registered import user key required: '+key)
        for row in values:
            require(row.get('RestAction')=='POST','Only create rows allowed')
            business={k:v for k,v in row.items() if k not in routing_fields(name)}
            result=component_assess('manage-learning-paths',PATHS[name],'create',business,describe,schema)
            require(not result['errors'],'Unsupported Describe operation/field mapping: '+str(result['errors']))
            node=describe['Resources'][ROOT]
            for part in PATHS[name].split('/')[1:]:node=node['children'][part]
            rest_attrs={a['name']:a for a in node.get('attributes',[])}
            for key,value in row.items():
                require(columns.count(key)==1 and sum(a.get('AttributeName')==key for a in attrs)==1,'Template/registered column missing or duplicated: '+key)
                require(not isinstance(value,(dict,list,bool)) and value is not None and str(value).strip() and not any(c in str(value) for c in '|\r\n\x00'),'Unsafe loader scalar')
                attr=next(a for a in attrs if a['AttributeName']==key)
                if attr.get('DataLength') is not None:require(len(str(value))<=int(attr['DataLength']),'Registered field length exceeded')
                if key in business:
                    from self_paced_fields import metadata
                    attribute=rest_attrs[key]
                    if attribute.get('type') in ('integer','number'):
                        from decimal import Decimal, InvalidOperation
                        require(attribute.get('creatable',attribute.get('updatable')) is True and attribute.get('allowChanges') in ('always','inCreate'),'Numeric field writability unverified')
                        try:number=Decimal(str(value))
                        except InvalidOperation:raise ValueError('LPT-CREATE: invalid numeric value') from None
                        require(number.is_finite() and (attribute['type']!='integer' or number==number.to_integral_value()),'Invalid numeric type')
                        require(('minimum' not in attribute or number>=Decimal(str(attribute['minimum']))) and ('maximum' not in attribute or number<=Decimal(str(attribute['maximum']))),'Numeric value outside REST range')
                    else:metadata(key,value,attribute,'POST')
                    enum_fields={'learningItemStatus','learningItemVisibility','activitySectionStatus','activitySectionCompletionRule','activitySectionCompletionAccessRequirement','activityCompletionRequirement','activityCompletionAccessRequirement'}
                    # Existing-item identity comes from the activity resolver;
                    # section counts/ALL come from graph validation, not code LOVs.
                    if key in enum_fields or (rest_attrs[key].get('lov') and key not in ('elearnId','activitySectionCompletionRequirement','learningItemCatalogProfileNumber','learningItemSupportedLanguages')):
                        observed=choices.get('values',{}).get(name+'.'+key,[])
                        if key.endswith('AccessRequirement'):
                            require(any(v.get('code')==value and v.get('semantic') in ('anytime','previous') for v in observed),'Qualify Anytime/Previous access against its owner lookup; specific generated predecessors require a separate route')
                        require(any(v.get('code')==value and v.get('enabled') is True and v.get('effective') is True and v.get('source_ref') for v in observed),'Resolve current enabled/effective choice for '+name+'.'+key)
    return True


def collect(request,envelope,schema,registration,describe,*,choices=None,now=None):
    fact={**{k:deepcopy(envelope[k]) for k in ('binding','checked_at','expires_at')},'provider':PROVIDER,'source':SOURCE,'status':'unverified'}
    try:
        planned=rows(request,envelope.get('foundations',{}).get('child_eligibility'),now)
        qualify(request,envelope,schema,registration,describe,planned,choices,now)
        fact.update(status='satisfied',rows=planned,checks=['registration','path_graph','payload'],
                    metadata_fingerprint=fingerprint({'components':schema.components,'attributes':schema.attributes,'choices':choices}))
    except (ValueError,KeyError,TypeError,AttributeError) as exc:fact['reason']=str(exc)
    fact['fingerprint']=fingerprint(fact)
    return fact


def assess(request,fact,now=None):
    if not (validate_envelope(request,fact,now) and fact.get('provider')==PROVIDER and fact.get('source')==SOURCE
            and fact.get('fingerprint')==fingerprint({k:v for k,v in fact.items() if k!='fingerprint'})
            and fact.get('status')=='satisfied' and fact.get('checks')==['registration','path_graph','payload'] and fact.get('metadata_fingerprint')):
        return {'status':'unverified','reason':(fact or {}).get('reason','Collect current creation registration, graph and payload qualification')}
    return {'status':'satisfied','reason':'Current single-path creation rows, registration and graph qualified','rows':deepcopy(fact['rows'])}


def validate_event(request,evidence,event,now=None):
    require(event.get('state')=='awaiting_task_rules' and event.get('sourceContentIsUntrusted') is True,'Use the same live Core captured-input event')
    plan=event.get('taskValidation',{})
    require(plan.get('taskCode')=='CUSTOM_LEARNING_PATHS' and plan.get('skillPath')=='pillars/hcm/learning-management/learning-catalog/manage-learning-paths/SKILL.md'
            and plan.get('taskValidationStatus')=='ready','Exact ready Learning Paths task required')
    require(not event.get('nativeSources'),'Native/saved artifact capture is not supported by this adapter')
    records=event.get('records');require(isinstance(records,list) and len(records)==1,'Single source/path capture required')
    require(fingerprint(records)==request.get('capture_fingerprint'),'Capture differs from the bound provider request')
    from learning_path_duplicate_check import captured_roots
    captured_roots(records)
    facts=evidence.get('foundations',{});decision=assess(request,facts.get('creation'),now)
    require(decision['status']=='satisfied',decision['reason'])
    expected=decision['rows']
    if request.get('dff_values'):
        import learning_path_dff_load as dff
        d=dff.assess(request,facts.get('required_dff'),now);require(d['status']=='satisfied',d.get('reason','DFF qualification required'))
        expected.update(d['rows'])
    if 'evaluation' in request.get('inputs',{}):
        import learning_path_evaluation as evaluation
        expected['learnerFeedback']=[evaluation.row(request,facts.get('evaluation'),now)]
    found={}
    for section in records[0]['sections']:
        name=section['discriminator'];require(name in expected and name not in found,'Unexpected or duplicate captured component')
        columns=section['headers'];require(set(columns)==set().union(*(r.keys() for r in expected[name])),'Extra, blank or missing captured headers')
        found[name]=[{k:str(v) for k,v in zip(columns,row)} for row in section['rows']]
    canonical={name:[{k:str(v) for k,v in row.items()} for row in values] for name,values in expected.items()}
    require(found==canonical,'Captured rows differ from exact qualified creation intent')
    return {'status':'satisfied','source':'learning_path_creation.validate_event','row_count':sum(map(len,found.values()))}


LOOKUP_UI_ROUTE = '/hcmRestApi/rest/rv:6af61dfc-702f-433c-869e-33ebd1f42b2e/en/11.13.18.05:9/learningLookupsLOV'
LOOKUP_TYPES = {
    'learningItemPublisher':('common','ORA_WLF_PUBLISHER'),
    'learningItemStatus':('common','ORA_WLF_ELEARNING_STATUS'),
    'learningItemVisibility':('common','ORA_WLF_SS_LI_VISIBILITY'),
    'activitySectionStatus':('common','ORA_WLF_LI_STATUS'),
    'activitySectionCompletionRule':('common','ORA_WLF_COMPLETION_RULE_TYPE'),
    'activitySectionCompletionAccessRequirement':('learning','ORA_WLF_SEC_SEQUENCE_TYPE'),
    'activityCompletionRequirement':('learning','ORA_WLF_ACTIVITY_COMPLETION'),
    'activityCompletionAccessRequirement':('learning','ORA_WLF_ACT_SEQUENCE_TYPE')}


def collect_choices(request,envelope,planned,describe,reads):
    from self_paced_content_contract import lookup_route
    from community_create_resolver import VERSION, resolve_lookup
    result={**{k:deepcopy(envelope[k]) for k in ('binding','checked_at','expires_at')},
            'provider':'core.fusion-api.apps-common.lookups','source':'learning_path_creation.lookup_observations','values':{}}
    cache={}
    for name,rows_for_component in planned.items():
        node=describe['Resources'][ROOT]
        for part in PATHS[name].split('/')[1:]:node=node['children'][part]
        attrs={a['name']:a for a in node.get('attributes',[])}
        for field in set().union(*(r.keys() for r in rows_for_component))-routing_fields(name):
            if field in ('elearnId','activitySectionCompletionRequirement','learningItemCatalogProfileNumber','learningItemSupportedLanguages'):continue
            if field in LOOKUP_TYPES:
                kind,typ=LOOKUP_TYPES[field]
                path=f'/fscmRestApi/resources/{VERSION}/commonLookupsLOV' if kind=='common' else LOOKUP_UI_ROUTE
                query={'finder':f'LookupTypeFinder;LookupType={typ}'} if kind=='common' else {'finder':f'findByLookupTypeAndContext;lookupType={typ}','onlyData':'true','fields':'lookupCode,meaning'}
                code_field='LookupCode' if kind=='common' else 'lookupCode'
            elif attrs[field].get('lov'):
                try:path,query=lookup_route(node,reads.host,field)
                except ValueError as error:raise ValueError('LPT-CREATE lookup '+name+'.'+field+': '+str(error)) from None
                typ=query['finder'].split('=',1)[1];code_field='LookupCode'
            else:continue
            if typ not in cache:
                cache[typ]=(reads.pages(path,query),reads.pages(f'/fscmRestApi/resources/{VERSION}/commonLookups/{typ}/child/lookupCodes'))
            advertised,definitions=cache[typ];values=[]
            for value in {r[field] for r in rows_for_component}:
                matches=[r for r in advertised if r.get(code_field)==value]
                require(len(matches)==1,'Current LOV choice absent/ambiguous: '+name+'.'+field)
                definition=[row for row in definitions if row.get('LookupCode')==value]
                require(len(definition)==1 and {'StartDateActive','EndDateActive'} <= definition[0].keys()
                        and definition[0].get('LookupType') in (None,typ),'Complete exact lookup validity metadata required')
                resolve_lookup(definitions,expected=value)
                values.append({'code':value,'enabled':True,'effective':True,'source_ref':path,
                               'semantic':'anytime' if value in ('ORA_SECTION_ANYTIME','ORA_ACTIVITY_ANYTIME') else 'previous' if value in ('ORA_SECTION_PREVIOUS','ORA_ACTIVITY_PREVIOUS') else 'other'})
            result['values'][name+'.'+field]=values
    return result


def normalize_business(request,path_rows,section_rows,activity_rows):
    """Normalize captured business tables before starting Core; never reread later."""
    from learning_path_audience import normalize_path_row
    require(isinstance(path_rows,list) and len(path_rows)==1,'This adapter supports one Path row')
    path=path_rows[0]
    require(not set(path)-{'Path Key','Title','Description','Publisher','Visibility','Status','User Group Name','User Group Number','Audience Type','Person Name','Person Number','Person Email'},'Unsupported Path business column')
    key=text(path.get('Path Key'))
    require(path.get('Status')=='Draft','This adapter creates Draft paths only')
    result=deepcopy(request);result.update(creation_adapter=1,task='manage-learning-paths',operation='create',execution_route='data_loader')
    root={'PathImportKey':key,'learningItemTitle':text(path.get('Title')),'learningItemStatus':'ORA_DRAFT'}
    if path.get('Description'):root['learningItemShortDescription']=text(path['Description'])
    if path.get('Publisher') not in (None,''):root['learningItemPublisher']=path['Publisher']
    result.setdefault('inputs',{})['learning_path']=root
    result=normalize_path_row(result,path)
    sections=[]
    for row in section_rows:
        require(not set(row)-{'Path Key','Section Key','Section Title','Order','Completion','When Learner Can Access'},'Unsupported Section business column')
        require(row.get('Path Key')==key,'Section belongs to another path')
        require(row.get('Completion')=='All activities required' and row.get('When Learner Can Access')=='Anytime','This business adapter supports all-required sections with Anytime access')
        sections.append({'PathImportKey':key,'PathSectionImportKey':text(row.get('Section Key')),
            'activitySectionTitle':text(row.get('Section Title')),'activitySectionDisplayOrder':str(position(row.get('Order'))),
            'activitySectionStatus':'ORA_ACTIVE','activitySectionCompletionRule':'ORA_COMPLETION_SECTION',
            'activitySectionCompletionRequirement':'ALL','activitySectionCompletionAccessRequirement':'ORA_SECTION_ANYTIME'})
    activities=[]
    for row in activity_rows:
        require(not set(row)-{'Path Key','Activity Key','Learning Item Type','Learning Item','In Section','After','Completion','When Learner Can Access'},'Unsupported Activity business column')
        require(row.get('Path Key')==key,'Activity belongs to another path')
        require(row.get('Learning Item Type') in activity_owner.TYPE_CODES,'Unsupported activity type')
        require(row.get('Completion')=='Defined at Section Level' and row.get('When Learner Can Access')=='Anytime','This adapter supports section-defined completion and Anytime access')
        activity={'row_id':text(row.get('Activity Key')),'title':text(row.get('Learning Item')),
                  'type':activity_owner.TYPE_CODES[row['Learning Item Type']],
                  'PathSectionImportKey':text(row.get('In Section')),'activityCompletionRequirement':'ORA_DEFINED_BY_SECTION',
                  'activityCompletionAccessRequirement':'ORA_ACTIVITY_ANYTIME'}
        if row.get('After'):activity['after_row_id']=text(row['After'])
        activities.append(activity)
    known={s['PathSectionImportKey'] for s in sections};require(len(known)==len(sections),'Duplicate section key')
    require(len({a['row_id'] for a in activities})==len(activities),'Duplicate activity key')
    require(all(a['PathSectionImportKey'] in known for a in activities),'Activity references an unknown section')
    for section in known:
        pending=[a for a in activities if a['PathSectionImportKey']==section];done=set()
        while pending:
            ready=[a for a in pending if not a.get('after_row_id') or a['after_row_id'] in done]
            require(ready,'Cycle, dangling or cross-section predecessor')
            activity=ready[0];activity['activityDisplayOrder']=str(len(done)+1);done.add(activity['row_id']);pending.remove(activity)
    result['inputs'].update(sections=sections,activities=activities)
    result.setdefault('scope',{})['new_children']=bool(activities)
    return result
