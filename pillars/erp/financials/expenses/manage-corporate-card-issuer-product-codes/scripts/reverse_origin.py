"""Consume a governing workflow's sealed reverse origin; no execution authority.

Only retained JSON evidence and the explicitly supplied fresh current export
are read. Historical ZIP/workbook/snapshot references remain digest provenance.
The governing workflow independently admits its own receipt and recorded hash.
"""
import datetime as dt
import hashlib
import json
import math
from pathlib import Path
import re

from build_import_candidate import CODE, KEYS, key

SCHEMA='fscr-sealed-reverse-origin-v1'
AUTHORITY='Historical reverse evidence only; no design, import, retry or additional retained-row authority.'
TOP={'schemaVersion','derivedAt','owner','task','environment','projectId','originalManifest','currentManifest','forward','reservationPrefix','historicalPreimage','restorationOperations','freshCurrentExport','authority'}
FORWARD={'run','runId','designSha256','blueprintSha256','candidateSha256','baselineSha256','nativeHandoffSha256','acceptedRequestId','terminalResult','verifiedExport','requirements'}
PREIMAGE={'kind','predecessorRun','predecessorRunId','predecessorNativeHandoffSha256','validationReport','verificationPlanSha256','reconciliation','verifiedExport','records'}
RECORD={'entity','targetKey','beforeValues','forwardValues'}


def canonical(value):
    return json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()


def sha(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def path(value,root):
    p=Path(value)
    if not p.is_absolute() or any(x.is_symlink() for x in [p,*p.parents]):
        raise ValueError('Reverse origin paths must be canonical without links.')
    resolved=p.resolve()
    if str(resolved)!=str(p) or not resolved.is_relative_to(Path(root).resolve()):
        raise ValueError('Reverse origin path is outside the selected project.')
    return resolved


def digest(value):
    if not isinstance(value,str) or re.fullmatch('[0-9a-f]{64}',value) is None:
        raise ValueError('Reverse origin digest is malformed.')
    return value


def read_json(p):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result:raise ValueError('Duplicate reverse origin JSON key.')
            result[k]=v
        return result
    if p.stat().st_size>20000000:raise ValueError('Reverse origin JSON exceeds its bound.')
    return json.loads(p.read_text(),object_pairs_hook=pairs,
                      parse_constant=lambda value: (_ for _ in ()).throw(ValueError('Nonfinite origin number.')))


def reference(value,root,*,read=False):
    if not isinstance(value,dict) or set(value)!={'path','sha256'}:
        raise ValueError('Reverse origin artifact reference is malformed.')
    p=path(value['path'],root);digest(value['sha256'])
    if not read:return p
    if p.suffix!='.json' or not p.is_file():
        raise ValueError('Reverse origin requires retained JSON; historical setup inputs are not replayed.')
    if hashlib.sha256(p.read_bytes()).hexdigest()!=value['sha256']:
        raise ValueError('Retained reverse origin artifact changed.')
    return read_json(p)


def scalar(value):
    return (isinstance(value,(str,int,float,bool)) and value!=''
            and (not isinstance(value,float) or math.isfinite(value)))


def load(receipt_path,expected_sha,root,environment,contract,allowed_fields):
    receipt_path=path(str(receipt_path),root);digest(expected_sha)
    if receipt_path.suffix!='.json' or hashlib.sha256(receipt_path.read_bytes()).hexdigest()!=expected_sha:
        raise ValueError('Reverse origin differs from the governing recorded digest.')
    value=read_json(receipt_path)
    if (not isinstance(value,dict) or set(value)!=TOP or value['schemaVersion']!=SCHEMA
            or value['authority']!=AUTHORITY or not isinstance(value['owner'],str) or not value['owner'].strip()
            or value['task']!=contract['task'] or value['environment']!=environment
            or value['projectId']!=Path(root).name):
        raise ValueError('Reverse origin identity or schema differs from the selected task/project.')
    derived=dt.datetime.fromisoformat(value['derivedAt'].replace('Z','+00:00'))
    if derived.utcoffset()!=dt.timedelta(0) or derived>dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=60):
        raise ValueError('Reverse origin derivation time is invalid.')
    for manifest in ['originalManifest','currentManifest']:
        doc=reference(value[manifest],root,read=True)
        if doc.get('task')!=contract['task']:raise ValueError('Origin manifest task differs.')
        if manifest=='currentManifest':
            current=Path(__file__).resolve().parents[1]/'e2e-adapter.json'
            if doc.get('taskFiles',{}).get('e2e-adapter.json')!=hashlib.sha256(current.read_bytes()).hexdigest():
                raise ValueError('Origin current manifest does not bind this task contract.')
    forward=value['forward'];before=value['historicalPreimage'];fresh=value['freshCurrentExport']
    if not isinstance(forward,dict) or set(forward)!=FORWARD or not isinstance(before,dict) or set(before)!=PREIMAGE:
        raise ValueError('Reverse origin forward/preimage contract is malformed.')
    for name in ['designSha256','blueprintSha256','candidateSha256','baselineSha256','nativeHandoffSha256']:digest(forward[name])
    for name in ['runId','acceptedRequestId']:
        if not isinstance(forward[name],str) or not forward[name].strip():raise ValueError('Missing forward identity.')
    for name in ['run','terminalResult','requirements']:reference(forward[name],root,read=True)
    reference(forward['verifiedExport'],root)
    if before['kind']!='verified-predecessor-sealed-postimage':raise ValueError('Unsupported historical preimage basis.')
    if not isinstance(before['predecessorRunId'],str) or not before['predecessorRunId'].strip():
        raise ValueError('Missing predecessor run identity.')
    for name in ['predecessorNativeHandoffSha256','verificationPlanSha256']:digest(before[name])
    for name in ['predecessorRun','validationReport','reconciliation']:reference(before[name],root,read=True)
    reference(before['verifiedExport'],root)
    if before['verifiedExport']['sha256']!=forward['baselineSha256']:
        raise ValueError('Retained preimage is not the exact causal forward baseline.')
    if not isinstance(fresh,dict) or set(fresh)!={'artifact','manifest'}:raise ValueError('Malformed fresh origin binding.')
    reference(fresh['artifact'],root);reference(fresh['manifest'],root,read=True)
    # The governing owner admits the fresh artifact's causal equivalence using
    # complete retained verification digests; container/metadata bytes can be new.
    # This consumer binds and checks the explicit current ZIP, not old ZIP paths.
    if not isinstance(value['reservationPrefix'],list) or not value['reservationPrefix']:
        raise ValueError('Missing governing reservation provenance.')
    for slot in value['reservationPrefix']:
        if not isinstance(slot,dict) or set(slot)!={'artifact','value'}:
            raise ValueError('Malformed governing reservation provenance.')
        if reference(slot['artifact'],root,read=True)!=slot['value']:
            raise ValueError('Governing reservation provenance changed.')
    records=before['records'];requirements=reference(forward['requirements'],root,read=True)
    if not isinstance(records,list) or not records or not isinstance(requirements,list):
        raise ValueError('Missing retained changed-field/preimage evidence.')
    targets=[r for r in requirements if r.get('kind')=='target']
    operations=[];seen=set()
    for record in records:
        if not isinstance(record,dict) or set(record)!=RECORD or record['entity']!=CODE:
            raise ValueError('Reverse origin supports code UPDATE records only.')
        identity=record['targetKey']
        if not isinstance(identity,dict) or set(identity)!=set(KEYS[CODE]) or str(identity['ViewApplicationId'])!='0':
            raise ValueError('Reverse origin requires the complete standard-view identity.')
        coordinate=key(identity,KEYS[CODE])
        if coordinate in seen:raise ValueError('Duplicate reverse origin identity.')
        seen.add(coordinate);old=record['beforeValues'];after=record['forwardValues']
        if (not isinstance(old,dict) or not old or not isinstance(after,dict) or set(old)!=set(after)
                or not set(old)<=set(allowed_fields) or any(not scalar(v) for v in [*old.values(),*after.values()])):
            raise ValueError('Unsupported reverse field, clear or literal value.')
        matches=[r for r in targets if r.get('entity')==CODE and r.get('targetKey')==identity]
        if len(matches)!=1 or not isinstance(matches[0].get('operationId'),str):
            raise ValueError('Reverse origin target is absent or ambiguous in forward requirements.')
        operation_id=matches[0]['operationId']
        fields=[r for r in requirements if r.get('kind')=='value' and r.get('operationId')==operation_id]
        if any(not isinstance(r.get('field'),str) or 'requestedValue' not in r or r.get('entity')!=CODE or r.get('targetKey')!=identity for r in fields) or len({r['field'] for r in fields})!=len(fields):
            raise ValueError('Forward changed-field requirements are malformed or duplicated.')
        requested={r['field']:r['requestedValue'] for r in fields}
        if requested!=after or any(old[f]==after[f] for f in old):
            raise ValueError('Reverse origin changed fields differ from the verified forward request.')
        operations.append({'id':'RB-'+operation_id,'action':'update','entity':CODE,'targetKey':dict(identity),
                           'values':dict(old),'preserveOtherValues':True,'preserveUnspecifiedRows':True})
    if len(targets)!=len(records) or value['restorationOperations']!=operations:
        raise ValueError('Reverse operations differ from independently derived exact restoration.')
    return value,operations


def verify_current(origin,current,contract,equal):
    if current.archive_sha256!=origin['freshCurrentExport']['artifact']['sha256']:
        raise ValueError('Reverse current ZIP differs from its admitted origin.')
    for record in origin['historicalPreimage']['records']:
        rows=[r for r in current.rows[CODE] if key(r,KEYS[CODE])==key(record['targetKey'],KEYS[CODE])]
        if len(rows)!=1 or any(not equal(f,str(v),rows[0][f]) for f,v in record['forwardValues'].items()):
            raise ValueError('Current before-value differs from the verified forward effect.')


def proof(origin,operations,current_sha):
    f=origin['forward']
    return {'schemaVersion':'fscr-public-reverse-update-proof-v1','restorationVerified':True,
            'forwardDesignSha256':f['designSha256'],'forwardBlueprintSha256':f['blueprintSha256'],
            'beforeSha256':f['baselineSha256'],'forwardCandidateSha256':f['candidateSha256'],
            'currentSha256':current_sha,'reverseOperationsSha256':sha(operations)}
