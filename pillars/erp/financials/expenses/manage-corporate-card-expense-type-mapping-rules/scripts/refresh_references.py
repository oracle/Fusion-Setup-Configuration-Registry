"""Capture complete mapping-rule lookup options through the core GET client.

Invoke only at the task workflow's declared reference-refresh step.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlsplit
from artifact_publication import publish_json
from workbook_intake import (TASK, TARGET, description_languages, read_package, sha,
                             workspace_path, workspace_project)
from scoped_lookup_read import SCOPED_SCHEMA, capture_scoped, token
from setup_source import trusted_repository

API='/fscmRestApi/resources/11.13.18.05/standardLookups'


def capture(repo, properties, environment, baseline, request=None, *, source_lookup_type=None, origin=None):
    if request is None:
        repo = trusted_repository(repo)
    if source_lookup_type is not None and (not token(source_lookup_type) or len(source_lookup_type) > 30):
        raise ValueError('Select one exact source lookup type')
    baseline_rows=read_package(baseline,environment)
    baseline_hash=sha(baseline)
    profile_hash=sha(properties)
    if request is None:
        modules=[]
        for name,relative in [('fusion_auth','core/auth/fusion-oauth-authentication/scripts/fusion_auth.py'),('rest_client_common','core/fusion-api/rest-api-client/scripts/rest_client_common.py')]:
            source = repo / relative
            if source.resolve() != source or not source.is_file():
                raise ValueError('Core provider escaped the selected repository')
            loaded = sys.modules.get(name)
            if loaded is not None and getattr(loaded, '__file__', None) != str(source):
                raise ValueError('Core provider was loaded from a different source')
            previous=sys.path[:]
            sys.path.insert(0,str(source.parent))
            try: module=importlib.import_module(name)
            finally: sys.path[:]=previous
            if Path(module.__file__).resolve()!=source:
                raise ValueError('Core provider belongs to another repository')
            modules.append(module)
        auth,client=modules
        props=auth.read_properties(properties)
        if props.get('environment')!=environment:
            raise ValueError('Configured and requested environment differ')
        configured_origin=urlsplit(props.get('restBaseUrl',''))
        if configured_origin.scheme!='https' or not configured_origin.hostname or configured_origin.username or configured_origin.password or configured_origin.query or configured_origin.fragment or configured_origin.path not in ('','/'):
            raise ValueError('A credential-free Fusion HTTPS origin is required')
        origin=configured_origin.geturl()
        access_token=auth.get_access_token(props,token_cache='auto',open_browser=False)
        def request(path,query):
            if sha(properties)!=profile_hash:
                raise ValueError('Selected environment profile changed during lookup capture')
            url=client.build_url(props,path,query)
            content,_,status=client.request_bytes(props,url,method='GET',access_token=access_token,headers={},json_body=None,timeout=60)
            if status!=200 or sha(properties)!=profile_hash:
                raise ValueError('Lookup GET failed or environment changed')
            return json.loads(content)
    if source_lookup_type is not None:
        if not origin:
            raise ValueError('Scoped capture requires the configured Fusion origin')
        scoped = capture_scoped(request, origin, source_lookup_type)
        if sha(baseline) != baseline_hash:
            raise ValueError('Baseline changed during reference capture')
        result = {'schemaVersion': SCOPED_SCHEMA, 'taskCode': TASK,
                  'environment': environment, 'baselineSha256': baseline_hash,
                  'capturedAt': datetime.now(timezone.utc).isoformat(), 'complete': True,
                  'ruleLanguages': [row for row in description_languages(baseline_rows)
                                    if row['SourceLookupType'] == source_lookup_type],
                  **scoped}
        from workbook_intake import references
        references(result, environment, baseline_hash)
        return result
    def pages(path,query):
        result=[]
        offset=0
        while True:
            page=request(path,{**query,'onlyData':'true','limit':'500','offset':str(offset)})
            if not isinstance(page,dict) or not isinstance(page.get('items'),list) or type(page.get('hasMore')) is not bool:
                raise ValueError('Lookup response contract mismatch')
            if page.get('offset',offset)!=offset or (page['hasMore'] and not page['items']):
                raise ValueError('Nonprogressing or inconsistent lookup pagination')
            result.extend(page['items'])
            if not page['hasMore']: return result
            offset+=len(page['items'])
            if offset>100_000: raise ValueError('Lookup pagination exceeds supported limit')
    target=pages(API,{'q':"LookupType='"+TARGET+"'"})
    if len(target)!=1 or not target[0].get('ModuleId'):
        raise ValueError('Missing or ambiguous Expenses lookup owner')
    module=target[0]['ModuleId']
    if not isinstance(module,str) or not module.isalnum():
        raise ValueError('Invalid lookup module identity')
    types=pages(API,{'q':"ModuleId='"+module+"'"})
    if any(r.get('ModuleId')!=module for r in types):
        raise ValueError('Lookup response includes a different owner')
    codes={}
    names=[]
    for row in types:
        name=row.get('LookupType')
        if not isinstance(name,str) or not name or name in names:
            raise ValueError('Missing or ambiguous lookup type identity')
        names.append(name)
    def collect(name):
        rows=pages(API+'/'+quote(name,safe='')+'/child/lookupCodes',{})
        fields=('LookupCode','Meaning','EnabledFlag','StartDateActive','EndDateActive')
        return name,[{k:r[k] for k in fields} for r in rows]
    with ThreadPoolExecutor(max_workers=4) as pool:
        codes=dict(pool.map(collect,names))
    result={'schemaVersion':'card-mapping-references-v1','taskCode':TASK,'environment':environment,'baselineSha256':sha(baseline),'capturedAt':datetime.now(timezone.utc).isoformat(),'complete':True,'types':[{k:r[k] for k in ('LookupType','Meaning')} for r in types],'codes':codes}
    from workbook_intake import references
    if sha(baseline)!=baseline_hash:
        raise ValueError('Baseline changed during reference capture')
    result['ruleLanguages']=description_languages(baseline_rows)
    references(result,environment,sha(baseline))
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--repo',type=Path,required=True)
    p.add_argument('--properties',type=Path,required=True)
    p.add_argument('--environment',required=True)
    p.add_argument('--baseline',type=Path,required=True)
    p.add_argument('--output',type=Path,required=True)
    p.add_argument('--source-lookup-type', help='One exact Expenses source lookup type')
    p.add_argument('--dry-run',action='store_true')
    a=p.parse_args()
    trusted_repository(a.repo)
    if a.source_lookup_type is not None and (not token(a.source_lookup_type) or len(a.source_lookup_type) > 30):
        p.error('Select one exact source lookup type')
    # Validate persistence before any network or authentication operation.
    project = workspace_project(a.output)
    if project.parent != a.repo.absolute() / 'project':
        raise ValueError('Select an initialized project from this repository')
    output = workspace_path(a.output, project, ('artifacts',))
    baseline = workspace_path(a.baseline, project, ('exports', 'artifacts'), existing=True)
    read_package(baseline, a.environment)
    if a.dry_run:
        print('Plan: verify one Expenses source type, all of its codes and the card type finders.'
              if a.source_lookup_type else
              'Plan: GET Expenses lookup owner, paginate all owned types and their codes.')
        return
    result=capture(a.repo,a.properties,a.environment,baseline,source_lookup_type=a.source_lookup_type)
    workspace_project(output)
    publish_json(workspace_path(output, project, ('artifacts',)), result)
    print(json.dumps({'status':'complete','types':len(result['types']),'codes':sum(len(v) for v in result['codes'].values())}))


if __name__=='__main__': main()
