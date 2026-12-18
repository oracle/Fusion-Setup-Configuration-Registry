"""Lossless Create input grouping only; no TL compiler or execution authority."""
import copy,hashlib,json,re
from datetime import datetime,timezone
from pathlib import Path,PurePosixPath
TYPE='EXM_MAP_TYPE'
TASK='EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPE_MAPPING_RULES'
def contract_path():return Path(__file__).resolve().parents[1]/'references/create-language-intake-contract.json'
def language_contract_path():return Path(__file__).resolve().parents[1]/'references/installed-language-source-contract.json'
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def language_choices(snapshot,environment,baseline_sha256,now=None):
    """Local proposed snapshot validation, never proof that a GET occurred."""
    if snapshot is None:return None,'A separately declared complete current installed-language capture is missing.'
    try:
        if not isinstance(snapshot,dict)or snapshot.get('schemaVersion')!='card-mapping-installed-languages-v1'or snapshot.get('taskCode')!=TASK:
            raise ValueError('Installed-language snapshot schema/task differs.')
        if snapshot.get('environment')!=environment or snapshot.get('baselineSha256')!=baseline_sha256:
            raise ValueError('Installed-language snapshot environment/baseline differs.')
        provider=json.loads(language_contract_path().read_text());policy=json.loads(contract_path().read_text())
        if policy['languageReferenceContract']['sha256']!=sha(language_contract_path())or snapshot.get('sourceContractSha256')!=sha(language_contract_path())or snapshot.get('providerId')!=provider['providerId']:
            raise ValueError('Installed-language snapshot source contract/provider differs.')
        if not set(provider['snapshot']['requiredFields'])<=set(snapshot):raise ValueError('Installed-language snapshot is missing required inventory/page evidence.')
        stamp=datetime.fromisoformat(snapshot['capturedAt'].replace('Z','+00:00'));now=now or datetime.now(timezone.utc)
        if stamp.tzinfo is None or not 0<=(now-stamp).total_seconds()<=86400 or snapshot.get('complete')is not True:
            raise ValueError('Installed-language capture must be complete and no older than24hours.')
        rows=snapshot['languages'];result=set()
        if not isinstance(rows,list)or not rows:raise ValueError('Installed-language snapshot has no complete population.')
        for row in rows:
            code=row.get('LanguageCode')
            if not isinstance(code,str)or not re.fullmatch(r'[A-Za-z0-9_\-]{1,4}',code)or code in result or row.get('InstalledFlag')not in('I','B'):
                raise ValueError('Installed-language snapshot contains missing/duplicate code or non-I/B membership.')
            result.add(code)
        canonical=json.dumps(rows,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
        if rows!=sorted(rows,key=lambda r:r['LanguageCode'])or snapshot['inventorySha256']!=hashlib.sha256(canonical).hexdigest():
            raise ValueError('Installed-language inventory ordering/digest differs.')
        if not isinstance(snapshot['pages'],list)or not snapshot['pages']or any(not isinstance(p,dict)for p in snapshot['pages']):
            raise ValueError('Installed-language page receipts are missing or malformed.')
        offset=0;seen_paths=set()
        for number,page in enumerate(snapshot['pages']):
            if set(page)!={'offset','itemCount','hasMore','responseArtifact'}or type(page['offset'])is not int or type(page['itemCount'])is not int or type(page['hasMore'])is not bool:
                raise ValueError('Installed-language page receipt fields/types differ.')
            if page['offset']!=offset or page['itemCount']<0 or page['hasMore']!=(number<len(snapshot['pages'])-1)or(page['hasMore']and page['itemCount']==0):
                raise ValueError('Installed-language page receipt offset/count/completion differs.')
            artifact=page['responseArtifact']
            if not isinstance(artifact,dict)or set(artifact)!={'path','sha256'}:raise ValueError('Installed-language response artifact reference differs.')
            path=artifact['path'];digest=artifact['sha256']
            if not isinstance(path,str)or not path or '\\'in path or ':'in path or path.startswith('/')or any(p in('','.','..')for p in path.split('/'))or PurePosixPath(path).as_posix()!=path or PurePosixPath(path).parts[0]!='artifacts'or path in seen_paths:
                raise ValueError('Installed-language page path is not a unique canonical project-relative artifact path.')
            if not isinstance(digest,str)or not re.fullmatch(r'[0-9a-f]{64}',digest):raise ValueError('Installed-language response artifact SHA is malformed.')
            seen_paths.add(path);offset+=page['itemCount']
        if offset!=len(rows):raise ValueError('Installed-language page counts and inventory disagree.')
        return result,None
    except(KeyError,ValueError,TypeError,AttributeError,OSError)as exc:return None,str(exc)

def validate(model,baseline,snapshot,environment,baseline_sha256,installed_languages,base_validate):
    parents={(r['FromLookupType'],r['MapTypeCode'])for r in baseline[TYPE]}
    new=[r for r in model['Mapping Rules']if(r['Source Lookup Type'],r['Name'])not in parents]
    if not new:return base_validate(model,baseline,snapshot,environment,baseline_sha256)
    groups={};folded={};problems=[]
    def problem(row,message):problems.append({'sheet':'Mapping Rules','row':row.get('_row'),'message':message})
    for row in new:
        key=(row['Source Lookup Type'],row['Name']);groups.setdefault(key,[]).append(copy.deepcopy(row))
        folded.setdefault(row['Name'].casefold(),set()).add(key)
    for keys in folded.values():
        if len(keys)>1:
            for key in sorted(keys):
                for row in groups[key]:problem(row,'Rule names must be unique irrespective of source type and case; these rows cannot be one parent.')
    choices,reference_problem=language_choices(installed_languages,environment,baseline_sha256)
    reduced=copy.deepcopy(model);reduced['Mapping Rules']=[r for r in reduced['Mapping Rules']if(r['Source Lookup Type'],r['Name'])in parents]
    intents=[];summaries=[]
    for key,rows in sorted(groups.items()):
        defaults=sorted({r['Default Card Expense Type']for r in rows});row_numbers=sorted(r.get('_row')for r in rows if isinstance(r.get('_row'),int))
        language_counts={language:sum(r['Description Language']==language for r in rows)for language in {r['Description Language']for r in rows}}
        if len(defaults)!=1:
            for row in rows:problem(row,'Conflicting Default Card Expense Type for the same new parent; all repeated rows must agree, including blanks.')
        summary={'targetKey':{'FromLookupType':key[0],'MapTypeCode':key[1]},'sourceRows':row_numbers,
            'sharedDefaultValues':defaults,'languageRequests':[]}
        for row in sorted(rows,key=lambda r:(r['Description Language'],r['Description'],r.get('_row',0))):
            description=row['Description'];language=row['Description Language']
            if language_counts[language]>1:
                problem(row,'Duplicate Description Language for the same new parent, even when descriptions match; retain one explicit row per language.')
            if len(rows)>1 and not language:problem(row,'Each repeated new-parent row requires a distinct explicit Description Language.')
            if description and not language:problem(row,'Description Language is required when Description is supplied.')
            elif language and not description:problem(row,'Enter Description with its language, or leave both blank.')
            if language and not re.fullmatch(r'[A-Za-z0-9_\-]{1,4}',language):problem(row,'Description Language must be an exact supported language code.')
            if description and(description=='Clear'or len(description)>240 or description!=description.strip()or any(ord(c)<32 for c in description)):
                problem(row,'Create Description must be a nonempty supported single-line literal of at most240characters; Clear/null transport is separately unqualified.')
            if language and choices is not None and language not in choices:
                problem(row,'Description Language is absent from the supplied installed-language snapshot; refresh qualified inventory or correct the row.')
            if description and language:
                edit={'targetKey':dict(summary['targetKey']),'language':language,'description':description,'clear':False}
                intents.append(edit);summary['languageRequests'].append({**edit,'sourceRow':row.get('_row')})
        summaries.append(summary)
        # Never pick a winning row. For a consistent group, shared values are
        # mathematically unique; conflicting groups get no actionable output.
        reduced['Mapping Rules'].append({'Name':key[1],'Source Lookup Type':key[0],'Description':'','Description Language':'',
            'Default Card Expense Type':defaults[0]if len(defaults)==1 else'', '_row':min(row_numbers)if row_numbers else None})
    result=base_validate(reduced,baseline,snapshot,environment,baseline_sha256)
    result['issues'].extend(problems)
    result.update(schemaVersion='card-mapping-intake-create-grouping-proposal-v1',parsedCreateGroups=summaries,
        requestedCreateDescriptionEdits=sorted(intents,key=lambda e:(e['targetKey']['FromLookupType'],e['targetKey']['MapTypeCode'],e['language'])),
        createLanguageReference={'status':'snapshot_shape_and_membership_checked'if choices is not None else'needs_capture',
            'captureQualified':False,'sourceContractSha256':sha(language_contract_path()),'intakePolicyContractSha256':sha(contract_path()),'physicalReceiptVerification':'resolver_owned_not_performed',
            'message':reference_problem or'Supplied snapshot passed local checks only; raw-response bytes, physical path containment/symlinks and authentic capture remain resolver-owned.'},
        prerequisites=[{'name':'Declared complete current installed-language capture','status':'unqualified'if choices is not None else'missing','message':reference_problem or'Routed capture/environment qualification remains required.'},
            {'name':'Complete Create candidate and exact ZIP validation','status':'pending_candidate_validation'},
            {'name':'Governed Create preflight and candidate-specific approval','status':'pending_workflow'}],
        operationAuthority='parsed_intent_only_not_candidate',executionReadiness='create_source_and_workflow_prerequisites_pending',liveQualified=False)
    if result['issues']:
        result.update(status='needs_correction',operations=[],requestedDescriptionEdits=[],requestedCreateDescriptionEdits=[])
    else:result['status']='needs_prerequisites'
    return result
