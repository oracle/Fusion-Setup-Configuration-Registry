"""Association reads and request-bound policy; core owns all transport."""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from pathlib import Path
import re

import community_association_contract as C
import community_association_verification as V
import community_parent_operations as O
import community_learning_target as targets
from community_parent_proposal import require, fingerprint, subtype

IDENTITY=('learningItemId','learningItemNumber','learningItemType','learningItemSubType')
ASSOCIATION=('learningItemId','learningItemNumber','associationId','associationNumber','featuredStartDate','featuredEndDate')


def source_fingerprint(task):
    files=sorted((O.AREA/'scripts').glob('community_association_*.py')) + [O.AREA/'scripts/community_learning_target.py', O.AREA/'scripts/community_target_search.py']
    return fingerprint({'parent':O.source_fingerprint(task),'association':{p.name:p.read_text() for p in files},
                        'workflow':(O.AREA/'references/association-workflow.md').read_text(),
                        'access_source':(O.AREA/'references/association-access-source-evidence.md').read_text(),
                        'loader_source':(O.AREA/'references/association-loader-mapping.md').read_text()})


def snapshot(parent,target,rows):
    return {'parent':{k:parent.get(k) for k in (*IDENTITY,'learningItemStatus')},
            'target':{k:target.get(k) for k in (*IDENTITY,'learningItemStatus')},
            'associations':sorted([{k:r.get(k) for k in ASSOCIATION} for r in rows],key=lambda x:str(x['learningItemId']))}


class Provider(O.LiveProvider):
    def __init__(self,project,task,evidence=None):
        super().__init__(project,task=task)
        self.evidence=evidence or {}
        self.read_roots=self.read_roots+tuple(f'/hcmRestApi/resources/{O.R.VERSION}/{root}' for root in ('learningCourses','learningSelfPacedItems','learningPaths'))

    def inspect(self,request,row):
        V.authorize(self,request['task'],str(next(iter(request['parent'].values()))))
        parent=O.find(self,request['parent'])
        require(parent.get('learningItemStatus')=='ORA_ACTIVE','Association changes require an Active parent.')
        active=O.managers(self,parent)
        require(active,'Parent has no active manager.')
        parent_path=O.safe_link(O.returned_link(parent,'self'),self.host)
        collection=V.safe_path(O.returned_link(parent,'child',C.CHILD),self.host,parent_path+'/child/'+C.CHILD)
        rows=self.pages(collection)
        require(all(isinstance(x,dict) and x.get('learningItemId') is not None and x.get('learningItemNumber') for x in rows),'Incomplete association identities.')
        require(len({str(x['learningItemId']) for x in rows})==len(rows) and len({x['learningItemNumber'] for x in rows})==len(rows),'Duplicate association identities.')
        target=self.find_target(row)
        require(str(parent['learningItemId'])!=str(target['learningItemId']),'Self-association is unsupported.')
        result = {'parent':parent,'target':target,'associations':rows,'managers':active,'collection_path':collection}
        # Preserve child content for Official and Self-service targets.
        # Existing Category-to-Topic operations retain their read prerequisites.
        if row['target_task'] in targets.TOPIC_COMMUNITIES:
            result['target_retained'] = V.community_children(self, target)
            if row['operation'] == 'add':
                require(not any(str(r['learningItemId']) == str(parent['learningItemId'])
                                for r in result['target_retained']), 'Cyclic Community association.')
        return result

    def find_target(self,row):
        task=row['target_task'];selector=row['target']
        V.authorize(self,task,str(next(iter(selector.values()))))
        resource=V.TARGETS[task][0];root=f'/hcmRestApi/resources/{O.R.VERSION}/{resource}'
        field='learningItemNumber' if 'number' in selector else 'learningItemId';value=next(iter(selector.values()))
        query=({'q':field+'='+O.quote(value)+" AND learningItemSubType="+O.quote(targets.COMMUNITY_SUBTYPES[task])} if task in targets.COMMUNITIES else
               {'finder':('findByLearningItemNumber' if field=='learningItemNumber' else 'findByLearningItemId')+';'+field+'='+value})
        if task == 'manage-learning-paths':
            require(field == 'learningItemNumber', 'Select a Learning Path by exact number; ID selection is not supported by this adapter.')
            metadata=O.R.resource(self.get(root+'/describe'),resource)
            finders=metadata.get('collection',{}).get('finders',[])
            require(any(f.get('name') == 'findByLearningItemNumber' and
                        any(a.get('name') == 'learningItemNumber' for a in f.get('attributes', []))
                        for f in finders), 'Learning Path exact-number finder is unavailable.', 'catalog mismatch')
        if task not in targets.COMMUNITIES and field=='learningItemId':
            metadata=O.R.resource(self.get(root+'/describe'),resource)
            finders=metadata.get('collection',{}).get('finders',[])
            require(any(f.get('name')=='findByLearningItemId' and any(a.get('name')=='learningItemId' for a in f.get('attributes',[])) for f in finders),
                    'Owner does not advertise the exact ID finder; supply the item number.', 'catalog mismatch')
        rows=self.pages(root,query)
        require(len(rows)==1 and str(rows[0].get(field))==value,'Target must resolve exactly once.', 'catalog mismatch')
        path=V.safe_path(O.returned_link(rows[0],'self'),self.host,root,item=True)
        target=self.get(path)
        require(str(target.get(field))==value and str(target.get('learningItemId'))==str(rows[0].get('learningItemId')),'Target changed during resolution.')
        targets.validate_owner(task, target)
        require(target.get('learningItemStatus')=='ORA_ACTIVE','Target must be Active.')
        require(str(target.get('learningItemId','')).isascii() and str(target.get('learningItemId','')).isdecimal()
                and isinstance(target.get('learningItemNumber'),str) and re.fullmatch(r'[A-Za-z0-9_-]+',target['learningItemNumber']), 'Incomplete target identity.')
        return target

    def qualify(self,request,row,observed):
        parent,target=observed['parent'],observed['target']
        operation='topic_relationship' if request['task']=='manage-categories' else 'catalog_relationship'
        req={'task':request['task'],'operation':operation,'association_operation':row['operation'],
             'environment':self.environment,'host':self.host,'runbook_ref':self.runbook_ref,'principal':'',
             'row_id':row['row_id'],'object_key':str(parent['learningItemId']),
             'target_key':str(target['learningItemId']),'inputs':deepcopy(row),'parent':request['parent'],
             'scope':{},'execution_route':'data_loader'}
        bound,evidence=O.foundations.collect(req,self.project,self.evidence.get(row['row_id']))
        # Association add/remove have a reviewed active-manager route; other scopes retain owner audit.
        access=O.access.assess_access(bound,evidence)
        require(access['status']=='satisfied',access['next_action'],'auth/authz')
        if row['operation'] in ('add','remove','feature') and 'object_access' not in evidence and access.get('privilege')=='ORA_WLF_MANAGE_CATALOG_LEARNING_COMMUNITY':
            person=self.session_person(bound['principal'])
            evidence['object_access']={**{k:evidence[k] for k in ('binding','checked_at','expires_at')},
                'owner':'learning-catalog.community-manager','source':'CanManageLearningItemUtil.canManage',
                'object_key':str(parent['learningItemId']),'target_key':str(target['learningItemId']),
                'principal':bound['principal'],'operation':bound['operation'],'identity_source':'exact_scim_worker',
                'person_id':person,'complete':True,'community_subtype':subtype(request['task']),
                'manager_rows':[{k:m.get(k) for k in ('userAccessPersonId','userAccessType','userAccessStatus')} for m in observed['managers']]}
        scope=O.access.assess_scope(bound,access,object_access=evidence.get('object_access'))
        require(scope['status']=='satisfied',scope['next_action'],'auth/authz')
        effect=evidence.get('association_access')
        if effect is not None or scope.get('basis')!='community_manager':
            require(C.proof(bound,effect,'hcm-security') and effect.get('decision')=='allow'
                    and effect.get('operation')==row['operation'] and effect.get('parent_id')==str(parent['learningItemId'])
                    and effect.get('target_id')==str(target['learningItemId']) and effect.get('report_reference'),
                    'Exact relationship security evidence is required outside the verified active-manager association path.', 'auth/authz')
        else:
            evidence['association_access_assessment']={'status':'satisfied','basis':'source_backed_active_manager_'+row['operation'],
                'source':'references/association-access-source-evidence.md','operation':row['operation'],
                'parent_id':str(parent['learningItemId']),'target_id':str(target['learningItemId']),
                'deployed_code_version_verified':False}
        loaded=self.loader();describe=self.get(O.R.ROOT+'/describe')
        capability=C.route(bound,describe,loaded,evidence)
        if capability['route']=='data_loader':
            loader=O.preflight.assess_loader_access(bound,evidence)
            from catalog_preflight import permits_loader_assessment
            require(loader['status']=='satisfied' or permits_loader_assessment(loader),loader['next_action'],'auth/authz')
            evidence['loader_access_assessment']=loader
        return {'request':bound,'evidence':evidence,'capability':capability,'describe_fingerprint':fingerprint(describe)}


def resolve_row(request,row,provider):
    observed=provider.inspect(request,row)
    parent,target=observed['parent'],observed['target'];rows=observed['associations']
    matches=[r for r in rows if str(r['learningItemId'])==str(target['learningItemId']) or r['learningItemNumber']==target['learningItemNumber']]
    require(len(matches)<=1 and all(str(r['learningItemId'])==str(target['learningItemId']) and r['learningItemNumber']==target['learningItemNumber'] for r in matches),'Ambiguous association match.')
    base={'row_id':row['row_id'],'operation':row['operation'],'target_task':row['target_task'],'request_row':deepcopy(row),
          'parent':{k:parent.get(k) for k in (*IDENTITY,'learningItemTitle','learningItemStatus')},
          'target':{k:target.get(k) for k in (*IDENTITY,'learningItemTitle','learningItemStatus')},
          'collection_path':observed['collection_path'],'state':snapshot(parent,target,rows),
          'manager_fingerprint':fingerprint(observed['managers']),
          'retained_associations':[{k:x.get(k) for k in ASSOCIATION} for x in rows if x not in matches]}
    if 'target_retained' in observed:
        base['target_retained'] = deepcopy(observed['target_retained'])
    if (row['operation']=='add' and matches) or (row['operation']=='remove' and not matches):
        return {**base,'status':'already_present' if matches else 'already_absent','write_eligible':False}
    if row['operation']=='feature':
        require(len(matches)==1, 'Feature requires an existing association; add it separately.')
        base['association']={k:matches[0].get(k) for k in ASSOCIATION}
        base['item_path']=V.safe_path(O.returned_link(matches[0],'self'),provider.host,observed['collection_path'],item=True)
        require(base['item_path'].rsplit('/',1)[1]==target['learningItemNumber'], 'Unconfirmed association item key mapping.')
        base['featured_fields']={dst:row[src] for src,dst in
            (('featured_start','featuredStartDate'),('featured_end','featuredEndDate')) if src in row}
        effective={**matches[0],**base['featured_fields']}
        start,end=effective.get('featuredStartDate'),effective.get('featuredEndDate')
        require(not end or bool(start), 'Featured end requires start, including current dates.')
        require(not (start and end) or start<=end, 'Featured start must not follow end.')
        if all(matches[0].get(k)==v for k,v in base['featured_fields'].items()):
            return {**base,'status':'no_op','write_eligible':False}
    if row['operation']=='remove':
        # Featuring belongs to this association. Delete it through the same
        # qualified child route; retain dates in the stale-state snapshot.
        base['association']={k:matches[0].get(k) for k in ASSOCIATION}
        base['item_path']=V.safe_path(O.returned_link(matches[0],'self'),provider.host,observed['collection_path'],item=True)
        require(base['item_path'].rsplit('/',1)[1]==target['learningItemNumber'], 'Unconfirmed association item key mapping.')
    qualification=provider.qualify(request,row,observed)
    if row['operation']=='remove' and any(matches[0].get(k) for k in ('featuredStartDate','featuredEndDate')):
        require(qualification['capability']['route']=='data_loader',
                'Featured association removal requires the qualified Data Loader route.')
    now=datetime.now(timezone.utc)
    return {**base,**qualification,'status':'ready_for_preparation','write_eligible':False,
            'state_fingerprint':fingerprint(base['state']),'source_fingerprint':source_fingerprint(request['task']),
            'binding':{k:getattr(provider,k) for k in ('host','environment','runbook_ref')},
            'checked_at':now.isoformat(),'expires_at':(now+timedelta(minutes=5)).isoformat()}


def resolve(request,provider):
    request=C.normalize(request);require(request['task']==provider.task,'Provider task differs.')
    results=[]
    for row in request['rows']:
        if row['disposition']!='include':results.append({'row_id':row['row_id'],'status':row['disposition'],'request_row':row});continue
        try:results.append(resolve_row(request,row,provider))
        except Exception as exc:
            results.append({'row_id':row['row_id'],'status':'blocked','request_row':row,'failure_class':getattr(exc,'failure_class','transport/environment'),
                            'reason':str(exc) if isinstance(exc,(O.ContractError,O.R.ResolutionError)) else 'Provider assessment incomplete; resume owning workflow.'})
    pairs={}
    for row in results:
        if row.get('target'):pairs.setdefault(str(row['target']['learningItemId']),[]).append(row)
    for same in pairs.values():
        if len(same)>1:
            for row in same:row.update(status='blocked',reason='Multiple selectors resolve to the same target; consolidate.')
    out={'request':request,'rows':results,'status':'blocked' if any(x['status']=='blocked' for x in results) else 'resolved','write_eligible':False}
    out['fingerprint']=fingerprint(out)
    return out
