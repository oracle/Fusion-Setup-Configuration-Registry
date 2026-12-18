"""Versioned offline CAP/criteria mapping shared by workbook and reviewed chat.

Private results contain user data. No file dereference, identity resolution,
Fusion calls or writes. Only summarize() may enter project diagnostics.
"""
from copy import deepcopy
import hashlib
import json
import re
import cap_criteria_intake as intake
from cap_contributor_workbook import require

PROFILES = 'Catalog Administration Profiles'
CRITERIA = 'Contributor Criteria'
VERSION_SHEET = 'Template Info'
PROFILE_HEADERS = ['Catalog Administration Profile Name', 'Description', 'Visibility', 'Contributors', 'Profile Reference']
CRITERIA_HEADERS = ['Criterion Reference', 'Profile Reference', 'Criterion Type', 'Selector Kind', 'Selector Value']


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def reference(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,100}', value), 'Use a stable text reference of letters, digits, underscores or hyphens')
    return value


def review(request):
    """Shared structured conversation/workbook contract, before parent binding."""
    require(isinstance(request, dict) and set(request) == {'version','profiles','criteria'} and request['version']=='2', 'CAP workbook/conversation version 2 required')
    profiles=request['profiles'];criteria=request['criteria']
    require(isinstance(profiles,list) and 1<=len(profiles)<=50, 'Supply 1..50 profiles')
    require(isinstance(criteria,list) and len(criteria)<=50, 'At most 50 criteria; no truncation')
    refs=set()
    for p in profiles:
        require(isinstance(p,dict) and set(p)=={'profile_ref','name','description','visibility'}, 'Explicit profile fields required')
        ref=reference(p['profile_ref'])
        require(ref not in refs,'Duplicate profile reference');refs.add(ref)
        intake._text(p['name'],'profile name')
        require(isinstance(p['description'],str), 'Description must be text')
        if p['description']:intake._text(p['description'],'description')
        require(p['visibility'] in ('','Everyone','Contributors only'),'Unknown visibility')
    typed=[];seen=set()
    for row in criteria:
        require(isinstance(row,dict) and set(row)=={'row_ref','profile_ref','type','selector','source'},'Explicit criterion fields required')
        reference(row['row_ref'])
        require(reference(row['profile_ref']) in refs,'Criterion has no matching profile reference')
        # Preserve every input row. Identical semantics require review, not a
        # silently deduplicated write or discarded source row.
        key=digest({k:row[k] for k in ('profile_ref','type','selector')})
        require(key not in seen,'Duplicate criterion intent; review the repeated rows');seen.add(key)
        typed.append({**{k:deepcopy(v) for k,v in row.items() if k!='profile_ref'},'cap_number':row['profile_ref']})
    if typed:intake.plan({'version':'1','criteria':typed})
    return {'status':'review_required','intent':deepcopy(request),'write_eligible':False,'side_effects':[]}


def map_workbook(extracted, *, excluded_sheets):
    """Parse delivered v2 template, accounting for every populated worksheet."""
    require(isinstance(extracted,dict) and extracted.get('reader')=='bounded_ooxml_text'
            and extracted.get('instructions_are_data') is True and extracted.get('write_eligible') is False
            and str(extracted.get('filename','')).lower().endswith(('.xlsx','.xlsm')), 'Use bounded workbook extraction')
    source_hash=extracted.get('sha256')
    require(isinstance(source_hash,str) and re.fullmatch(r'[a-f0-9]{64}',source_hash),'Source hash required')
    units=extracted.get('units');require(isinstance(units,list) and 0<len(units)<=50000,'Invalid workbook units')
    require(isinstance(excluded_sheets,(list,tuple)) and all(isinstance(s,str) for s in excluded_sheets)
            and len(set(excluded_sheets))==len(excluded_sheets),'Explicit distinct excluded worksheets required')
    sheets={}
    for u in units:
        require(isinstance(u,dict) and isinstance(u.get('sheet'),str) and isinstance(u.get('text'),str),'Malformed workbook cell')
        coord=u.get('cell');require(isinstance(coord,str) and re.fullmatch(r'[A-Z]{1,3}[1-9][0-9]{0,6}',coord),'Invalid cell coordinate')
        cells=sheets.setdefault(u['sheet'],{})
        require(coord not in cells,'Duplicate cell coordinate');cells[coord]=u
    required={PROFILES,CRITERIA,VERSION_SHEET}
    require(not required.intersection(excluded_sheets) and required.union(excluded_sheets)==set(sheets), 'Map or explicitly exclude every populated worksheet')
    for sheet in required:
        require(sheet in sheets,'Required worksheet missing')
        for u in sheets[sheet].values():
            require(all(u.get(f) is False for f in ('hidden','merged','formula')),'Review hidden, merged or formula cells before intake')
            require(u.get('storage_type') in {'s','inlineStr','str'},'Use literal text cells; preserve leading zeros')
    version={c:u['text'] for c,u in sheets[VERSION_SHEET].items()}
    require(version=={'A1':'CAP Intake Version','B1':'2'},'Unknown or changed template version metadata')

    def records(sheet, headers):
        rows={}
        for cell,u in sheets[sheet].items():
            m=re.fullmatch(r'([A-Z]+)([1-9][0-9]*)',cell)
            rows.setdefault(int(m[2]),{})[m[1]]=u['text']
        header=rows.pop(1,{})
        require(len(header)==len(headers) and set(header.values())==set(headers),'Missing, duplicate or unknown template headers')
        columns={v:k for k,v in header.items()}
        require(len(rows)<=50,'At most 50 populated rows per input sheet')
        result=[]
        for n,values in sorted(rows.items()):
            require(set(values)<=set(header),'Data beneath unknown column')
            result.append((n,{label:values.get(col,'') for label,col in columns.items()}))
        return result

    profiles=[]
    for n,r in records(PROFILES,PROFILE_HEADERS):
        require(not r['Contributors'],'Move free-text Contributors into reviewed Contributor Criteria rows; do not silently ignore it')
        profiles.append({'profile_ref':r['Profile Reference'],'name':r['Catalog Administration Profile Name'],
                         'description':r['Description'],'visibility':r['Visibility']})
    criteria=[]
    for n,r in records(CRITERIA,CRITERIA_HEADERS):
        criteria.append({'row_ref':r['Criterion Reference'],'profile_ref':r['Profile Reference'],
                         'type':r['Criterion Type'],'selector':{'kind':r['Selector Kind'],'value':r['Selector Value']},
                         'source':{'kind':'file','reference':source_hash+':'+CRITERIA+'!A'+str(n)+':E'+str(n)}})
    result=review({'version':'2','profiles':profiles,'criteria':criteria})
    return {**result,'source_sha256':source_hash,'excluded_sheets':list(excluded_sheets)}


def bind_profiles(reviewed, bindings, *, target, reviewed_mapping_sha256):
    """Bind stable refs to complete verified roots after creation or existing reads.

    No parent recreation and no resolution or submission. Fresh execution preflight
    remains owned by the route returned by the shared typed-intent planner.
    """
    require(digest(reviewed)==reviewed_mapping_sha256,'Reviewed criteria mapping changed')
    require(reviewed.get('status')=='review_required' and reviewed.get('write_eligible') is False,'Reviewed private mapping required')
    checked=review(reviewed['intent']);intent=checked['intent']
    require(isinstance(target,dict) and set(target)=={'name','host'} and all(isinstance(v,str) and v for v in target.values()),'Exact environment target required')
    refs={p['profile_ref'] for p in intent['profiles']}
    require(isinstance(bindings,dict) and set(bindings)==refs,'Bind every profile exactly once')
    numbers={};seen=set()
    for profile in intent['profiles']:
        obs=bindings[profile['profile_ref']]
        require(isinstance(obs,dict) and obs.get('environment')==target['name'] and obs.get('host')==target['host']
                and obs.get('status')=='matched' and obs.get('pagination_completed') is True,'Complete target-bound parent read required')
        matches=obs.get('matches')
        require(isinstance(matches,list) and len(matches)==1 and isinstance(matches[0],dict),'Unique parent required')
        root=matches[0];number=reference(root.get('learningCatalogProfileNumber'))
        require(number not in seen,'Multiple references map to the same CAP; review associations');seen.add(number)
        require(root.get('status')=='ORA_ACTIVE' and root.get('isSystemDefault')=='N','Active non-default parent required')
        require(root.get('name')==profile['name'],'Parent name differs from reviewed profile')
        numbers[profile['profile_ref']]=number
    rows=[{**{k:deepcopy(v) for k,v in r.items() if k!='profile_ref'},'cap_number':numbers[r['profile_ref']]} for r in intent['criteria']]
    result=intake.plan({'version':'1','criteria':rows}) if rows else {'version':'1','status':'no_contributor_intent','criteria':[],'write_eligible':False}
    return {'status':result['status'],'mapping_sha256':reviewed_mapping_sha256,'environment':deepcopy(target),
            'plan':result,'write_eligible':False,'side_effects':[]}


def summarize(reviewed):
    checked=review(reviewed['intent'])['intent']
    return {'status':'review_required','profile_count':len(checked['profiles']),'criterion_count':len(checked['criteria']),
            'mapping_sha256':digest(reviewed),'write_eligible':False}
