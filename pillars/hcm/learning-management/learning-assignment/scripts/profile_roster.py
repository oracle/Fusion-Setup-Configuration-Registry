"""Resolve extracted roster rows through the declared scoped person reader.

All values, sources and candidate sets stay private in memory. The callback must
be the workflow-selected Learning Audience lookup/select adapter; this module
neither chooses another privilege nor performs transport. FILE stays FILE.
"""
from collections import Counter
from copy import deepcopy
import hashlib
import json

import person_list_attachment as attachment
import profile_intake as intake

KINDS=frozenset({'person_id','person_number','email','full_name','partial_name'})

def _digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


def read_roster_xlsx(content, *, sheet, source='roster.xlsx'):
    if not isinstance(sheet,str) or not sheet:raise ValueError('Select the roster sheet explicitly')
    result=intake.read_xlsx(content,source=source,table_sheets={sheet},require_profile_reference=False)
    tables=[t for t in result['tables'] if t['sheet']==sheet]
    if not tables:raise intake.IntakeError('ROSTER_SHEET_UNREADABLE')
    return {'records':tables[0]['records'],
            'findings':[f for f in result['findings'] if f.get('sheet')==sheet]}


def normalize_roster(records, *, column, identifier_kind, resolve_person, extraction_findings=()):
    """Retain all rows and all failures; never return a partial submission file.

    records use {fields, source} from an authorized extraction. Identifier kind
    and column are explicit; numeric cells are not guessed as IDs or numbers.
    Name ambiguity returns the owner's unchanged private candidate set. Explicit
    candidate selection uses the owning select adapter, followed by a fresh ID
    validation, before the host supplies a corrected selected-ID row.
    """
    if identifier_kind not in KINDS or not isinstance(column,str) or not column:
        raise ValueError('Select an explicit roster column and identifier kind')
    if not isinstance(records,(list,tuple)) or not records or len(records)>10000:
        raise ValueError('Supply a nonempty bounded captured roster')
    original=deepcopy(list(records)); resolved=[]; issues=[]; candidates=[]
    for position,record in enumerate(original,1):
        source=record.get('source')
        value=record.get('fields',{}).get(column)
        blocked=[f for f in extraction_findings if source and
                 f.get('file',source.get('file'))==source.get('file') and
                 f.get('sheet',source.get('sheet'))==source.get('sheet') and
                 f.get('row',source.get('row'))==source.get('row')]
        if blocked:
            issues.append({'position':position,'code':'ROSTER_EXTRACTION_ERROR','failure_class':'input_validation'});continue
        if not source or not isinstance(value,str) or not value.strip():
            issues.append({'position':position,'code':'ROSTER_INPUT_REQUIRED','failure_class':'input_validation'});continue
        value=value.strip()
        try:
            result=resolve_person({'kind':identifier_kind,'value':value})
            if result.get('status')!='resolved':
                # Retain the versioned owner candidate set for explicit selection.
                candidates.append({'position':position,'source':source,'owner_result':deepcopy(result)})
                issues.append({'position':position,'code':'ROSTER_SELECTION_REQUIRED','failure_class':'input_validation'});continue
            person=result['person'];person_id=person.get('PersonId');number=person.get('PersonNumber')
            if not attachment._id(person_id) or not isinstance(number,str) or not attachment.NUMBER.fullmatch(number):
                raise ValueError()
            matching_field={'person_id':'PersonId','person_number':'PersonNumber','email':'WorkEmailAddress','full_name':'DisplayName'}.get(identifier_kind)
            if identifier_kind=='partial_name':
                raise ValueError() # Always use the owner's explicit candidate selection.
            if matching_field=='PersonId':
                if not attachment._id(value) or int(value)!=int(person_id):raise ValueError()
            elif person.get(matching_field)!=value:raise ValueError()
            fresh=resolve_person({'kind':'person_id','value':str(person_id)})
            if (fresh.get('status')!='resolved' or str(fresh['person'].get('PersonId'))!=str(person_id)
                    or fresh['person'].get('PersonNumber')!=number):raise ValueError()
            if identifier_kind=='email' and fresh['person'].get('WorkEmailAddress')!=value:raise ValueError()
            resolved.append({'position':position,'source':source,'person_id':str(int(person_id)),
                             'person_number':number,'display_name':fresh['person'].get('DisplayName')})
        except Exception as error:
            issues.append({'position':position,'code':'ROSTER_RESOLUTION_FAILED',
                           'failure_class':attachment.OWNER_FAILURE_CLASSES.get(getattr(error,'code',None),'input_validation')})
    by_id={};by_number={}
    for row in resolved:
        pid,number=row['person_id'],row['person_number']
        if by_id.get(pid,number)!=number or by_number.get(number,pid)!=pid:
            issues.append({'position':row['position'],'code':'ROSTER_IDENTITY_COLLISION','failure_class':'input_validation'})
        by_id[pid]=number;by_number[number]=pid
    counts=Counter(r['person_id'] for r in resolved)
    source_digest=_digest(original)
    return {'status':'Needs input' if issues else 'Resolved','source_records':original,
            'source_digest':source_digest,'resolution_digest':_digest({'source_digest':source_digest,'people':resolved}),
            'people':resolved,'issues':issues,'candidates':candidates,
            'summary':{'entries':len(original),'resolved_entries':len(resolved),'unique_people':len(counts),
                       'duplicate_entries':sum(n-1 for n in counts.values()),'unresolved_entries':len(original)-len(resolved)}}


def prepare_file_roster(normalized, *, resolve_person, filename='person-list.txt'):
    """Reuse the released single-FILE mapper and its exact capture/readback checks.

    Call only after explicit correction/subset review produces a fully resolved
    source. The original requested audience method must already be FILE. This
    function never converts a dynamic criterion or Person audience into FILE.
    """
    if normalized.get('status')!='Resolved' or normalized.get('issues') or not normalized.get('people'):
        raise ValueError('Resolve every approved roster row before file preparation')
    current=hashlib.sha256(json.dumps(normalized['source_records'],sort_keys=True,ensure_ascii=False).encode()).hexdigest()
    if current!=normalized['source_digest']:raise ValueError('Source changed; repeat roster resolution')
    if _digest({'source_digest':current,'people':normalized['people']})!=normalized.get('resolution_digest'):
        raise ValueError('Resolved roster changed; repeat resolution')
    content=('\n'.join(p['person_number'] for p in normalized['people'])+'\n').encode('ascii')
    prepared=attachment.prepare_person_attachment(content,identifier_kind='person_number',
                    resolve_person=resolve_person,filename=filename)
    expected=tuple((p['person_id'],p['person_number']) for p in normalized['people'])
    if prepared['expected_people']!=expected:raise ValueError('Identity changed during preparation; resolve again')
    prepared['roster_source_digest']=normalized['source_digest']
    return prepared
