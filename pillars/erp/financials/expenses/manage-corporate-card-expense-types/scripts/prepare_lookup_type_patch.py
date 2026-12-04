"""Prepare fixed corporate-card labels for the existing Apps Common Lookups workflow.

Offline business validation only. Authentication, HTTP and explicit execution
approval belong to Core. This planner cannot authorize a write; the registered
Data Loader contract must be verified separately before execution.
"""
import argparse
import hashlib
from datetime import datetime, timezone
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from prepare_workbook_candidate import PARENT, captured_parent, digest
from assemble_lookup_evidence import links, collection
from workbook_intake import parse_workbook, preflight, require

ROUTE = 'core.fusion-api.apps-common.lookups -> core.data-loader'
LOADER_GAP = 'Registered Data Loader business object, item-key mapping and label-update contract have not been qualified.'
ITEM_PREFIX = '/fscmRestApi/resources/11.13.18.05/genericLookups/'


def validate_label_sources(evidence, parent, body):
    """Validate only EXM_CARD_EXPENSE_TYPE Meaning/Description and captured view."""
    captured=datetime.fromisoformat(evidence['captured_at'].replace('Z','+00:00'))
    require(captured.tzinfo is not None and 0 <= (datetime.now(timezone.utc)-captured).total_seconds() <= 300,
            'Label evidence must be no more than five minutes old')
    require(body and set(body)<={'Meaning','Description'}, 'Only supplied fixed-parent labels are allowed')
    sources={Path(s['path']).name:s for s in evidence['source_artifacts']}
    require(len(sources)==len(evidence['source_artifacts']), 'Ambiguous source capture names')
    def read(spec):
        path=Path(spec['path']);raw=path.read_bytes()
        require(len(raw)<=16*1024*1024 and hashlib.sha256(raw).hexdigest()==spec['sha256'], 'Captured label source changed or is too large')
        return json.loads(raw)
    require('describe.json' in sources, 'Current Describe capture required')
    metadata=read(sources['describe.json'])['Resources']['genericLookups']
    require(any(a.get('method')=='PATCH' for a in metadata['item']['actions']), 'Live service does not advertise item PATCH')
    attributes=metadata['attributes']
    for field,value in body.items():
        matches=[a for a in attributes if a.get('name')==field]
        require(len(matches)==1, 'Missing or ambiguous live label field')
        live=matches[0];limit=live.get('maxLength',live.get('precision'))
        require(live.get('type')=='string' and live.get('updatable') is True
                and live.get('allowChanges') not in ('never','inCreate'), 'Requested label is not live-updateable')
        require(not isinstance(limit,bool) and isinstance(limit,(str,int)) and str(limit).isdigit()
                and 0<int(limit)<=({'Meaning':80,'Description':240}[field]), 'Live label length contract differs')
        require(isinstance(value,str) and value.strip() and len(value)<=int(limit)
                and field in parent, 'Requested label is missing or invalid')
    view=str(parent['ViewApplicationId'])
    require(evidence.get('view_binding')==dict(finder='LookupTypeFinder;LookupType=EXM_CARD_EXPENSE_TYPE,ViewApplicationId='+view,
            view_application_id=view), 'Capture the explicitly selected lookup view before preparing labels')
    pages=sorted((int(name.removeprefix('view-parents-').removesuffix('.json')),spec)
                 for name,spec in sources.items() if re.fullmatch(r'view-parents-\d+\.json',name))
    require(pages and [i for i,_ in pages]==list(range(len(pages))), 'Missing view-bound parent pages')
    rows=collection([read(spec) for _,spec in pages],evidence['base_url'])
    require(len(rows)==1 and all(rows[0].get(k)==parent.get(k) for k in
            ('LookupType','ViewApplicationId','ModuleId','CustomizationLevel','Meaning','Description')),
            'View-bound snapshot differs from the selected parent')
    uris=lambda row:{l['href'] for l in links(row,evidence['base_url']) if l.get('rel') in ('self','canonical')}
    require(uris(rows[0])==uris(parent) and len(uris(parent))==1, 'View-bound item URI differs')
    uri=next(iter(uris(parent)));parsed=urlsplit(uri);key=parsed.path[len(ITEM_PREFIX):]
    require(parsed.path.startswith(ITEM_PREFIX) and not parsed.query and not parsed.fragment
            and re.fullmatch(r'(?:[A-Za-z0-9_.,~\-]|%[0-9A-Fa-f]{2})+',key)
            and key not in {'.','..'} and not any(x in key.lower() for x in ('%2f','%5c','%2e','%25')),
            'Use only the exact returned generic lookup item URI')
    return uri


def code_work(design,evidence):
    remaining,satisfied=[],[]
    for op in design['operations']:
        if op['entity']==PARENT:continue
        matches=[row for row in evidence['checks']['codes']['rows']
                 if all(str(row.get(k))==str(v) for k,v in op['targetKey'].items())]
        if op['action']=='update' and len(matches)==1 and all(str(matches[0].get(k,''))==str(v) for k,v in op['values'].items()):
            satisfied.append(op['id'])
        else:remaining.append(op)
    return remaining,satisfied


def verify_prepared(directory):
    directory=Path(directory);plan=json.loads((directory/'recovery-plan.json').read_text())
    for key in ('source_workbook','source_evidence'):
        require(digest(plan[key]['path'])==plan[key]['sha256'], 'Prepared source changed; prepare and review again')
    evidence=json.loads(Path(plan['source_evidence']['path']).read_text())
    design=preflight(parse_workbook(plan['source_workbook']['path']),evidence,plan['environment'])
    require(design['status']=='validated_design' and not design['blockers'], 'Prepared workbook preflight blocked')
    parent=captured_parent(evidence,evidence['base_url'])
    operations=[op for op in design['operations'] if op['entity']==PARENT]
    require(len(operations)==1, 'Prepared label operation differs')
    body={k:v for k,v in operations[0]['values'].items() if parent.get(k)!=v}
    uri=validate_label_sources(evidence,parent,body)
    remaining,satisfied=code_work(design,evidence)
    require(plan['method']=='PATCH' and plan['execution_route']==ROUTE and plan['resource_uri']==uri
            and plan['environment']==evidence['environment'] and plan['body']==body
            and plan['remaining_code_operations']==remaining and plan['verified_code_operations']==satisfied
            and plan['execution_approved'] is False and plan['operation_enabled'] is False
            and plan['blockers'] == [LOADER_GAP], 'Prepared plan changed; prepare and review again')
    require(digest(directory/'payload.json')==plan['payload_sha256']
            and json.loads((directory/'payload.json').read_text())==body, 'Prepared label payload changed')
    return dict(status='BLOCKED_LOADER_CONTRACT',execution_approved=False,
                operation_enabled=False, blockers=[LOADER_GAP],
                environment=plan['environment'],method='PATCH',resource_uri=uri,
                payload_sha256=plan['payload_sha256'],remaining_code_operations=len(remaining))


def prepare(workbook, evidence_path, project, output):
    project, output = Path(project).resolve(), Path(output)
    state=json.loads((project/'state/project-state.json').read_text())
    require(project.name!='_template' and state.get('project_id')==project.name, 'Initialized selected project required')
    require(not output.exists() and not output.is_symlink()
            and output.resolve().is_relative_to(project/'artifacts'), 'Patch preparation requires a new selected-project artifact directory')
    require(not any(p.is_symlink() for p in (output,*output.parents) if project in p.parents),
            'Linked artifact destinations are not allowed')
    evidence = json.loads(Path(evidence_path).read_text())
    intake = parse_workbook(workbook)
    design = preflight(intake,evidence,evidence['environment'])
    require(design['status']=='validated_design' and not design['blockers'], 'Workbook preflight blocked')
    parent = captured_parent(evidence,evidence['base_url'])
    parent_ops = [op for op in design['operations'] if op['entity']==PARENT]
    require(len(parent_ops)==1, 'Supply one fixed lookup-type label update')
    operation = parent_ops[0]
    require(operation['targetKey']=={'LookupType':parent['LookupType'],'ViewApplicationId':str(parent['ViewApplicationId'])},
            'Parent operation differs from verified identity')
    require(set(operation['values'])<= {'Meaning','Description'}, 'Only label updates are supported')
    item_links = [link for link in links(parent,evidence['base_url']) if link.get('rel') in ('self','canonical')]
    require(item_links and len({link['href'] for link in item_links})==1, 'Missing or ambiguous returned item URI')
    remaining,satisfied=code_work(design,evidence)
    body = {field:value for field,value in operation['values'].items() if parent.get(field)!=value}
    require(body, 'Requested parent labels already match; no PATCH required')
    uri=validate_label_sources(evidence,parent,body)
    output.mkdir(parents=True)
    (output/'requested-labels.json').write_text(json.dumps(body,indent=2)+'\n')
    (output/'payload.json').write_text(json.dumps(body,indent=2)+'\n')
    plan = dict(status='BLOCKED_LOADER_CONTRACT',project_root=str(project),
                named_operation='update_lookup_type_labels',operation_enabled=False,execution_route=ROUTE,
                environment=evidence['environment'],candidate_ready=False,
                method='PATCH',resource_uri=uri,body=body,remaining_code_operations=remaining,
                verified_code_operations=satisfied,execution_approved=False,
                blockers=[LOADER_GAP],payload_sha256=digest(output/'payload.json'),
                captured_at=evidence['captured_at'],created_at=datetime.now(timezone.utc).isoformat(),
                source_workbook=dict(path=str(Path(workbook).resolve()),sha256=digest(workbook)),
                source_evidence=dict(path=str(Path(evidence_path).resolve()),sha256=digest(evidence_path)),
                next_action='Resolve the Data Loader contract gap through Apps Common Lookups and core.data-loader; retain this reviewed label intent and all remaining code operations. Do not execute a direct REST write, fabricate a loader envelope, request write approval, or report completion while the contract is blocked.')
    (output/'recovery-plan.json').write_text(json.dumps(plan,indent=2)+'\n')
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify-prepared',type=Path)
    for name in ('workbook','lookup-evidence','project','output'):
        parser.add_argument('--'+name,type=Path)
    args = parser.parse_args()
    try:
        supplied=(args.workbook,args.lookup_evidence,args.project,args.output)
        if args.verify_prepared:
            require(not any(supplied), 'Select verify-prepared without preparation inputs')
            print(json.dumps(verify_prepared(args.verify_prepared)));return 2
        require(all(supplied), 'Preparation requires workbook, lookup-evidence, project and output')
        plan=prepare(args.workbook,args.lookup_evidence,args.project,args.output)
        print(json.dumps(dict(status=plan['status'],execution_approved=False,remaining_code_operations=len(plan['remaining_code_operations']))))
        return 2
    except (OSError,ValueError,KeyError,TypeError,AttributeError) as exc:
        print(json.dumps(dict(status='BLOCKED',message=str(exc))))
        return 2


if __name__=='__main__':raise SystemExit(main())
