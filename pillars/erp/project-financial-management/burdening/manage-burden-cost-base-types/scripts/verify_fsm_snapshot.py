"""Task-owned, offline full native snapshot drift guard. No framework imports."""
import argparse,csv,datetime,hashlib,io,json,sys,zipfile
from pathlib import Path

MEMBERS={'FND_APP_STANDARD_LOOKUP.csv':'LookupType','ORA_FND_APP_STANDARD_LOOKUP_CODE.csv':'LookupCode'}
def snapshot(path):
    with zipfile.ZipFile(path) as archive:
        if len(archive.namelist())!=len(set(archive.namelist())):raise ValueError('Duplicate ZIP members')
        result={}
        for member,key in MEMBERS.items():
            reader=csv.DictReader(io.StringIO(archive.read(member).decode('utf-8-sig'),newline=''),strict=True)
            header=reader.fieldnames
            if not header or len(header)!=len(set(header)) or key not in header:raise ValueError('Invalid native header')
            rows={}
            for row in reader:
                if None in row or any(v is None for v in row.values()):raise ValueError('Malformed native row')
                identity=row[key]
                if not identity or identity in rows:raise ValueError('Missing or duplicate native identity')
                rows[identity]=row
            result[member]={'header':header,'rows':rows}
        return result

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--prepared-baseline',required=True,type=Path)
    p.add_argument('--current-baseline',required=True,type=Path)
    p.add_argument('--output',type=Path)
    args=p.parse_args()
    try:
        before=snapshot(args.prepared_baseline);current=snapshot(args.current_baseline);changes=[]
        for member in MEMBERS:
            b,c=before[member],current[member]
            if b['header']!=c['header']:changes.append({'member':member,'change':'schema'})
            for key in sorted(set(b['rows'])|set(c['rows'])):
                old,new=b['rows'].get(key),c['rows'].get(key)
                if old!=new:
                    changes.append({'member':member,'identity':key,'change':'added' if old is None else 'removed' if new is None else 'modified','fields':sorted(k for k in set(old or {})|set(new or {}) if (old or {}).get(k)!=(new or {}).get(k))})
        result={'status':'blocked' if changes else 'snapshot_matches','stage':'full_native_drift_gate','checked_at':datetime.datetime.now(datetime.timezone.utc).isoformat(),'prepared_baseline_sha256':hashlib.sha256(args.prepared_baseline.read_bytes()).hexdigest(),'current_baseline_sha256':hashlib.sha256(args.current_baseline.read_bytes()).hexdigest(),'changes':changes,'next_action':'Cancel pending preview; independently reacquire a setup-data baseline and reconstruct an original candidate from business requests; rerun all validation.' if changes else 'Snapshot comparison only; owning workflow must still validate target/task/freshness, candidate, approval and execution. This is not import readiness or an atomic lock.'}
    except (ValueError,KeyError,OSError,zipfile.BadZipFile,csv.Error,UnicodeError) as exc:
        result={'status':'blocked','stage':'full_native_drift_gate','error':str(exc)}
    content=json.dumps(result,indent=2)+'\n'
    if args.output:
        with args.output.open('x') as out:out.write(content)
    print(content,end='');return 2 if result['status']=='blocked' else 0
if __name__=='__main__':sys.exit(main())
