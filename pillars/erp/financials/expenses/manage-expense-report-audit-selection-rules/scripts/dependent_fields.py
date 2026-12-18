"""Offline intake policy: no silent clears or ignored dependent inputs."""
import json
from pathlib import Path

def dependencies():
    return json.loads((Path(__file__).resolve().parents[1]/'references/intake-fields.json').read_text())['dependencies']

def issues(record, locations=None):
    result=[]
    for rule in dependencies():
        flag=record.get(rule['flag'])
        for key in rule['fields']:
            present=record.get(key) not in ('',None)
            if flag!='Y' and present:
                result.append({'cell':(locations or {}).get(key,key),'message':key+' is inactive until '+rule['flag']+' is Yes. Leave it blank; saved values are preserved.'})
            if flag=='Y' and key in rule['required_when_yes'] and not present:
                result.append({'cell':(locations or {}).get(key,key),'message':key+' is required when '+rule['flag']+' is Yes.'})
    return result
