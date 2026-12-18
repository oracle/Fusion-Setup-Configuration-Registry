"""Project-bound read-only parent/person selection. Prints minimal results only.

Does not assert write privileges, infer ownership or persist person data.
"""
import argparse
import json
from pathlib import Path
import community_parent_operations as O
import community_association_workflow as W
from community_create_resolver import module
from community_parent_proposal import require


def inspect(project, names):
    require(isinstance(names,list) and 0<len(names)<=10 and all(isinstance(n,str) and n.strip()==n and n for n in names), 'Supply exact names.')
    people_owner=module('membership_person_lookup','pillars/hcm/learning-management/learning-audience/scripts/person_lookup.py')
    output={'communities':[], 'people':[], 'write_eligible':False}
    first=None
    for task in ('manage-official-communities','manage-topics','manage-categories'):
        reads=O.LiveProvider(project,task=task);bound=W.binding(Path(project).resolve(),reads)
        if first is None:first=reads
        require(reads.host==first.host and reads.environment==first.environment,'Target changed.')
        rows=O.find(reads,{})
        candidates=[r for r in rows if 'test' in str(r.get('learningItemTitle','')).lower() and r.get('learningItemStatus')=='ORA_ACTIVE']
        if not candidates:
            output['communities'].append({'task':task,'status':'no_active_test_community'});continue
        candidates.sort(key=lambda r:(str(r.get('learningItemTitle','')),str(r.get('learningItemNumber',''))))
        selected=O.find(reads,{'number':str(candidates[0]['learningItemNumber'])})
        item=O.safe_link(O.returned_link(selected,'self'),reads.host)
        role_link=O.safe_link(O.returned_link(selected,'child','userAccess'),reads.host,item)
        roles=reads.pages(role_link)
        require(isinstance(roles,list) and all(isinstance(r,dict) for r in roles),'Invalid role collection.')
        require(W.binding(Path(project).resolve(),reads)==bound,'Project binding changed.')
        output['communities'].append({'task':task,'title':selected['learningItemTitle'],'number':selected['learningItemNumber'],
            'status':'selected','role_count':len(roles)})
    owner=people_owner.SharedPersonReads(O.R.REPO/'core/auth/fusionEnv.properties',first.host,first.environment)
    for name in names:
        try:
            result=people_owner.lookup(owner.get,{'kind':'full_name','value':name},{'origin':first.host,'environment':first.environment})
            person=result.get('person',{})
            output['people'].append({'requested_name':name,'status':result['status'],
                'display_name':person.get('DisplayName'),'person_number':person.get('PersonNumber')})
        except ValueError as exc:
            output['people'].append({'requested_name':name,'status':'blocked','reason':getattr(exc,'code','lookup_failed')})
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root',type=Path,required=True)
    parser.add_argument('--input-stdin',action='store_true',required=True)
    args=parser.parse_args()
    import sys
    try:
        require(args.project_root.resolve().is_relative_to(O.R.REPO/'project'),'Select a repository project.')
        request=json.load(sys.stdin);require(isinstance(request,dict) and set(request)=={'names'},'Supply names only.')
        result=inspect(args.project_root,request['names'])
        W.record_run(args.project_root.resolve(),'membership_selection','read_complete',[])
        print(json.dumps(result));return 0
    except (ValueError,OSError):
        print(json.dumps({'status':'blocked','message':'Read-only membership selection failed; no preview or mutation.'}));return 2

if __name__=='__main__':raise SystemExit(main())
