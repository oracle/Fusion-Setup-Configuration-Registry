"""Native CAP file qualification through the existing shared GET provider.

No HTTP/auth implementation. Private identity results must not enter project logs.
"""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[3] / 'learning-management-common/scripts'))
import learning_security

from urllib.parse import quote
import cap_direct_person as P
import cap_read
import cap_native_file as N


def binding(project_root, read):
    # Validate current project eligibility without binding approvals to unrelated
    # run-report pointers or timestamps in the mutable project-state file.
    project, _ = P.base.project_context(project_root, read)
    guard = P.common._shared_module('cap_native_runbook_guard', 'core/runbook/scripts/runbook_guard.py')
    current = guard.require_project_runbook(project)
    P.require(current['serverUrl'] == guard.server_identity(read['host']), 'Project Run Book target mismatch')
    return project, P.base.digest({'project': str(project), 'environment': read['environment'], 'runbook': current})


def resolve_people(request, person_ids, *, get=None):
    """Project numbers/emails for selected canonical people, never search by email."""
    P.require(isinstance(person_ids, list) and 1 <= len(person_ids) <= 50
              and all(isinstance(v, str) for v in person_ids)
              and len(set(person_ids)) == len(person_ids), 'Select 1..50 unique canonical person IDs')
    for value in person_ids:
        P.identifier(value)
    seed = {**request, 'person': {'kind': 'person_id', 'value': person_ids[0]}}
    read = P.ready(seed)
    fetch = P.bounded_get(read, get)
    description = cap_read.resource_description(fetch(P.PEOPLE + '/describe', {}), 'workersLov')
    fields = ('PersonId', 'PersonNumber', 'DisplayName', 'WorkEmailAddress')
    attrs = description.get('attributes', [])
    P.require(all(sum(a.get('name') == f and a.get('type') == 'string' for a in attrs) == 1 for f in fields),
              'Current person-number/work-email projection metadata required')
    rows = []
    for value in person_ids:
        finder = ('findByWord;AssignmentType=E C N,PrimaryAssignmentOnly=true,'
                  'AssignmentStatusType=ACTIVE SUSPENDED,DataSecurityPrivilege=PublicPerson,'
                  'FilterAttributes=DisplayName AssignmentName PersonNumber,EffectiveDate='
                  + P.base.now_utc().date().isoformat())
        candidates = P.pages(fetch, P.PEOPLE, fields, 'PersonId', {'finder': finder, 'q': 'PersonId=' + value})
        matches = [r for r in candidates if r.get('PersonId') == value]
        P.require(len(matches) == 1, 'Selected person is not uniquely accessible; stop file preparation')
        person = matches[0]
        P.require(isinstance(person.get('PersonNumber'), str) and bool(person['PersonNumber']), 'Person number unavailable')
        rows.append(person)
    return {'status': 'people_observed', 'people': rows, 'observedAt': P.base.now_utc().isoformat(),
            'writeEligible': False, 'emailLookupEnabled': False}


def inspect(request, person_ids, *, project_root, get=None):
    """Read-only specialization of CAP-PERSON-OBSERVE for native qualification.

    Reads the existing root/criteria route and embedded native child description.
    No guessed criterion key or alternate metadata endpoint is used.
    """
    P.require(isinstance(person_ids, list) and 1 <= len(person_ids) <= 50
              and all(isinstance(v, str) for v in person_ids) and len(set(person_ids)) == len(person_ids),
              'Select 1..50 unique canonical person IDs')
    for value in person_ids:
        P.identifier(value)
    selected = {**request, 'person': {'kind': 'person_id', 'value': person_ids[0]}}
    read = P.ready(selected)
    _, binding_hash = binding(project_root, read)
    people = resolve_people(request, person_ids, get=get)
    observed = P.inspect(selected, get=get)
    P.require(observed['status'] in {'ready_for_preparation', 'no_op'}, 'Parent qualification failed')
    path = P.workflow.ROOT_PATH + '/' + quote(observed['canonicalKey'], safe='') + '/child/contributorCriteria'
    description = cap_read.resource_description(P.bounded_get(read, get)(path + '/describe', {}), 'contributorCriteria')
    children = description.get('children', {})
    attachment = children.get('personListAttachment') if isinstance(children, dict) else next(
        (c for c in children if c.get('name') == 'personListAttachment'), None)
    P.require(isinstance(attachment, dict), 'Advertised native attachment metadata is unavailable')
    return {'status': 'metadata_observed', 'people': people, 'observed': observed,
            'criteriaMetadata': description, 'attachmentMetadata': attachment,
            'bindingHash': binding_hash, 'writeEligible': False}

# Mutation helpers below expose two independent exact-approval stages. No method
# invokes another stage automatically or retries a write.
import json
import os
import cap_platform as platform_support
import subprocess
import sys
import tempfile
from datetime import timedelta
from pathlib import Path

ROUTE = 'cap-native-file-v1'
UPLOAD_MODULE = 'pillars/hcm/learning-management/learning-management-common/scripts/attachment_upload.py'


def uploader():
    return P.common._shared_module('cap_native_shared_upload', UPLOAD_MODULE)


def fingerprint():
    return P.base.digest({'pillar': P.common.source_fingerprint(),
                          'upload': P.common._file_digest(P.workflow.REPO / UPLOAD_MODULE)})


def environment(request):
    return {'name': request['environment'], 'host': request['host']}


def bytes_for(people, kind):
    P.require(kind in N.TYPES, 'Unsupported native file kind')
    field = 'PersonNumber' if kind == 'person_number_file' else 'WorkEmailAddress'
    values = [r.get(field) for r in people]
    P.require(all(isinstance(v, str) and v for v in values), 'Every selected person needs the requested identifier')
    try:
        data = ('\n'.join(values) + '\n').encode('ascii')
    except UnicodeError:
        raise ValueError('Selected identifier needs separate encoding qualification') from None
    N.validate_bytes(data, kind)
    return data


def baseline(result):
    observed = result['observed']
    return {'root': observed['baseline'], 'key': observed['canonicalKey'],
            'criteria': sorted(observed['criteria'], key=lambda r:r['criteriaId']),
            'people': result['people']['people'], 'binding': result['bindingHash']}


def check_privileges(privileges, request):
    P.base.privilege_check(privileges, environment(request), 'add_native_file')
    P.require(privileges.get('personSelectionAssessed') is True
              and privileges.get('attachmentTransferAssessed') is True,
              'Assess person-selection and deferred-attachment transfer authority separately')


def native_plan():
    nodes={n['id']:n for n in P.workflow.shared_plan()['task']['nodes']}
    current=nodes['CAP-SELECT']['transitions'].get('native_file')
    for node in ('CAP-NATIVE-INPUT','CAP-NATIVE-OBSERVE','CAP-NATIVE-DESIGN','CAP-NATIVE-READY'):
        P.require(current==node and node in nodes,'Native file workflow is missing')
        current=nodes[node]['transitions'].get('passed')
    P.require(nodes['CAP-NATIVE-READY']['action_type']=='terminal','Native preview must stop for approval')


def require_new_native_criterion(criteria, kind):
    # The saved CAP reconciliation fix normalizes both legacy file types to
    # ORA_DEST_PERSON_FILE on read. That representation loses the original kind;
    # it is not evidence that the requested native criterion is absent.
    P.require(not any(r.get('sourceType') == 'ORA_DEST_PERSON_FILE' for r in criteria),
              'Combined native-file criterion requires contract qualification and reconciliation before another addition')
    P.require(not any(r.get('sourceType') == N.TYPES[kind] for r in criteria),
              'Existing native criterion of this type requires explicit reconciliation before another addition')


def saved_file_type(row, kind):
    """Accept backend normalization only for post-write receipt/readback.

    The combined type does not establish the original file kind. Verification
    still requires this attempt's unique criterion and exact linked CSV bytes;
    all pre-write duplicate guards above remain unchanged.
    """
    return row.get('sourceType') in {N.TYPES[kind], 'ORA_DEST_PERSON_FILE'}


def prepare_transfer(request, person_ids, kind, *, project_root, output_dir, privileges, get=None):
    native_plan()
    P.require(kind in N.TYPES, 'Unsupported native file kind')
    out = P.private_path(output_dir)
    P.require(not out.exists(), 'Use a new private preparation directory')
    check_privileges(privileges, request)
    result = inspect(request, person_ids, project_root=project_root, get=get)
    N.qualify(result['criteriaMetadata'], result['attachmentMetadata'])
    require_new_native_criterion(result['observed']['criteria'], kind)
    data = bytes_for(result['people']['people'], kind)
    # File titles are deterministic and privacy-neutral. An existing native
    # criterion cannot be considered equivalent just because its name matches.
    filename = 'cap-' + kind.replace('_', '-') + '.csv'
    selected = {**request, 'person': {'kind':'person_id', 'value':person_ids[0]}}
    read = P.ready(selected)
    fetch = P.bounded_get({**read, 'headers':{**read.get('headers', {}), 'Accept':'*/*'}}, get)
    U = uploader()
    tracker = fetch(U.BASE + '/attachDocTracker/describe', {})
    upload = fetch(U.BASE + '/attachUpload/describe', {})
    out = P.private_path(output_dir)
    P.require(not out.exists(), 'Use a new private preparation directory')
    platform_support.mkdir_private(out)
    source = out / filename
    with os.fdopen(platform_support.open_file(source, os.O_WRONLY | os.O_CREAT | os.O_EXCL, private=True), 'wb') as stream:
        os.chmod(source, 0o600); stream.write(data)
    plan = U.plan(source, request['environment'], request['host'], tracker, upload)
    now = P.base.now_utc()
    preview = {'route':ROUTE, 'stage':'transfer', 'request':request, 'personIds':person_ids,
               'kind':kind, 'rowCount':len(person_ids), 'baseline':baseline(result), 'transferPlan':plan,
               'privileges':privileges, 'sourceFingerprint':fingerprint(),
               'createdAt':now.isoformat(), 'expiresAt':(now+timedelta(minutes=30)).isoformat(),
               'approval':None, 'writeEligible':False}
    P.base.save_new(out/'transfer-preview.json', {'preview':preview, 'sha256':P.base.digest(preview)})
    return {'status':'awaiting_exact_transfer_approval','previewSha256':P.base.digest(preview),
            'rowCount':len(person_ids),'filename':filename,'length':len(data),'writeEligible':False}


def retained(path, project_root, *, stage, approved_digest=None):
    native_plan()
    path = P.private_file(path)
    saved = P.common._json(path); p = saved['preview']
    P.require(saved['sha256'] == P.base.digest(p) and p.get('route') == ROUTE and p.get('stage') == stage
              and p.get('approval') is None and p.get('writeEligible') is False, 'Invalid native preview')
    read = P.ready({**p['request'], 'person':{'kind':'person_id','value':p['personIds'][0]}})
    project, bound = binding(project_root, read)
    P.require(bound == p['baseline']['binding'], 'Project binding changed')
    source = P.private_file(p['transferPlan']['file']['path'])
    U = uploader()
    P.require(U.file_identity(source) == p['transferPlan']['file'], 'Native source changed')
    N.validate_bytes(source.read_bytes(), p['kind'])
    if approved_digest is not None:
        P.require(approved_digest == saved['sha256'], 'Approval does not match the exact native preview')
        created, expires = P.base.timestamp(p['createdAt']), P.base.timestamp(p['expiresAt'])
        P.require(created <= P.base.now_utc() < expires and timedelta(0) < expires-created <= timedelta(minutes=30), 'Native preview expired')
        P.require(p['sourceFingerprint'] == fingerprint(), 'Implementation changed; prepare a new preview')
        check_privileges(p['privileges'], p['request'])
    return project, path, p


def reserve(project, p, stage):
    key = P.base.digest({'target':environment(p['request']), 'number':p['request']['number'],
                         'kind':p['kind'], 'file':p['transferPlan']['file']['sha256'], 'stage':stage})
    folder = P.base.safe_path(project/'state/runs/cap-native-file', project)
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    P.base.save_new(folder/(key+'.attempt.json'), {'stage':stage,'status':'attempt_started',
                    'previewSha256':P.base.digest(p),'recordedAt':P.base.now_utc().isoformat(),'retryAllowed':False})


def refresh(p, project_root, get):
    result = inspect(p['request'], p['personIds'], project_root=project_root, get=get)
    N.qualify(result['criteriaMetadata'], result['attachmentMetadata'])
    require_new_native_criterion(result['observed']['criteria'], p['kind'])
    P.require(baseline(result) == p['baseline'], 'Parent, criteria or selected people changed; reprepare')
    return result


def submit_transfer(*, preview_path, project_root, approved_preview_sha256, approve=False, get=None, transport=None):
    P.require(approve is True, 'Immediate exact transfer approval required')
    project, path, p = retained(preview_path, project_root, stage='transfer', approved_digest=approved_preview_sha256)
    refresh(p, project_root, get)
    U = uploader()
    retained(preview_path, project_root, stage='transfer', approved_digest=approved_preview_sha256)
    reserve(project, p, 'transfer')
    if transport is None:
        transport = U.Transport(learning_security.checked_properties(U.auth.read_properties(P.workflow.REPO/'core/auth/fusionEnv.properties')))
    receipt = U.execute(p['transferPlan'], U.digest(p['transferPlan']), path.parent/'upload-receipt.json', transport)
    return {'status':receipt['status'],'rowCount':p['rowCount'],'criterionCreated':False,'writeEligible':False}


def prepare_criterion(*, transfer_preview_path, project_root, get=None):
    _, path, old = retained(transfer_preview_path, project_root, stage='transfer')
    check_privileges(old['privileges'], old['request'])
    receipt_path = P.private_file(path.parent/'upload-receipt.json')
    receipt = P.common._json(receipt_path)
    result = inspect(old['request'],old['personIds'],project_root=project_root,get=get)
    N.qualify(result['criteriaMetadata'],result['attachmentMetadata'])
    require_new_native_criterion(result['observed']['criteria'], old['kind'])
    P.require(bytes_for(result['people']['people'],old['kind']) == Path(old['transferPlan']['file']['path']).read_bytes(),
              'Selected people identifiers changed after upload')
    parsed = N.validate_bytes(Path(old['transferPlan']['file']['path']).read_bytes(),old['kind'])
    payload = N.bind_upload(parsed,old['transferPlan']['file'],old['transferPlan'],receipt,
                            environment=old['request']['environment'],host=old['request']['host'],principal=receipt.get('principal'))
    now = P.base.now_utc()
    p = {**old,'stage':'criterion','baseline':baseline(result),'uploadReceiptSha256':P.base.digest(receipt),
         'uploadPrincipal':receipt['principal'],'sourceFingerprint':fingerprint(),
         'createdAt':now.isoformat(),'expiresAt':(now+timedelta(minutes=30)).isoformat(),
         'payload':{'parts':[{'id':'native_file','path':'/learningCatalogProfiles/'+result['observed']['canonicalKey']+'/child/contributorCriteria',
                              'operation':'create','payload':payload}]}}
    P.base.save_new(path.parent/'criterion-payload.json',p['payload'])
    P.base.save_new(path.parent/'criterion-preview.json',{'preview':p,'sha256':P.base.digest(p)})
    return {'status':'awaiting_exact_criterion_approval','previewSha256':P.base.digest(p),'rowCount':p['rowCount'],'writeEligible':False}


def shared_post(p, payload_path):
    request = p['request']; P.workflow.configured_context(request)
    with tempfile.TemporaryDirectory(prefix='cap-native-response-') as directory:
        output = Path(directory)/'response.json'
        command = [sys.executable,str(P.workflow.REPO/'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
                   request['host']+P.base.BATCH_ROOT,'--method','POST','--raw','--body-file',str(P.private_file(payload_path)),
                   '--output',str(output),'--timeout','45','--callback-timeout','60',
                   '--header','Content-Type='+P.base.MEDIA_TYPE,'--header','REST-Framework-Version=9']
        run = subprocess.run(command,cwd=P.workflow.REPO,capture_output=True,text=True,timeout=90,check=False)
        P.require(run.returncode == 0 and output.is_file(),'Shared native create failed or is uncertain; reconcile without replay')
        return json.loads(output.read_text())


def submit_criterion(*, preview_path, project_root, approved_preview_sha256, approve=False, get=None, post=None):
    P.require(approve is True,'Immediate exact criterion approval required')
    project,path,p = retained(preview_path,project_root,stage='criterion',approved_digest=approved_preview_sha256)
    refresh(p,project_root,get)
    receipt=P.common._json(P.private_file(path.parent/'upload-receipt.json'))
    P.require(P.base.digest(receipt)==p['uploadReceiptSha256'],'Upload receipt changed')
    parsed=N.validate_bytes(Path(p['transferPlan']['file']['path']).read_bytes(),p['kind'])
    linked=N.bind_upload(parsed,p['transferPlan']['file'],p['transferPlan'],receipt,
                         environment=p['request']['environment'],host=p['request']['host'],principal=p['uploadPrincipal'])
    expected={'parts':[{'id':'native_file','path':'/learningCatalogProfiles/'+p['baseline']['key']+'/child/contributorCriteria',
                       'operation':'create','payload':linked}]}
    P.require(p['payload']==expected==P.common._json(P.private_file(path.parent/'criterion-payload.json')),'Native payload changed')
    retained(preview_path, project_root, stage='criterion', approved_digest=approved_preview_sha256)
    reserve(project,p,'criterion')
    response=(post or shared_post)(p,path.parent/'criterion-payload.json')
    # Retain private evidence before interpretation; a committed create can have
    # a response shape that this client has not yet qualified.
    P.base.save_new(path.parent/'criterion-response.json', response)
    parts=response.get('parts',[]) if isinstance(response,dict) else []
    P.require(len(parts)==1,'Uncertain native create response')
    part=parts[0]; sent=p['payload']['parts'][0]
    P.require(all(part.get(k)==sent[k] for k in ('id','operation'))
              and not any(k in part for k in ('error','errors','o:errorDetails')),'Native create response mismatch')
    suffix='/child/contributorCriteria'
    response_path=part.get('path')
    P.require(isinstance(response_path,str) and response_path.endswith(suffix),'Unexpected native response path')
    P.base.item_path(response_path[:-len(suffix)],p['request']['host'],p['baseline']['key'])
    if 'status' in part:
        P.require(type(part['status']) is int and 200<=part['status']<300,'Native create part rejected')
    row=part.get('payload',{})
    P.require(saved_file_type(row,p['kind']) and isinstance(row.get('criteriaId'),str)
              and __import__('re').fullmatch(r'[A-Za-z0-9_-]{1,200}',row['criteriaId']), 'Missing generated native criterion identity')
    result={'status':'criterion_saved_readback_pending','criterionId':row['criteriaId'],'membershipVerified':False,'processingComplete':False,'retryAllowed':False}
    P.base.save_new(path.parent/'criterion-receipt.json',result)
    return {k:v for k,v in result.items() if k!='criterionId'}


def verify(*, preview_path, project_root, get=None, transport=None):
    _,path,p=retained(preview_path,project_root,stage='criterion')
    receipt=P.common._json(P.private_file(path.parent/'criterion-receipt.json'))
    criterion=receipt['criterionId']
    return _verify_criterion(p, criterion, project_root, get=get, transport=transport)


def reconcile_criterion(*, preview_path, project_root, get=None, transport=None):
    """Read only: reconcile one uncertain attempted create without replay."""
    project,path,p=retained(preview_path,project_root,stage='criterion')
    key=P.base.digest({'target':environment(p['request']), 'number':p['request']['number'],
                      'kind':p['kind'], 'file':p['transferPlan']['file']['sha256'], 'stage':'criterion'})
    marker=P.base.safe_path(project/'state/runs/cap-native-file'/(key+'.attempt.json'),project)
    attempt=P.common._json(marker)
    P.require(attempt.get('previewSha256')==P.base.digest(p) and attempt.get('retryAllowed') is False,
              'Exact prior criterion attempt required for reconciliation')
    current=inspect(p['request'],p['personIds'],project_root=project_root,get=get)
    before=p['baseline']['criteria']; after=baseline(current)['criteria']
    added=[r for r in after if r not in before]
    P.require(all(r in after for r in before) and len(added)==1
              and saved_file_type(added[0],p['kind']),
              'Uncertain create cannot be uniquely reconciled; do not replay')
    criterion=added[0]['criteriaId']
    result=_verify_criterion(p,criterion,project_root,get=get,transport=transport)
    # Only save the reconciled identity after independent linked-byte readback.
    P.base.save_new(path.parent/'criterion-receipt.json',{
        **result,'criterionId':criterion,'reconciledByReadback':True,
        'creationAttributionVerified':False})
    return {**result,'reconciledByReadback':True,'creationAttributionVerified':False}


def _verify_criterion(p, criterion, project_root, *, get=None, transport=None):
    P.require(__import__('re').fullmatch(r'[A-Za-z0-9_-]{1,200}',criterion),'Unsafe criterion identity')
    current=inspect(p['request'],p['personIds'],project_root=project_root,get=get)
    now=baseline(current)
    P.require(now['root']==p['baseline']['root'] and now['key']==p['baseline']['key']
              and all(r in now['criteria'] for r in p['baseline']['criteria']),'Parent or prior criteria changed')
    matches=[r for r in now['criteria'] if r.get('criteriaId')==criterion and saved_file_type(r,p['kind'])]
    P.require(len(matches)==1,'Created native criterion not uniquely observed')
    read=P.ready({**p['request'],'person':{'kind':'person_id','value':p['personIds'][0]}})
    fetch=P.bounded_get(read,get)
    child=P.workflow.ROOT_PATH+'/'+quote(now['key'],safe='')+'/child/contributorCriteria/'+quote(criterion,safe='')+'/child/personListAttachment'
    fields=('AttachedDocumentId','FileName','DatatypeCode','UploadedFileLength','ErrorStatusCode','ErrorStatusMessage')
    attrs={a['name']:a for a in current['attachmentMetadata'].get('attributes',[])}
    P.require(all(f in attrs for f in fields),'Attachment readback fields unavailable')
    attachments=P.pages(fetch,child,fields,'AttachedDocumentId')
    P.require(len(attachments)==1,'Expected one native attachment')
    attachment=attachments[0]
    P.require(attachment.get('FileName')==p['transferPlan']['file']['filename'] and attachment.get('DatatypeCode')=='FILE'
              and str(attachment.get('UploadedFileLength'))==str(p['transferPlan']['file']['length'])
              and not attachment.get('ErrorStatusCode') and not attachment.get('ErrorStatusMessage'), 'Native attachment readback mismatch or processing error')
    aid=attachment.get('AttachedDocumentId')
    P.require(isinstance(aid,str) and __import__('re').fullmatch(r'[0-9]{1,30}',aid),'Unsupported attachment item identity')
    item_path=child+'/'+aid
    detail=fetch(item_path,{'onlyData':'false'})
    P.require(detail.get('AttachedDocumentId')==aid and detail.get('FileName')==attachment['FileName'], 'Attachment item identity mismatch')
    expected={k:p['transferPlan']['file'][k] for k in ('length','sha256')}
    encoded=detail.get('FileContents')
    if isinstance(encoded,str):
        import base64,hashlib
        P.require(len(encoded)<=4*((expected['length']+2)//3),'Oversized inline attachment')
        data=base64.b64decode(encoded,validate=True)
        actual={'length':len(data),'sha256':hashlib.sha256(data).hexdigest()}
    else:
        P.require(encoded is None, 'Malformed FileContents value')
        from urllib.parse import urlsplit,unquote
        links=detail.get('@context',{}).get('links',detail.get('links',[]))
        enclosures=[l.get('href') for l in links if isinstance(l,dict) and l.get('rel')=='enclosure' and l.get('name')=='FileContents']
        P.require(len(enclosures)==1 and isinstance(enclosures[0],str),'Exact FileContents enclosure unavailable')
        href=enclosures[0]; parsed=urlsplit(href)
        P.require(not parsed.query and not parsed.fragment,'Unexpected attachment enclosure URL suffix')
        decoded=unquote(parsed.path)
        # Fusion may return AttachedDocumentId,DocumentId as the canonical key.
        # Accept it only from this exact item's canonical link, never synthesize it.
        canonical=[l.get('href') for l in links if isinstance(l,dict) and l.get('rel')=='canonical'
                   and l.get('name')=='personListAttachment']
        P.require(len(canonical)==1 and isinstance(canonical[0],str),'Exact attachment canonical link required')
        cp=urlsplit(canonical[0])
        P.require(not cp.query and not cp.fragment and parsed.scheme==cp.scheme and parsed.netloc==cp.netloc
                  and decoded==unquote(cp.path)+'/enclosure/FileContents','Enclosure differs from canonical attachment')
        import re
        match=re.search(r'(/child/contributorCriteria/'+re.escape(criterion)+r'/child/personListAttachment/'
                        +re.escape(aid)+r'(?:,[0-9]{1,30})?/enclosure/FileContents)$',decoded)
        P.require(match is not None,'Attachment enclosure belongs to another criterion')
        suffix=match.group(1)
        prefix=decoded[:-len(suffix)]
        origin=(parsed.scheme+'://'+parsed.netloc) if parsed.netloc else ''
        P.base.item_path(origin+prefix,p['request']['host'],now['key'])
        if transport is None:
            U=uploader();transport=U.Transport(learning_security.checked_properties(U.auth.read_properties(P.workflow.REPO/'core/auth/fusionEnv.properties')))
        actual=transport.download_identity(href if parsed.netloc else p['request']['host']+href,expected['length'],framework_version='9')
    P.require(actual==expected,'Linked attachment bytes differ from approved CSV')
    return {'status':'criterion_and_attachment_verified','membershipVerified':False,'processingComplete':False,
            'attachmentBytesVerified':True,'writeEligible':False,'retryAllowed':False,
            'nextStep':'Observe CAP processing and effective membership separately; native criterion persistence is not effective access.'}


def observe_membership(*, preview_path, project_root, get=None, transport=None):
    """Native verification continuation; no processing submission or write."""
    _,path,p=retained(preview_path,project_root,stage='criterion')
    verified=verify(preview_path=path,project_root=project_root,get=get,transport=transport)
    read=P.ready({**p['request'],'person':{'kind':'person_id','value':p['personIds'][0]}})
    fetch=P.bounded_get(read,get)
    root_metadata=cap_read.resource_description(fetch(P.workflow.ROOT_PATH+'/describe',{}),'learningCatalogProfiles')
    P.require('contributorPersonList' in P.child_names(root_metadata),'Member child not advertised')
    import cap_contributor_verification as V
    members,root=V.read_members(read,p['baseline']['key'],get=get)
    expected=set(p['personIds'])
    active={r['personId'] for r in members if r['status']=='ORA_ACTIVE'}
    matched=len(expected & active)
    processing=root.get('processingStatus')
    if processing not in (None,'ORA_NEEDS_PROCESSING','ORA_PROCESSING_SUCCEEDED','ORA_PROCESSING_FAILED'):
        processing=None
    return {**verified,'status':'criterion_and_membership_verified' if matched==len(expected) else 'membership_incomplete',
            'expectedCount':len(expected),'effectiveMemberCount':matched,'missingActiveMemberCount':len(expected)-matched,
            'membershipVerified':matched==len(expected),'processingStatus':processing,'paginationCompleted':True,
            'processingComplete':False,'jobCompletionVerified':False,'personaAccessVerified':False,
            'nextStep':None if matched==len(expected) else 'Investigate native contributor processing through its declared route; do not replay create.',
            'limitations':['Account-visible current membership; reads are not a transactional snapshot.',
                           'Membership does not prove functional duties, persona access, or which criterion granted membership.',
                           'Root processing status is not a correlated job completion result.']}
