"""Proposed task reference-refresh GET capturer. No business writes or retries."""
import argparse,contextlib,csv,hashlib,importlib,io,json,os,sys,zipfile
from datetime import datetime,timezone
from pathlib import Path
from urllib.parse import urlsplit,parse_qsl,unquote
from xml.etree import ElementTree as ET
import setup_source as source_api

TASK='EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES'
RESOURCE='/fscmRestApi/resources/11.13.18.05/languagesLOV'
PROVIDER='fscm-installed-language-finder-v1'
CONTRACT_SHA='e7eed7d7dba197a29b2ab0618cf70e843e90b8711967c606455c70c5927526fd'
REL='pillars/erp/financials/expenses/manage-corporate-card-expense-type-mapping-rules'
MODULES={'fusion_auth':'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py',
    'rest_client_common':'core/fusion-api/rest-api-client/scripts/rest_client_common.py',
    'project_artifact_paths':'core/project-mgmt/artifact-registry-manager/scripts/project_artifact_paths.py',
    'workbook_intake':REL+'/scripts/workbook_intake.py'}
FUNCTIONS={'fusion_auth':('read_properties','get_access_token'),'rest_client_common':('build_url','request_bytes'),
    'project_artifact_paths':('validate_artifact_path',),'workbook_intake':('read_package',)}
class CaptureError(ValueError):
    def __init__(self,kind,stage,message):super().__init__(message);self.kind=kind;self.stage=stage
def require(ok,message,kind='input_validation',stage='preflight'):
    if not ok:raise CaptureError(kind,stage,message)
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def canonical(value):return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def strict_json(raw):
    def pairs(items):
        result={}
        for key,value in items:
            require(key not in result,'Ambiguous JSON duplicate field refused','catalog_mismatch','json')
            result[key]=value
        return result
    def constant(_):raise CaptureError('catalog_mismatch','json','Nonfinite JSON constant refused')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def contract_path():return Path(__file__).resolve().parents[1]/'references/installed-language-source-contract.json'
def workflow_contract_path():return Path(__file__).resolve().parents[1]/'references/installed-language-workflow-contract.json'
def now():return datetime.now(timezone.utc)
def safe(path,exists=True):
    path=Path(path).absolute()
    require('..'not in path.parts and path.resolve()==path and not any(p.is_symlink()for p in(path,*path.parents)),'Source/output path is linked, traversing or noncanonical')
    if exists:require(path.is_file()and path.stat().st_nlink==1,'Required source file is missing or hard-linked')
    return path
def origin(url):
    parsed=urlsplit(url)
    require(parsed.scheme=='https'and bool(parsed.hostname)and not parsed.username and not parsed.password and not parsed.query and not parsed.fragment and parsed.path in('','/'),'Selected profile requires a credential-free HTTPS origin')
    port=parsed.port if parsed.port is not None else 443;require(1<=port<=65535,'Selected HTTPS origin port is invalid')
    return parsed.hostname,port
def load_modules(repo):
    repo = source_api.trusted_repository(repo)
    result={}
    for name,relative in MODULES.items():
        source=safe(repo/relative);require(source.is_relative_to(repo),'Core/task source escaped selected repository')
        loaded = sys.modules.get(name)
        require(loaded is None or getattr(loaded, '__file__', None) == str(source),
                'Core/task module was loaded from a different source')
        previous=sys.path[:];sys.path.insert(0,str(source.parent))
        try:module=importlib.import_module(name)
        finally:sys.path[:]=previous
        require(getattr(module,'__file__',None)and Path(module.__file__).resolve()==source
            and getattr(module,'__spec__',None)and Path(module.__spec__.origin).resolve()==source,'Core/task module belongs to another source')
        for field in FUNCTIONS[name]:
            fn=getattr(module,field,None);require(callable(fn)and getattr(fn,'__code__',None)and Path(fn.__code__.co_filename).resolve()==source,'Core/task callable provenance differs')
        result[name]=module
    return result
def preflight(repo,project,properties,environment,baseline,output,verify_only=False):
    repo=source_api.trusted_repository(repo);project=Path(project).absolute();output=safe(output,False);baseline=safe(baseline);properties=safe(properties)
    require(repo.resolve()==repo and repo.is_dir()and not any(p.is_symlink()for p in(repo,*repo.parents)),'Selected repository is linked or unavailable')
    require(project.parent==repo/'project'and not project.name.startswith('_'),'Select the exact initialized project in this repository')
    require(properties.is_relative_to(repo/'core/auth')and not properties.is_relative_to(project),'Use the selected core auth profile, never a project credential copy')
    modules=load_modules(repo)
    if not verify_only:modules['project_artifact_paths'].validate_artifact_path(output,project)
    else:require(output.is_dir()and output.is_relative_to(project/'artifacts'),'Verification source must be an existing same-project capture directory')
    state=safe(project/'state/project-state.json');require(state.stat().st_size<=1024*1024,'Project state is oversized');state_value=strict_json(state.read_text());require(state_value.get('project_id')==project.name and state_value.get('status')in modules['project_artifact_paths'].INITIALIZED_STATUSES,'Project state identity/status differs')
    require(baseline.is_relative_to(project/'exports')or baseline.is_relative_to(project/'artifacts'),'Current baseline must belong to this exact project')
    require(sha(contract_path())==CONTRACT_SHA,'Installed-language source contract changed')
    try:modules['workbook_intake'].read_package(baseline,environment)
    except Exception:raise CaptureError('input_validation','preflight','Exact completed task/environment baseline is required')from None
    adapter_path=safe(repo/REL/'e2e-adapter.json');adapter=strict_json(adapter_path.read_text())
    require(adapter.get('task',{}).get('code')==TASK and adapter['task'].get('csvSupported')is True,'Selected task CSV identity contract differs')
    with zipfile.ZipFile(baseline)as archive:
        package=adapter['package'];metadata=ET.fromstring(archive.read(package['metadataMember']))
        require(bool(metadata.findtext('.//ProcessRelease')),'Baseline release identity is missing')
        for entity in package['entities']:
            headers=next(csv.reader(io.StringIO(archive.read(entity['member']).decode('utf-8-sig'))))
            require(headers==entity['headers'],'Baseline CSV schema differs from the selected exact task contract')
    props=modules['fusion_auth'].read_properties(properties)
    require(all(isinstance(props.get(k),str)and bool(props[k].strip())for k in('environment','restBaseUrl','clientId','scope','redirectUrl')),'Selected core auth profile is incomplete')
    require(props.get('_rest_service','standard')=='standard'and not props.get('_rest_path_policy'),'Installed languages require the standard Fusion service, without an alternate path policy')
    require(props.get('environment')==environment,'Profile and selected environment differ');authority=origin(props.get('restBaseUrl',''))
    workflow_contract=safe(workflow_contract_path());require(strict_json(workflow_contract.read_text()).get('schemaVersion')=='card-mapping-installed-language-workflow-contract-v5','Workflow contract identity differs')
    helper=safe(Path(source_api.__file__));require(helper==Path(__file__).resolve().with_name('setup_source.py'),'Setup source helper belongs to another task source')
    tracked={str(p):sha(p)for p in[baseline,properties,state,adapter_path,contract_path(),workflow_contract,helper,source_api.contract_path(),Path(__file__).resolve(),*(repo/p for p in MODULES.values())]}
    context={'repo':repo,'project':project,'output':output,'baseline':baseline,'properties':properties,'environment':environment,
        'modules':modules,'props':props,'authority':authority,'tracked':tracked,'baseTracked':dict(tracked)}
    return context
def unchanged(ctx):
    require(all(safe(Path(p))and sha(p)==digest for p,digest in ctx['tracked'].items()),'Source, project state, core module, profile or baseline changed during capture',stage='source_integrity')
    # Recheck cached module identity as well as file bytes.
    require(all(load_modules(ctx['repo'])[n]is m for n,m in ctx['modules'].items()),'Selected module identity changed')
def plan(ctx):
    return {'status':'DRY_RUN_NO_AUTH_NO_NETWORK_NO_WRITES','taskCode':TASK,'environment':ctx['environment'],'projectId':ctx['project'].name,
        'providerId':PROVIDER,'operation':'GET','resourcePath':RESOURCE,'query':{'finder':'InstalledLanguageFinder','onlyData':'true','limit':'25','offset':'0'},
        'workflowPreflightSchema':'card-mapping-installed-language-refresh-preflight-v5','readPrivilegeAssessment':'authorized_probe','capabilityProbeExtraRequests':0,
        'baselineRole':'retained-setup-source','setupFreshness':'not-attested','dependentUse':'reference-membership-only',
        'baselineSha256':sha(ctx['baseline']),'profileSha256':sha(ctx['properties']),'sourceContractSha256':CONTRACT_SHA,
        'sourceHashes':{k:v for k,v in ctx['tracked'].items()},'output':str(ctx['output']),'networkCalls':0,'authCalls':0,'writes':0}
def workflow_preflight(ctx,path):
    path=safe(path);require(path.is_relative_to(ctx['project']/'artifacts'),'Workflow preflight must be a same-project artifact')
    workflow_hash=sha(path)
    value=strict_json(path.read_text());require(isinstance(value,dict),'Workflow preflight must be an object');expected={'schemaVersion':'card-mapping-installed-language-refresh-preflight-v5','taskCode':TASK,
        'environment':ctx['environment'],'projectId':ctx['project'].name,'operation':'GET','resourcePath':RESOURCE,
        'providerId':PROVIDER,'baselineRole':'retained-setup-source','setupFreshness':'not-attested','dependentUse':'reference-membership-only','baselineSha256':sha(ctx['baseline']),'profileSha256':sha(ctx['properties']),
        'sourceContractSha256':CONTRACT_SHA,'resolverSha256':sha(Path(__file__)),'output':str(ctx['output'])}
    require(all(value.get(k)==v for k,v in expected.items()),'Workflow selection/source identity does not match this capture')
    require(value.get('coreAuthSelected')is True and value.get('readPrivilegeAssessment')=='authorized_probe'and value.get('sourceAndRouteReviewed')is True,'Declared core auth, reviewed route and authorized read-only capability probe are incomplete')
    source_ref=value.get('setupSourceReceipt');require(isinstance(source_ref,dict)and set(source_ref)=={'path','sha256'},'Setup source receipt must be bound')
    relative=source_ref['path'];require(isinstance(relative,str)and not Path(relative).is_absolute()and '..'not in Path(relative).parts,'Setup receipt path must be project-relative and nontraversing')
    source_path=safe(ctx['project']/relative);require(source_path.is_relative_to(ctx['project']/'artifacts')and sha(source_path)==source_ref['sha256'],'Setup receipt path/hash differs')
    try:
        proof=source_api.verify_setup_source(repo=ctx['repo'],project=ctx['project'],properties=ctx['properties'],environment=ctx['environment'],baseline=ctx['baseline'],receipt=source_path)
        require('originalSetupCaptureTime'not in value and value.get('setupSourceTime')==proof['sourceTime'],'Selected source time differs from verified observation')
        require(value.get('sourceUse')in('retained-reference-only','actual-preparation'),'Explicit source use required')
        policy=source_api.require_source_use(proof,use=value['sourceUse'],capture_started_at=ctx.get('_capture_start',now().isoformat()))
    except source_api.SourceError:raise CaptureError('input_validation','setup_source','Setup source/provenance/use policy failed; values suppressed')from None
    require(value.get('sourceHashes')==ctx['baseTracked'],'Workflow preflight source fingerprints differ')
    try:stamp=datetime.fromisoformat(value['recordedAt'].replace('Z','+00:00'))
    except(KeyError,TypeError,ValueError,AttributeError):raise CaptureError('input_validation','preflight','Workflow preflight timestamp is missing or invalid')from None
    require(stamp.tzinfo is not None and 0<=(now()-stamp).total_seconds()<=86400,'Workflow preflight timestamp is stale or invalid')
    require(all(p not in ctx['tracked']or ctx['tracked'][p]==h for p,h in proof['sourceFingerprints'].items()),
        'Shared source verification conflicts with original capture fingerprints','input_validation','source_integrity')
    ctx['tracked'][str(path)]=workflow_hash
    ctx['tracked'].update(proof['sourceFingerprints']);ctx['tracked'][str(source_path)]=source_ref['sha256'];ctx['setupSourceProof']=proof
    ctx['setupSource']={'role':'retained-setup-source','setupFreshness':'not-attested','dependentUse':'reference-membership-only','baselineSha256':sha(ctx['baseline']),
        'sourceTime':proof['sourceTime'],'sourceReceipt':dict(source_ref),'receiptKind':proof['receiptKind'],'originBinding':proof['originBinding'],'sourceUse':policy['sourceUse'],
        'sourceVerifierSha256':proof['helperScriptSha256'],'sourceContractSha256':proof['sourceContractSha256'],'sourceProofSha256':hashlib.sha256(canonical(proof)).hexdigest()}
    unchanged(ctx)
def reject_secrets(value):
    if isinstance(value,dict):
        sensitive={'token','accesstoken','refreshtoken','idtoken','sessiontoken','authtoken','authorization','proxyauthorization','cookie','setcookie','apikey','xapikey','clientsecret','password','passwd','secret'}
        def normalized_key(key):
            decoded=str(key)
            for _ in range(16):
                expanded=unquote(decoded)
                if expanded==decoded:break
                decoded=expanded
            else:require(False,'Excessively encoded response field refused','catalog_mismatch','response')
            return ''.join(c for c in decoded.casefold()if c.isalnum())
        require(not any(normalized_key(k)in sensitive for k in value),'Secret-bearing response refused before persistence','catalog_mismatch','response')
        for key,item in value.items():reject_secrets(key);reject_secrets(item)
    elif isinstance(value,list):
        for item in value:reject_secrets(item)
    elif isinstance(value,str):
        decoded=value
        for _ in range(16):
            expanded=unquote(decoded)
            if expanded==decoded:break
            decoded=expanded
        else:require(False,'Excessively encoded response value refused before persistence','catalog_mismatch','response')
        # Fixed onlyData language values require no URLs. Reject all HTTP URI-like
        # strings, including embedded, case/percent encoded query/fragment forms.
        require('http:'not in decoded.casefold()and'https:'not in decoded.casefold(),'URI-bearing response value refused before persistence','catalog_mismatch','response')
def collection_links(value,authority,offset,item_count,more):
    """Validate inert collection metadata only; never follow or trust pagination URLs."""
    if 'links'not in value:return
    links=value['links'];require(isinstance(links,list)and len(links)<=16,'Unexpected collection link shape','catalog_mismatch','response')
    for link in links:
        require(isinstance(link,dict)and set(link)=={'href','rel','kind','name'}and all(isinstance(v,str)for v in link.values()),'Unexpected collection link fields/types','catalog_mismatch','response')
        href=link['href'];relation=link['rel'];require(authority is not None and relation in('self','canonical','first','next')and link['kind']=='collection'and link['name']=='languagesLOV','Unqualified collection link metadata','catalog_mismatch','response')
        require(href and href==href.strip()and not any(ord(c)<33 or ord(c)==127 for c in href)and'#'not in href and'\\'not in href,'Unsafe collection link syntax','catalog_mismatch','response')
        try:
            parsed=urlsplit(href);port=parsed.port if parsed.port is not None else 443;query=parse_qsl(parsed.query,keep_blank_values=True,strict_parsing=True)
        except ValueError:raise CaptureError('catalog_mismatch','response','Malformed collection link refused')from None
        require(parsed.scheme=='https'and not parsed.username and not parsed.password and(parsed.hostname,port)==authority and parsed.path==RESOURCE
            and not parsed.fragment,'Collection link origin/resource differs','catalog_mismatch','response')
        if not query:
            require(relation in('self','canonical'),'Pagination link must carry exact fixed query','catalog_mismatch','response')
        else:
            expected_offset=offset if relation in('self','canonical')else 0 if relation=='first'else offset+item_count
            require(len(query)==4 and dict(query)=={'finder':'InstalledLanguageFinder','onlyData':'true','limit':'25','offset':str(expected_offset)}
                and(relation!='next'or more),'Collection link query is outside fixed capture scope','catalog_mismatch','response')
        reject_secrets({k:v for k,v in link.items()if k!='href'})
def decode_page(raw,offset,seen,authority=None):
    require(isinstance(raw,bytes)and len(raw)<=10_000_000,'Response is not bounded raw bytes','catalog_mismatch','response')
    try:value=strict_json(raw)
    except(ValueError,UnicodeError):raise CaptureError('catalog_mismatch','response','Response is not valid JSON')from None
    require(isinstance(value,dict)and isinstance(value.get('items'),list)and type(value.get('hasMore'))is bool,'Language page requires items and a literal boolean hasMore','catalog_mismatch','pagination')
    items=value['items'];more=value['hasMore'];require(len(items)<=25 and(not more or bool(items)),'Language page is oversized or nonprogressing','catalog_mismatch','pagination')
    collection_links(value,authority,offset,len(items),more)
    reject_secrets({k:v for k,v in value.items()if k!='links'})
    for key,expected in(('offset',offset),('count',len(items)),('limit',25)):
        if key in value:require(type(value[key])is int and value[key]==expected,'Language page offset/count/limit contradicts request','catalog_mismatch','pagination')
    normalized=[]
    for row in items:
        require(isinstance(row,dict)and isinstance(row.get('LanguageCode'),str)and bool(row['LanguageCode'])and row.get('InstalledFlag')in('I','B'),'Language identity or I/B membership is missing','catalog_mismatch','normalization')
        code=row['LanguageCode'];require(code not in seen,'Duplicate language across pages','catalog_mismatch','normalization');seen.add(code)
        item={key:row[key]for key in('LanguageCode','InstalledFlag')}
        for key in('Description','LanguageTag','ActivationStatus'):
            if key in row:
                require(row[key]is None or isinstance(row[key],str),'Language descriptive field type differs','catalog_mismatch','normalization');item[key]=row[key]
        normalized.append(item)
    return normalized,more
class CoreTransport:
    def __init__(self,ctx):self.ctx=ctx;self.token=None
    def start(self):
        unchanged(self.ctx)
        try:
            # Core owns any auth cache/renewal/callback. Never retain its console.
            with contextlib.redirect_stdout(io.StringIO()),contextlib.redirect_stderr(io.StringIO()):
                self.token=self.ctx['modules']['fusion_auth'].get_access_token(self.ctx['props'],token_cache='auto',open_browser=False)
        except Exception:raise CaptureError('auth_authz','core_auth','Core authentication prerequisite failed; use the selected core auth handoff separately')from None
    def get(self,path,query):
        unchanged(self.ctx);client=self.ctx['modules']['rest_client_common'];url=client.build_url(self.ctx['props'],path,query);parsed=urlsplit(url)
        require(parsed.scheme=='https'and not parsed.username and not parsed.password and not parsed.fragment and(parsed.hostname,parsed.port if parsed.port is not None else 443)==self.ctx['authority']and parsed.path==RESOURCE
            and len(parse_qsl(parsed.query))==4 and dict(parse_qsl(parsed.query))==query,'Core GET URL differs from fixed selected resource/query')
        try:raw,_,status=client.request_bytes(self.ctx['props'],url,method='GET',access_token=self.token,headers={},json_body=None,timeout=60)
        except Exception as exc:
            status=getattr(exc,'status_code',None)
            raise CaptureError('auth_authz'if status in(401,403)else'fusion_api'if status else'transport_environment','get','Selected language GET failed; no retry performed')from None
        require(status==200,'Selected language GET returned a non-success status','auth_authz'if status in(401,403)else'fusion_api','get')
        return raw
def persist(path,raw):
    from artifact_publication import publish_files

    try:
        publish_files({safe(path, False): raw})
    except OSError:raise CaptureError('artifact_persistence','persistence','Exclusive artifact write failed')from None
def capture(ctx,workflow_receipt,request=None):
    ctx['_capture_start']=now().isoformat();unchanged(ctx);workflow_preflight(ctx,workflow_receipt)
    ctx['modules']['project_artifact_paths'].validate_artifact_path(ctx['output'],ctx['project'])
    try:source_api.reserve_directory(ctx['output'])
    except OSError:raise CaptureError('artifact_persistence','persistence','Exclusive capture directory creation failed')from None
    pages=[];languages=[];seen=set();offset=0;started=ctx['_capture_start'];transport='injected_request'if request is not None else'core_standard_rest';probe=None
    try:
        if request is None:
            core=CoreTransport(ctx);core.start();request=core.get
        while True:
            unchanged(ctx);query={'finder':'InstalledLanguageFinder','onlyData':'true','limit':'25','offset':str(offset)}
            try:raw=request(RESOURCE,dict(query))
            except CaptureError:raise
            except Exception:raise CaptureError('transport_environment','get','Language GET transport failed; no retry performed')from None
            rows,more=decode_page(raw,offset,seen,ctx['authority']);require(len(seen)<=100000,'Language collection exceeds source contract limit','catalog_mismatch','pagination')
            unchanged(ctx);page_path=ctx['output']/f'page-{len(pages):04d}.json';persist(page_path,raw)
            pages.append({'offset':offset,'itemCount':len(rows),'hasMore':more,'responseArtifact':{'path':page_path.relative_to(ctx['project']).as_posix(),'sha256':sha(page_path)}})
            if probe is None:
                probe={'schemaVersion':'card-mapping-installed-language-read-probe-v1','operation':'GET','resourcePath':RESOURCE,
                    'query':dict(query),'recordedAt':now().isoformat(),'httpStatus':200 if transport=='core_standard_rest'else None,
                    'serverReadCapabilityObserved':transport=='core_standard_rest','shapeValidated':True,
                    'sourceReceipt':dict(pages[0]['responseArtifact']),'authority':'server_response'if transport=='core_standard_rest'else'synthetic_injection_not_environment_evidence'}
            languages.extend(rows)
            if not more:break
            offset+=len(rows)
        require(bool(languages),'Installed-language population is empty','catalog_mismatch','normalization');unchanged(ctx)
        languages.sort(key=lambda row:row['LanguageCode'])
        snapshot={'schemaVersion':'card-mapping-installed-languages-v1','taskCode':TASK,'environment':ctx['environment'],
            'baselineSha256':sha(ctx['baseline']),'sourceContractSha256':CONTRACT_SHA,'capturedAt':now().isoformat(),'providerId':PROVIDER,'complete':True,
            'languages':languages,'inventorySha256':hashlib.sha256(canonical(languages)).hexdigest(),'pages':pages}
        for page in pages:require(sha(safe(ctx['project']/page['responseArtifact']['path']))==page['responseArtifact']['sha256'],'Raw page changed before completion',stage='source_integrity')
        snapshot_bytes=json.dumps(snapshot,indent=2,ensure_ascii=False).encode()+b'\n'
        result={'status':'complete','stage':'reference_refresh','taskCode':TASK,'environment':ctx['environment'],'captureStartedAt':started,'completedAt':now().isoformat(),
            'transport':transport,'requestCalls':len(pages),'snapshot':{'path':(ctx['output']/'snapshot.json').relative_to(ctx['project']).as_posix(),'sha256':hashlib.sha256(snapshot_bytes).hexdigest()},
            'workflowPreflight':{'path':Path(workflow_receipt).relative_to(ctx['project']).as_posix(),'sha256':sha(workflow_receipt)},
            'sourceHashes':ctx['tracked'],'languageCount':len(languages),'pageCount':len(pages),'sourceContractSha256':CONTRACT_SHA,'businessMutations':0,'readCapabilityProbe':probe,'setupSource':ctx['setupSource'],
            'authority':'Reference capture only, not Create compiler or upload qualification.'}
        persist(ctx['output']/'capture-result.json',json.dumps(result,indent=2).encode()+b'\n')
        unchanged(ctx)
        for page in pages:require(sha(safe(ctx['project']/page['responseArtifact']['path']))==page['responseArtifact']['sha256'],'Raw page changed before snapshot commit',stage='source_integrity')
        persist(ctx['output']/'snapshot.json',snapshot_bytes)
        return result
    except Exception as error:
        exc=error if isinstance(error,CaptureError)else CaptureError('artifact_persistence'if isinstance(error,OSError)else'catalog_mismatch','capture','Capture failed its source/response/persistence contract; no retry performed')
        diagnostic={'status':'failed','stage':exc.stage,'failureClass':exc.kind,'message':str(exc),'completeSnapshot':False,'validatedPagesRetained':len(pages),'automaticRetry':False}
        try:persist(ctx['output']/'capture-failure.json',json.dumps(diagnostic,indent=2).encode()+b'\n')
        except Exception:pass
        raise exc from None
def verify_capture(ctx):
    """Recompute raw-byte/page/normalization integrity; no auth or GET."""
    unchanged(ctx);output=ctx['output'];require(not(output/'capture-failure.json').exists(),'Failed/partial capture cannot be verified',stage='verification')
    result_path=safe(output/'capture-result.json');snapshot_path=safe(output/'snapshot.json')
    result=strict_json(result_path.read_text());snapshot=strict_json(snapshot_path.read_text())
    require(result.get('status')=='complete'and result.get('transport')in('core_standard_rest','injected_request'),'Capture receipt is invalid',stage='verification')
    expected={'schemaVersion':'card-mapping-installed-languages-v1','taskCode':TASK,'environment':ctx['environment'],
        'baselineSha256':sha(ctx['baseline']),'sourceContractSha256':CONTRACT_SHA,'providerId':PROVIDER,'complete':True}
    require(all(snapshot.get(k)==v for k,v in expected.items())and snapshot.get('complete')is True,'Snapshot source identity/completion differs',stage='verification')
    stamp=datetime.fromisoformat(snapshot['capturedAt'].replace('Z','+00:00'));require(stamp.tzinfo is not None and 0<=(now()-stamp).total_seconds()<=86400,'Snapshot is stale/future or lacks timezone',stage='verification')
    require(result.get('snapshot')=={'path':snapshot_path.relative_to(ctx['project']).as_posix(),'sha256':sha(snapshot_path)},'Snapshot receipt/hash differs',stage='verification')
    workflow=result.get('workflowPreflight');require(isinstance(workflow,dict)and set(workflow)=={'path','sha256'},'Workflow receipt binding is missing',stage='verification')
    workflow_path=ctx['project']/workflow['path'];require(not Path(workflow['path']).is_absolute()and '..'not in Path(workflow['path']).parts and sha(safe(workflow_path))==workflow['sha256'],'Workflow artifact path/hash differs',stage='verification')
    ctx['_capture_start']=result['captureStartedAt'];workflow_preflight(ctx,workflow_path);require(result.get('sourceHashes')==ctx['tracked'],'Capture source fingerprints changed',stage='verification')
    require(result.get('setupSource')==ctx['setupSource'],'Retained setup source/freshness disclosure changed',stage='verification')
    pages=snapshot.get('pages');require(isinstance(pages,list)and bool(pages),'Complete page receipts are missing',stage='verification')
    seen=set();languages=[];offset=0;raw_hashes={};expected_files={'snapshot.json','capture-result.json'}
    for index,page in enumerate(pages):
        require(isinstance(page,dict)and set(page)=={'offset','itemCount','hasMore','responseArtifact'}and type(page['offset'])is int and type(page['itemCount'])is int and type(page['hasMore'])is bool,'Page receipt shape/type differs',stage='verification')
        path=output/f'page-{index:04d}.json';expected_files.add(path.name);path=safe(path);raw=path.read_bytes();raw_hashes[str(path)]=sha(path)
        rows,more=decode_page(raw,offset,seen,ctx['authority'])
        require(page=={'offset':offset,'itemCount':len(rows),'hasMore':more,'responseArtifact':{'path':path.relative_to(ctx['project']).as_posix(),'sha256':sha(path)}},'Page receipt/raw bytes differ',stage='verification')
        require(more==(index<len(pages)-1),'Page completion sequence differs',stage='verification');languages.extend(rows);offset+=len(rows)
    languages.sort(key=lambda row:row['LanguageCode'])
    require(languages and len(languages)<=100000 and snapshot.get('languages')==languages and snapshot.get('inventorySha256')==hashlib.sha256(canonical(languages)).hexdigest(),'Snapshot normalization/inventory digest differs',stage='verification')
    require(set(p.name for p in output.iterdir())==expected_files,'Capture contains unexpected files or failure evidence',stage='verification')
    require(all(type(result.get(key))is int for key in('pageCount','languageCount','requestCalls'))and result.get('pageCount')==len(pages)and result.get('languageCount')==len(languages)and result.get('requestCalls')==len(pages),'Capture counts differ',stage='verification')
    probe=result.get('readCapabilityProbe');server=result['transport']=='core_standard_rest'
    require(isinstance(probe,dict)and set(probe)=={'schemaVersion','operation','resourcePath','query','recordedAt','httpStatus','serverReadCapabilityObserved','shapeValidated','sourceReceipt','authority'},'Read capability probe receipt is missing or malformed',stage='verification')
    require(probe['schemaVersion']=='card-mapping-installed-language-read-probe-v1'and probe['operation']=='GET'and probe['resourcePath']==RESOURCE
        and probe['query']=={'finder':'InstalledLanguageFinder','onlyData':'true','limit':'25','offset':'0'}
        and probe['httpStatus']==(200 if server else None)and probe['serverReadCapabilityObserved']is server and probe['shapeValidated']is True
        and probe['sourceReceipt']==pages[0]['responseArtifact']and probe['authority']==('server_response'if server else'synthetic_injection_not_environment_evidence'),'Read probe identity/first raw page/transport differs',stage='verification')
    start=datetime.fromisoformat(result['captureStartedAt']);observed=datetime.fromisoformat(probe['recordedAt']);end=datetime.fromisoformat(result['completedAt'])
    require(all(t.tzinfo is not None for t in(start,observed,end))and start<=observed<=stamp<=end,'Probe/capture timestamp sequence differs',stage='verification')
    unchanged(ctx);require(all(sha(path)==digest for path,digest in raw_hashes.items()),'Raw evidence changed during verification',stage='verification')
    return {'schemaVersion':'card-mapping-installed-language-capture-proof-v1','status':'verified_capture_integrity','taskCode':TASK,'environment':ctx['environment'],
        'baselineSha256':sha(ctx['baseline']),'baselineRole':ctx['setupSource']['role'],'setupFreshness':ctx['setupSource']['setupFreshness'],
        'sourceReceipt':ctx['setupSource']['sourceReceipt'],'sourceUse':ctx['setupSource']['sourceUse'],'setupSourceProofSha256':ctx['setupSource']['sourceProofSha256'],
        'providerId':PROVIDER,'sourceContractSha256':CONTRACT_SHA,'workflowContractSha256':sha(workflow_contract_path()),
        'captureDirectory':str(output),'snapshotPath':str(snapshot_path),'snapshotSha256':sha(snapshot_path),'captureResultSha256':sha(result_path),
        'rawPageReceiptsSha256':hashlib.sha256(canonical(pages)).hexdigest(),'workflowPreflightSha256':sha(workflow_path),'verifierScriptSha256':sha(Path(__file__)),
        'serverReadCapabilityObserved':probe['serverReadCapabilityObserved'],'inventorySha256':snapshot['inventorySha256'],'languages':len(languages),
        'pages':len(pages),'transport':result['transport'],'authCalls':0,'networkCalls':0,'writes':0,'authority':'Capture integrity only; operational paths are private. Injected transport is not environment access evidence, and no fresh setup, Create or upload qualification follows.'}
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for key in('repo','project','properties','baseline','output'):parser.add_argument('--'+key,type=Path,required=True)
    parser.add_argument('--environment',required=True);parser.add_argument('--workflow-preflight',type=Path)
    modes=parser.add_mutually_exclusive_group();modes.add_argument('--dry-run',action='store_true');modes.add_argument('--execute-read-only',action='store_true');modes.add_argument('--verify-capture',action='store_true')
    args=parser.parse_args()
    try:
        ctx=preflight(args.repo,args.project,args.properties,args.environment,args.baseline,args.output,args.verify_capture)
        if args.verify_capture:result=verify_capture(ctx)
        elif not args.execute_read_only:result=plan(ctx)
        else:
            require(args.workflow_preflight is not None,'Explicit selected workflow preflight is required')
            result=capture(ctx,args.workflow_preflight)
        print(json.dumps(result));return 0
    except CaptureError as exc:print(json.dumps({'status':'blocked','stage':exc.stage,'failureClass':exc.kind,'message':str(exc),'automaticRetry':False}));return 2
    except Exception:print(json.dumps({'status':'blocked','stage':'preflight','failureClass':'input_validation','message':'Resolver input/source/persistence contract is invalid; no fallback performed'}));return 2
if __name__=='__main__':raise SystemExit(main())
