"""Read the customer bulk workbook as data, never execute its instruction sheets.

Both customer and compact business layouts feed the same Learning/Core owners.
No transport, serialization, source snapshots or approvals live in this reader.
"""
from copy import deepcopy
from decimal import Decimal, InvalidOperation
import re
from datetime import date
from learning_path_creation import require, text
from learning_path_activity_resolver import TYPE_CODES

HEADERS={
 'Learning paths':['Path key *','Title *','Learning item number','Summary','Learning objective','Description','Ideal learner','Min effort hours','Min effort minutes','Max effort hours','Max effort minutes','Publisher','Instruction languages','Catalog administration profile','Start date','Scope'],
 'Sections':['Path key *','Section key *','Section name *','Description','Place after section key','Completion defined by *','Activities to complete','Number to complete','Access rule *','After specific section key'],
 'Activities':['Path key *','Section key *','Activity key *','Activity order *','Existing item number †','Existing item title †','Item type (optional)','Completion when defined by Activities','Access rule *','After specific activity key'],
 'Audience':['Path key *','Selection method *','Person name †','Person number †','Person email †','User group title or number †']}
REFERENCE={'Start here','Instructions','Examples','Lists','Lookups','Choices'}
ROOT_FIELDS={'Title *':'learningItemTitle','Learning item number':'learningItemNumber','Summary':'learningItemShortDescription',
 'Learning objective':'learningItemObjective','Description':'learningItemLongDescription','Ideal learner':'learningItemIdealLearner','Publisher':'learningItemPublisher','Start date':'learningItemPublishStartDate'}
ACCESS={'Anytime':'anytime','After previous completed':'previous','After specific completed':'specific'}


def read(core,source):
    book=core.xlsx._read_workbook(source,adf_rest_dates=True)
    sheets={s.title:s for s in book.sheets if s.state=='visible'}
    if 'Learning paths' not in sheets:return None
    require(not ('Path' in sheets),'Mixed customer and compact Path layouts are ambiguous')
    require(set(HEADERS)<=set(sheets),'Customer layout requires Learning paths, Sections, Activities and Audience')
    require(set(sheets)<=set(HEADERS)|REFERENCE,'Unexpected visible customer worksheet')
    result={}
    for name,columns in HEADERS.items():
        rows=list(sheets[name].rows)
        matches=[i for i,row in enumerate(rows) if list(row[:len(columns)])==columns and not any(row[len(columns):])]
        require(len(matches)==1,'Exact customer header row missing/ambiguous: '+name)
        records=[]
        for row in rows[matches[0]+1:]:
            if not any(v not in (None,'') for v in row):continue
            # Explicit reference-only footer, not an input record or instruction.
            if isinstance(row[0],str) and row[0].startswith('† ') and not any(row[1:]):continue
            require(not any(v not in (None,'') for v in row[len(columns):]),'Values beyond declared customer columns: '+name)
            records.append(dict(zip(columns,list(row)+['']*max(0,len(columns)-len(row)))))
        result[name]=records
    return result


def ordered(rows,key,after):
    require(len({r[key] for r in rows})==len(rows),'Duplicate local key: '+key)
    pending=list(rows);done=[];keys={r[key] for r in rows}
    for row in pending:
        require(not row.get(after) or row[after] in keys and row[after]!=row[key],'Dangling/self predecessor: '+after)
    while pending:
        ready=[r for r in pending if not r.get(after) or r[after] in {x[key] for x in done}]
        require(bool(ready),'Predecessor cycle: '+after)
        row=ready[0];pending.remove(row);done.append(row)
    return done


def effort(row,prefix):
    names=[prefix+' effort hours',prefix+' effort minutes']
    if not any(row.get(k) not in (None,'') for k in names):return None
    try:
        h=Decimal(str(row.get(names[0]) or '0'));m=Decimal(str(row.get(names[1]) or '0'))
        seconds=h*3600+m*60
        require(h>=0 and 0<=m<60 and seconds.is_finite() and seconds==seconds.to_integral_value(),'Invalid effort hours/minutes')
        return str(int(seconds))
    except InvalidOperation:raise ValueError('LPT-CREATE: Invalid effort hours/minutes') from None


def without_path_numbers(tables):
    result=deepcopy(tables)
    for row in result['Learning paths']:row['Learning item number']=''
    return result


def normalize(base,tables):
    paths=tables['Learning paths'];require(bool(paths),'At least one path required')
    keys=[text(row['Path key *']) for row in paths]
    require(len(set(keys))==len(keys),'Duplicate Path key')
    for name in ('Sections','Activities','Audience'):
        require(all(row['Path key *'] in keys for row in tables[name]),'Unknown Path key on '+name)
    requests=[]
    for row in paths:
        key=row['Path key *'];request=deepcopy(base)
        request.update(task='manage-learning-paths',operation='create',execution_route='data_loader',creation_adapter=1,
            customer_workbook_version=1,row_id=key,scope={},inputs={})
        root={'PathImportKey':key,'learningItemStatus':'ORA_DRAFT'}
        for label,field in ROOT_FIELDS.items():
            if row.get(label) not in (None,''):root[field]=text(row[label])
        require(root.get('learningItemTitle'),'Title required')
        if root.get('learningItemNumber'):require(bool(re.fullmatch(r'[A-Za-z0-9_.-]+',root['learningItemNumber'])),'Unsafe supplied Learning item number')
        if row.get('Start date'):
            try:date.fromisoformat(row['Start date'])
            except ValueError:raise ValueError('LPT-CREATE: Start date must be YYYY-MM-DD') from None
        from self_paced_visibility import visibility
        root['learningItemVisibility']=visibility(row['Scope'])
        for prefix,field in [('Min','learningItemMinimumEffortInSeconds'),('Max','learningItemMaximumEffortInSeconds')]:
            value=effort(row,prefix)
            if value is not None:root[field]=value
        require(int(root.get('learningItemMinimumEffortInSeconds','0'))<=int(root.get('learningItemMaximumEffortInSeconds',str(10**12))),'Minimum effort exceeds maximum')
        if row.get('Instruction languages'):request['language_names']=[text(v.strip()) for v in row['Instruction languages'].split(',')]
        if row.get('Catalog administration profile'):request['cap_name']=text(row['Catalog administration profile'])
        sections=[];activities=[]
        local=ordered([v for v in tables['Sections'] if v['Path key *']==key],'Section key *','Place after section key')
        require(bool(local),'At least one supplied section required; do not invent a UI default section')
        section_keys={s['Section key *'] for s in local}
        for i,section in enumerate(local,1):
            sk=text(section['Section key *']);scoped=key+':'+sk
            access=ACCESS.get(section['Access rule *']);require(access in ('anytime','previous'),'Specific access requires separately qualified generated predecessor references')
            require(access!='previous' or i>1,'First section cannot require previous completion')
            value={'PathImportKey':key,'PathSectionImportKey':scoped,'activitySectionTitle':text(section['Section name *']),
                'activitySectionDisplayOrder':str(i),'activitySectionStatus':'ORA_ACTIVE',
                'activitySectionCompletionAccessRequirement':'ORA_SECTION_ANYTIME' if access=='anytime' else 'ORA_SECTION_PREVIOUS'}
            require(not section.get('After specific section key'),'Specific access predecessor must not be silently dropped')
            if section.get('Description'):value['activitySectionDescriptionLong']=text(section['Description'])
            completion=section['Completion defined by *']
            require(completion in ('Section','Activities'),'Completion defined by must be Section or Activities')
            value['activitySectionCompletionRule']='ORA_COMPLETION_SECTION' if completion=='Section' else 'ORA_COMPLETION_ACTIVITY'
            if completion=='Activities':
                require(not section.get('Activities to complete') and not section.get('Number to complete'),'Activities-defined section must not supply section count')
                value['activitySectionCompletionRequirement']='ORA_COMPLETION_ACTIVITY'
            else:
                kind=section['Activities to complete'];require(kind in ('All','None','None (0)','Number'),'Choose section All, None or Number')
                require(kind=='Number' or not section.get('Number to complete'),'A supplied Number to complete requires Number selection')
                count='ALL' if kind=='All' else '0' if kind in ('None','None (0)') else section['Number to complete']
                require(count=='ALL' or bool(re.fullmatch(r'[0-9]+',str(count))),'Integral completion count required')
                value['activitySectionCompletionRequirement']=str(count)
            sections.append(value)
            items=[v for v in tables['Activities'] if v['Path key *']==key and v['Section key *']==sk]
            require(bool(items),'Supplied section has no activity rows')
            require(len({v['Activity key *'] for v in items})==len(items),'Duplicate Activity key within section')
            for activity in items:
                order=text(activity['Activity order *']);require(bool(re.fullmatch(r'[1-9][0-9]*',order)),'Positive Activity order required')
                title=activity.get('Existing item title †') or ''
                number=activity.get('Existing item number †') or ''
                require(bool(title or number),'Existing item title or number required')
                typ={**TYPE_CODES,'':'AUTO'}.get(activity.get('Item type (optional)') or '')
                require(typ is not None,'Unsupported existing item type')
                flag=activity.get('Completion when defined by Activities') or ''
                require(flag in ('Required','Optional') if completion=='Activities' else not flag,'Activity completion conflicts with section definition')
                ac=ACCESS.get(activity['Access rule *']);require(ac in ('anytime','previous'),'Specific activity access needs a separately qualified predecessor reference')
                require(ac!='previous' or int(order)>1,'First activity cannot require previous completion')
                require(not activity.get('After specific activity key'),'Specific activity key cannot be silently dropped')
                item={'row_id':scoped+':'+text(activity['Activity key *']),'title':title or number,'type':typ,
                    'PathSectionImportKey':scoped,'activityDisplayOrder':order,
                    'activityCompletionRequirement':'ORA_DEFINED_BY_SECTION' if completion=='Section' else 'ORA_REQUIRED' if flag=='Required' else 'ORA_OPTIONAL',
                    'activityCompletionAccessRequirement':'ORA_ACTIVITY_ANYTIME' if ac=='anytime' else 'ORA_ACTIVITY_PREVIOUS'}
                if number:item['number']=text(number)
                activities.append(item)
        require(all(v['Section key *'] in section_keys for v in tables['Activities'] if v['Path key *']==key),'Activity refers to an unknown section')
        request['inputs']={'learning_path':root,'sections':sections,'activities':activities}
        choices=[]
        for selection in tables['Audience']:
            if selection['Path key *']!=key:continue
            require(root['learningItemVisibility']=='PRIVATE','Audience row supplied for an Open path')
            if selection['Selection method *'].casefold()=='person':
                refs={kind:selection[label] for kind,label in [('number','Person number †'),('email','Person email †'),('name','Person name †')] if selection.get(label)}
                require(len(refs)==1,'Audience Person row requires exactly one name, number or email')
                kind=next(iter(refs));choices.append({'type':'Person','reference':{'kind':kind,'value':text(refs[kind])}})
                require(not selection.get('User group title or number †'),'Person row contains a group reference')
            else:
                require(selection['Selection method *'].casefold()=='user group','Unsupported audience selection method')
                require(not any(selection.get(k) for k in ('Person name †','Person number †','Person email †')),'Group row contains a person reference')
                choices.append({'type':'User Group','reference':{'kind':'auto','value':text(selection['User group title or number †'])}})
        if choices:request['customer_audiences']=choices
        requests.append(request)
    require(len({r['inputs']['learning_path']['learningItemTitle'] for r in requests})==len(requests),'Duplicate requested titles')
    supplied=[r['inputs']['learning_path'].get('learningItemNumber') for r in requests if r['inputs']['learning_path'].get('learningItemNumber')]
    require(len(set(supplied))==len(supplied),'Duplicate supplied path numbers')
    return requests
