"""Offline display/code resolution using reviewed product choices and fresh catalogs."""
from datetime import datetime, timezone
import json
from pathlib import Path
from fsm_task_adapter import read_input_bytes

ROOT = Path(__file__).resolve().parents[1]
TASK_CODE = 'EXM_MANAGE_EXPENSE_REPORT_AUDIT_RULES'


def contracts():
    return json.loads((ROOT/'references/ui-lov-contracts.json').read_text())


def load_catalog(path, environment):
    data=json.loads(read_input_bytes(Path(path)).decode('utf-8'))
    if not isinstance(data,dict):
        raise ValueError('Reference catalog must be a JSON object.')
    if not environment or data.get('environment')!=environment or data.get('task_code')!=TASK_CODE or data.get('complete') is not True:
        raise ValueError('Reference catalog must match the selected environment/task and be complete.')
    try:
        captured_at=data['captured_at']
        if not isinstance(captured_at,str):
            raise ValueError('captured_at must be text.')
        timestamp=datetime.fromisoformat(captured_at.replace('Z','+00:00'))
        age=(datetime.now(timezone.utc)-timestamp).total_seconds()
    except (KeyError, TypeError, ValueError):
        raise ValueError('Reference catalog needs a valid timezone-aware capture time.')
    if not 0<=age<=3600:
        raise ValueError('Reference catalog must be captured within the last hour.')
    if data.get('currency_filters')!=contracts()['currency']['required_filters']:
        raise ValueError('Currency catalog must attest the UI monetary/enabled filters.')
    currencies=data.get('currencies')
    if not isinstance(currencies,list) or len(currencies)>=5000:
        raise ValueError('Currency catalog is missing or reaches the provider row limit; completeness is unresolved.')
    seen=set()
    for row in currencies:
        if (not isinstance(row,dict) or not isinstance(row.get('code'),str) or not row['code'] or len(row['code'])>15
                or row['code'] in seen or not isinstance(row.get('name',row.get('label')),str)
                or not row.get('evidence') or row.get('currency_flag')!='Y' or row.get('enabled_flag')!='Y'):
            raise ValueError('Each currency needs a unique code/name, source evidence and both UI flags Y.')
        seen.add(row['code'])
    statuses=data.get('employment_statuses')
    if statuses is not None:
        seed_codes={r['code'] for r in contracts()['employment_status']['choices']}
        if (not isinstance(statuses,list) or any(not isinstance(r,dict) for r in statuses) or len({r.get('code') for r in statuses})!=len(statuses)
                or any(r.get('code') not in seed_codes or not isinstance(r.get('label'),str) or not r['label'] or not r.get('evidence') for r in statuses)):
            raise ValueError('Employment statuses must use verified product seed codes and unique labels/codes.')
    return data


def status_choices(catalog=None):
    if catalog is not None and 'employment_statuses' in catalog:
        return catalog['employment_statuses']
    return contracts()['employment_status']['choices']


def normalize_status(value,catalog=None):
    seed=contracts()['employment_status']['choices']
    choices=status_choices(catalog)
    permitted={r['code'] for r in choices}
    if value in permitted:
        return value
    matches={r['code'] for r in [*choices,*seed] if r['code'] in permitted and r['label'].casefold()==str(value).casefold()}
    if len(matches)!=1:
        raise ValueError('Choose an unambiguous Employment Status label or exact code from the reference choices.')
    return matches.pop()


def normalize_currency(value,catalog=None):
    if catalog is None:
        import re
        if re.fullmatch(r'[A-Z][A-Z0-9]{0,14}',str(value)):
            return value  # Identity only; environment existence/filter qualification remains a separate gate.
        raise ValueError('A code - name Currency choice requires a fresh verified reference catalog.')
    choices=catalog['currencies']
    matches={r['code'] for r in choices if value==r['code'] or str(value).casefold()==(r['code']+' - '+r.get('name',r.get('label'))).casefold()}
    if len(matches)!=1:
        raise ValueError('Currency is absent or ambiguous in the complete UI-filtered reference catalog.')
    return matches.pop()
