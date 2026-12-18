"""Draft activity changes: exact identities, before/after graph and Core rows.

No REST writes, enrollment changes, implicit clearing or new parent creation.
"""
from copy import deepcopy
from catalog_access import validate_envelope, fingerprint
from community_create_resolver import resource, attributes
from event_activation import read_event
from event_activity_contract import graph
from event_definition import definition, require

SOURCE='event_activity_update.collect'
BASE_FIELDS={'title','startDate','endDate','timezone','classrooms','instructors'}


def require_update_controls(headers):
    if list(headers).count('effectiveOf')!=1:
        raise ValueError('EVT-ACTIVITY-DATE-MAPPING: activities PATCH requires its own registered effectiveOf transport control; the parent control is insufficient. Resolve the component registration/backend mapping before another update.')


def prepare_request(request,changes,reads):
    """Read the baseline and propose exact changes before identity binding/capture."""
    from uuid import uuid4
    prepared=deepcopy(request)
    same_intent=request.get('phase')=='activities' and request.get('inputs',{}).get('activity_changes')==changes
    changed_window=any(c.get('action')=='add' or c.get('action')=='update' and
                       set(c.get('changes',{})) & {'startDate','endDate','timezone','classrooms'}
                       for c in changes if isinstance(c,dict))
    if changed_window and not same_intent:
        prepared['inputs'].pop('classroom_user_confirmation',None)
        prepared['inputs'].pop('undefined_classroom_policy',None)
    prepared['phase']='activities'
    prepared.setdefault('inputs',{})['activity_changes']=deepcopy(changes)
    intent(prepared)
    parent,baseline=read_event(reads,prepared['object_key'])
    proposed=deepcopy(baseline)
    keys=prepared['inputs'].setdefault('activity_import_keys',{})
    for change in changes:
        if change['action']=='add':
            keys.setdefault(change['reference'],uuid4().hex.upper())
            proposed.append(deepcopy(change['values']))
        else:
            found=[r for r in proposed if r.get('activityNumber')==change['activity_number']]
            require(len(found)==1,'Activity must belong to the selected parent')
            if change['action']=='remove':proposed.remove(found[0])
            else:found[0].update(change['changes'])
    prepared['inputs']['event']=definition(parent,proposed)
    return prepared


def intent(request):
    require(request.get('operation')=='update' and request.get('phase')=='activities', 'Explicit activity-update phase required')
    changes=request.get('inputs',{}).get('activity_changes')
    require(isinstance(changes,list) and changes and not request['inputs'].get('changes')
            and not request['inputs'].get('clear_fields'),'Activity-only nonempty changes required')
    seen=set()
    for change in changes:
        action=change.get('action') if isinstance(change,dict) else None
        allowed={'action','reference','values'} if action=='add' else {'action','activity_number','changes'} if action=='update' else {'action','activity_number'}
        require(action in ('add','update','remove') and set(change)==allowed,'Exact add/update/remove activity intent required')
        if action!='remove':
            require(isinstance(change['values' if action=='add' else 'changes'],dict),'Activity values/changes must be a field map')
        key=change.get('reference') if action=='add' else change.get('activity_number')
        require(isinstance(key,str) and key.strip() and key not in seen,'Distinct activity identities/references required')
        seen.add(key)
    return deepcopy(changes)


def collect(request,envelope,reads,schema,describe):
    from event_activity_policies import FIELDS as POLICY
    changes=intent(request)
    add_contract=None
    if any(c['action']=='add' for c in changes):
        from event_activity_add_contract import collect as qualify_add
        add_contract=qualify_add(schema)
    if any(c['action']=='update' for c in changes):
        require_update_controls(schema.sections_by_discriminator['activities'].attribute_names)
    parent,baseline=read_event(reads,request['object_key'])
    require(str(parent.get('learningItemId'))==str(request.get('object_id'))
            and parent.get('learningItemStatus')=='ORA_DRAFT'
            and parent.get('learningItemVisibility')=='PUBLIC'
            and parent.get('learningItemType')=='ORA_IN_PERSON'
            and parent.get('learningItemCatalogProfileNumber')==request.get('cap_number'),
            'Activity maintenance currently requires the exact Public in-person Draft and unchanged CAP')
    require(baseline and all(r.get('activityNumber') and r.get('activityId') for r in baseline)
            and len({r['activityNumber'] for r in baseline})==len(baseline),'Exact distinct persisted activities required')
    component=schema.components.get('activities',{})
    headers=set(schema.sections_by_discriminator['activities'].attribute_names)
    require(component.get('ParentBusObjFileDiscriminator')=='learningEvents'
            and component.get('SupportedActionsCode') in ('MERGE','MERGE_DELETE'), 'Registered child ancestry and MERGE required')
    keys={a['AttributeName']:a for a in schema.attributes.get('activities',[])}
    require(keys.get('activityNumber',{}).get('AttributeType')=='ORA_SURROGATE_KEY'
            and keys.get('activityNumber',{}).get('AttributeMapKeyReferenceType')=='LOCAL'
            and keys.get('learningItemNumber',{}).get('AttributeType')=='ORA_PARENT_SURROGATE_KEY'
            and keys.get('learningItemNumber',{}).get('AttributeMapKeyReferenceType')=='PARENT', 'Current existing child/parent key mapping required')
    node=resource(describe,'learningEvents')['children']['activities'];meta=attributes(node)
    proposed=deepcopy(baseline);rows=[];before_after=[]
    for change in changes:
        action=change['action'];method={'add':'POST','update':'PATCH','remove':'DELETE'}[action]
        scope='collection' if action=='add' else 'item'
        expected_action={'POST':'create','PATCH':'update','DELETE':'delete'}[method]
        require(any(a.get('method')==method and a.get('name',expected_action)==expected_action and not a.get('header')
                    for a in node.get(scope,{}).get('actions',[])), 'Current child '+method+' contract required')
        row={'learningItemNumber':request['object_key'],'RestAction':method}
        if action=='add':
            values=change['values'];key=request['inputs'].get('activity_import_keys',{}).get(change['reference'])
            require(isinstance(key,str) and key.strip() and key in set(request['inputs']['activity_import_keys'].values()), 'Retained generated activity correlation required')
            require(keys['activityNumber'].get('UserKeyAttrNames')=='EventActivityImportKey'
                    and keys.get('EventActivityImportKey',{}).get('AttributeType')=='ORA_USER_KEY', 'Generated activity import-key alternative required')
            require(set(values)<=(BASE_FIELDS|POLICY|{'activityType'})
                    and values.get('activityType')=='ORA_ILT_ACTIVITY','Supported complete in-person activity definition required')
            row.update(values,EventActivityImportKey=key);proposed.append(deepcopy(values))
            before_after.append({'action':'add','reference':change['reference'],'before':None,'after':deepcopy(values)})
        else:
            found=[r for r in proposed if r.get('activityNumber')==change['activity_number']]
            require(len(found)==1,'Activity not found under this parent')
            old=found[0];row['activityNumber']=old['activityNumber']
            if action=='remove':
                require(component['SupportedActionsCode']=='MERGE_DELETE','Registered child DELETE required')
                proposed.remove(old);after=None
            else:
                values=change['changes'];require(isinstance(values,dict) and values and set(values)<=(BASE_FIELDS|POLICY),'Supported explicit activity changes required')
                row.update(values,effectiveOf='RangeMode=UPDATE');after={**old,**values};proposed[proposed.index(old)]=after
            before_after.append({'action':action,'activity_number':old['activityNumber'],'before':deepcopy(old),'after':deepcopy(after)})
        require(set(row)<=headers,'Unregistered activity fields')
        for name,value in row.items():
            require(isinstance(value,str) and value.strip() and not any(c in value for c in '|\r\n\x00'),'Nonblank scalar activity values required; no clearing')
            if name not in ('learningItemNumber','activityNumber','EventActivityImportKey','RestAction','effectiveOf'):
                attr=meta.get(name,{})
                require(attr.get('updatable') is True and attr.get('allowChanges') in (('always','inCreate') if action=='add' else ('always',)), 'Field lacks operation-specific writable evidence: '+name)
        rows.append(row)
    require(proposed,'Retain at least one scheduled activity')
    correlations=list(request['inputs'].get('activity_import_keys',{}).values())
    require(set(request['inputs'].get('activity_import_keys',{}))==
            {c['reference'] for c in changes if c['action']=='add'},'Correlation keys must match added activities only')
    require(len(correlations)==len(set(correlations)),'Duplicate retained activity import keys')
    expected=definition(parent,proposed)
    require(request['inputs'].get('event')==expected,'Proposed complete activity graph differs from the current Draft plus changes')
    graph(request)
    from datetime import datetime
    instant=lambda value:datetime.fromisoformat(value.replace('Z','+00:00'))
    boundaries={name:{'before':combine(baseline,key=lambda a:instant(a[field]))[field],
                      'after':combine(proposed,key=lambda a:instant(a[field]))[field]}
                for name,field,combine in [('start','startDate',min),('end','endDate',max)]}
    fact={**{k:deepcopy(envelope[k]) for k in ('binding','checked_at','expires_at')},
          'source':SOURCE,'parent':deepcopy(parent),'baseline_activities':deepcopy(baseline),'activities':deepcopy(proposed),
          'changes':changes,'definition':expected,'rows':rows,'before_after':before_after,'boundary_delta':boundaries,
          'warnings':[],'writable':sorted(BASE_FIELDS|POLICY|{'activityType'}),
          'impact':'Draft activities only; no learner enrollment, activation or notifications requested.'}
    if any(c['action']=='update' for c in changes):
        fact['date_transport']={'component':'activities','column':'effectiveOf','value':'RangeMode=UPDATE'}
    if add_contract is not None:fact['add_contract']=add_contract
    fact['fingerprint']=fingerprint(fact)
    return fact


def assess(request,snapshot,now=None):
    try:
        require(validate_envelope(request,snapshot,now) and snapshot.get('source')==SOURCE
                and snapshot.get('fingerprint')==fingerprint({k:v for k,v in snapshot.items() if k!='fingerprint'})
                and snapshot['changes']==intent(request) and snapshot['definition']==request['inputs']['event'], 'Changed/stale activity update evidence')
        if any(c['action']=='add' for c in snapshot['changes']):
            from event_activity_add_contract import require_contract
            require_contract(snapshot.get('add_contract'))
        if any(c['action']=='update' for c in snapshot['changes']):
            patches=[row for row in snapshot['rows'] if row.get('RestAction')=='PATCH']
            require(snapshot.get('date_transport')=={'component':'activities','column':'effectiveOf','value':'RangeMode=UPDATE'}
                    and len(patches)==sum(c['action']=='update' for c in snapshot['changes'])
                    and all(row.get('effectiveOf')=='RangeMode=UPDATE' for row in patches),
                    'Current component-scoped date transport required; legacy snapshots cannot authorize PATCH')
        return {'status':'satisfied','warnings':snapshot['warnings']}
    except (ValueError,KeyError,TypeError):return {'status':'unverified','warnings':[]}


def revalidate(reads,request,snapshot,now=None):
    """Fresh owner GET immediately before approval; changed state requires restart."""
    require(assess(request,snapshot,now)['status']=='satisfied','Fresh activity maintenance evidence required')
    parent,children=read_event(reads,request['object_key'])
    clean=lambda row:{k:v for k,v in row.items() if k not in ('links','@context')}
    canonical=lambda rows:sorted((clean(r) for r in rows),key=lambda r:str(r.get('activityNumber')))
    require(clean(parent)==clean(snapshot['parent'])
            and canonical(children)==canonical(snapshot['baseline_activities']),
            'Draft or activity state changed after preview; restart validation and approval')


def verify(reads,request,snapshot):
    from event_readback import verify as verify_graph
    from catalog_access import binding
    from datetime import datetime
    # Reconciliation/readback must remain possible after approval evidence expires.
    require(snapshot.get('source')==SOURCE and snapshot.get('binding')==binding(request)
            and snapshot.get('fingerprint')==fingerprint({k:v for k,v in snapshot.items() if k!='fingerprint'}),
            'Exact original activity update evidence required')
    result=verify_graph(reads,request,request['object_key'],expected_status='ORA_DRAFT')
    parent,actual=read_event(reads,request['object_key'])
    by_number={r.get('activityNumber'):r for r in actual}
    original_numbers={r['activityNumber'] for r in snapshot['baseline_activities']}
    original_ids={str(r['activityId']) for r in snapshot['baseline_activities']}
    added=[r for r in actual if r.get('activityNumber') not in original_numbers]
    if (len(added)!=sum(c['action']=='add' for c in snapshot['changes'])
            or any(str(r.get('activityId')) in original_ids for r in added)):
        result['problems'].append('Added activity identities are not new and distinct')
    if any(c['activity_number'] in by_number for c in snapshot['changes'] if c['action']=='remove'):
        result['problems'].append('Removed activity remains under the parent')
    for row in snapshot['activities']:
        if row.get('activityNumber') and str(by_number.get(row['activityNumber'],{}).get('activityId'))!=str(row['activityId']):
            result['problems'].append('Existing activity identity changed: '+row['activityNumber'])
        if row.get('activityNumber') in by_number:
            for name,value in row.items():
                if name in ('links','@context','startDate','endDate','lastModifiedDate','lastModifiedByDisplayName') or isinstance(value,(dict,list)):
                    continue
                if str(by_number[row['activityNumber']].get(name))!=str(value):
                    result['problems'].append('Existing activity field changed or did not persist: '+name)
    if str(parent.get('learningItemId'))!=str(snapshot['parent']['learningItemId']):result['problems'].append('Parent identity changed')
    for name,value in snapshot['parent'].items():
        if name in ('eventStartDate','eventEndDate','learningItemLastModifiedDate','learningItemLastModifiedByDisplayName') or isinstance(value,(list,dict)):
            continue
        if str(parent.get(name))!=str(value):result['problems'].append('Unrequested parent field changed: '+name)
    for name,source,combine in [('eventStartDate','startDate',min),('eventEndDate','endDate',max)]:
        try:
            parse=lambda v:datetime.fromisoformat(v.replace('Z','+00:00'))
            expected=combine(parse(a[source]) for a in snapshot['activities'])
            if parse(parent[name])!=expected:result['problems'].append('Derived '+name+' differs')
        except (KeyError,TypeError,ValueError):result['problems'].append('Derived '+name+' unavailable')
    if result['problems']:result['status']='mismatched'
    return result
