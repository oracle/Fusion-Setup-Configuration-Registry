"""Verify label PATCH persistence and preservation from independent captured reads."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

from prepare_workbook_candidate import captured_parent, digest
from workbook_intake import require, TASK, TYPE

AUDIT = {'CreatedBy','CreationDate','LastUpdateDate','LastUpdateLogin','LastUpdatedBy'}


def verify(before_path, after_path, body_path):
    before,after = [json.loads(Path(p).read_text()) for p in (before_path,after_path)]
    body = json.loads(Path(body_path).read_text())
    require(isinstance(body,dict) and body and set(body)<={'Meaning','Description'}, 'Invalid approved label payload')
    require(before['environment']==after['environment'] and before['base_url']==after['base_url']
            and before['task_code']==after['task_code']==TASK, 'Readback identity mismatch')
    for data in (before,after):
        age=(datetime.now(timezone.utc)-datetime.fromisoformat(data['captured_at'].replace('Z','+00:00'))).total_seconds()
        require(0<=age<=3600, 'Readback evidence is stale')
        for name in ('type','sets','codes'):
            check=data['checks'][name]
            require(check['status']=='succeeded' and check['complete'] is True and check['has_more'] is False, 'Incomplete readback')
        require(data['checks']['codes'].get('set_aware') is True, 'Readback lacks set identity')
    old = captured_parent(before,before['base_url'])
    new = captured_parent(after,after['base_url'])
    require(old['LookupType']==new['LookupType']==TYPE and old['ViewApplicationId']==new['ViewApplicationId'], 'Parent changed identity')
    differences=[]
    for field,value in body.items():
        if new.get(field)!=value:differences.append('Requested label did not persist: '+field)
    preserved = set(old)-AUDIT-{'links','@context'}-set(body)
    for field in sorted(preserved):
        if field not in new or new[field]!=old[field]:differences.append('Unrequested parent attribute changed: '+field)
    keys=('LookupType','LookupCode','ViewApplicationId','SetCode','SetId')
    def codes(data):
        result={}
        for row in data['checks']['codes']['rows']:
            key=tuple(str(row[k]) for k in keys)
            require(key not in result, 'Duplicate readback code identity')
            result[key]={k:v for k,v in row.items() if k not in AUDIT}
        return result
    old_codes,new_codes=codes(before),codes(after)
    if old_codes!=new_codes:differences.append('Code population or non-audit values changed during label recovery')
    return dict(status='PASS' if not differences else 'FAIL',environment=after['environment'],
                lookup_type=TYPE,view_application_id=new['ViewApplicationId'],verified_labels=body,
                preserved_parent_fields=sorted(preserved),preserved_code_count=len(old_codes),issues=differences,
                evidence=[dict(path=str(Path(p).resolve()),sha256=digest(p)) for p in (before_path,after_path,body_path)])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('before','after','payload','output'):parser.add_argument('--'+name,type=Path,required=True)
    a=parser.parse_args()
    try:
        require(not a.output.exists(),'Readback report already exists')
        result=verify(a.before,a.after,a.payload)
        with a.output.open('x') as stream:stream.write(json.dumps(result,indent=2)+'\n')
        print(json.dumps(dict(status=result['status'],preserved_code_count=result['preserved_code_count'],report=str(a.output))))
        return 0 if result['status']=='PASS' else 2
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps(dict(status='BLOCKED',message=str(exc))));return 2


if __name__=='__main__':raise SystemExit(main())
