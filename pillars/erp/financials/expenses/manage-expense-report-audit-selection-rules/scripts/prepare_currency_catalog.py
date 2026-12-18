"""Prepare an offline currency catalog from complete, core-client GET responses."""
from datetime import datetime, timezone
from pathlib import Path
import argparse
import hashlib
import json
from fsm_task_adapter import read_input_bytes

TASK = 'EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES'


def normalize(pages, environment, captured_at):
    if not environment or not pages:
        raise ValueError('Environment and at least one response page are required.')
    instant=datetime.fromisoformat(captured_at.replace('Z','+00:00'))
    if not 0 <= (datetime.now(timezone.utc)-instant).total_seconds() <= 3600:
        raise ValueError('Response pages must have been captured within one hour.')
    expected=0;seen=set();currencies=[];source_pages=[]
    for index,(evidence,page) in enumerate(pages):
        if not isinstance(page,dict):
            raise ValueError('Currency response page must be a JSON object.')
        items=page.get('items');count=page.get('count');more=page.get('hasMore')
        if (not isinstance(items,list) or type(count) is not int or count!=len(items)
                or type(more) is not bool or page.get('offset')!=expected
                or (more and not count) or more!=(index<len(pages)-1)):
            raise ValueError('Incomplete, out-of-order or inconsistent currency pagination.')
        source_pages.append(evidence)
        for row in items:
            if not isinstance(row,dict):
                raise ValueError('Currency response rows must be JSON objects.')
            code=row.get('CurrencyCode');name=row.get('Name')
            if (not isinstance(code,str) or not code or len(code)>15 or code in seen
                    or not isinstance(name,str) or not name or len(name)>80
                    or any(ord(c)<32 for c in code+name)
                    or row.get('CurrencyFlag') not in ('Y','N')
                    or row.get('EnabledFlag') not in ('Y','N')):
                raise ValueError('Currency rows require unique codes, names and explicit Y/N flags.')
            seen.add(code)
            if row['CurrencyFlag']=='Y' and row['EnabledFlag']=='Y':
                currencies.append({'code':code,'name':name,'currency_flag':'Y','enabled_flag':'Y','evidence':evidence+'#'+code})
        expected+=count
    if not currencies or len(currencies)>=5000:
        raise ValueError('No qualified currency choices, or provider completeness limit reached.')
    return {'task_code':TASK,'environment':environment,'complete':True,'captured_at':captured_at,
            'currency_filters':{'currency_flag':'Y','enabled_flag':'Y'},'currencies':currencies,
            'source':{'raw_pages':source_pages,'raw_count':expected,'eligible_count':len(currencies),
                      'endpoint':'/fscmRestApi/resources/11.13.18.05/currenciesLOV',
                      'finder':'CurrencyCodeAllRowsFinder','ordering_boundary':'Workbook sorts by code; target GL preference ordering is not asserted.'}}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root',type=Path,required=True)
    parser.add_argument('--environment',required=True)
    parser.add_argument('--page',type=Path,action='append',required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args();project=args.project_root.absolute();root=project.resolve();output=args.output.absolute()
    try:
        if any(path.is_symlink() for path in (project,*project.parents)):
            raise ValueError('Project roots and ancestors must not be directory links; select the canonical project path.')
        if project.is_symlink() or '..' in project.parts or not root.is_dir() or output.exists() or output.is_symlink() or not output.resolve().is_relative_to(root/'artifacts'):
            raise ValueError('Use a new catalog output under the selected project artifacts folder.')
        for ancestor in [output.parent,*output.parent.parents]:
            if ancestor.is_symlink():raise ValueError('Linked output folders are unsupported.')
        pages=[];timestamps=[];hashes={}
        for candidate in args.page:
            if candidate.is_symlink() or not candidate.resolve().is_relative_to(root/'exports') or candidate.stat().st_nlink!=1:
                raise ValueError('Response pages must be regular files under the selected project exports folder.')
            data=read_input_bytes(candidate);relative=candidate.resolve().relative_to(root).as_posix()
            pages.append((relative,json.loads(data)));timestamps.append(candidate.stat().st_mtime)
            hashes[relative]=hashlib.sha256(data).hexdigest()
        captured=datetime.fromtimestamp(min(timestamps),timezone.utc).isoformat()
        catalog=normalize(pages,args.environment,captured);catalog['source']['page_sha256']=hashes
        output.parent.mkdir(parents=True,exist_ok=True)
        with output.open('x') as handle:json.dump(catalog,handle,indent=2);handle.write('\n')
        print(json.dumps({'status':'prepared','raw_count':catalog['source']['raw_count'],'currency_choices':len(catalog['currencies'])}))
    except (OSError,ValueError,TypeError,KeyError) as exc:
        print(json.dumps({'status':'blocked','message':str(exc)}));return 2
    return 0


if __name__=='__main__':raise SystemExit(main())
