#!/usr/bin/env python3
"""Offline validation of captured REST + fresh FSM WHT event evidence. No writes/network."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import unquote, urlsplit
import fsm_task_adapter as adapter

ENDPOINT = '/fscmRestApi/resources/11.13.18.05/accountingEventClassesLOV'
# SRC-COTO-WHT-HELP-26D documents these WHT processing options, not arbitrary SLA events.
WHT_EVENTS = {'PREPAYMENT INVOICES': 'Prepayment Invoices', 'STANDARD INVOICES': 'Standard Invoices'}

def validate(evidence, baseline, origin, application, entity, event, mode, now=None):
    errors = []
    def require(ok, message):
        if not ok:
            errors.append(message)
    try:
        u = urlsplit(origin)
        require(u.scheme == 'https' and bool(u.hostname) and not u.username and not u.password and u.path in ('', '/') and not u.query and not u.fragment, 'Invalid selected HTTPS origin')
        require(mode == 'W' and application == '200' and entity == 'AP_INVOICES' and event in WHT_EVENTS, 'No source-backed WHT event contract for requested tuple')
        baseline = Path(baseline)
        digest = hashlib.sha256(baseline.read_bytes()).hexdigest()
        require(evidence.get('baselineSha256') == digest, 'Baseline binding mismatch')
        expected = {'applicationId': application, 'entityCode': entity, 'eventClassCode': event, 'taxMode': mode}
        require(evidence.get('context') == expected, 'Request-context mismatch')
        require(evidence.get('environmentOrigin') == origin.rstrip('/'), 'Environment mismatch')
        require(evidence.get('sourceKind') == 'REST' and evidence.get('endpoint') == ENDPOINT, 'Only declared REST evidence accepted; UI receipts prohibited')
        require(evidence.get('finder') == f'PrimaryKey;ApplicationId={application},EventClassCode={event}', 'Finder mismatch')
        require(evidence.get('httpStatus') == 200, 'REST reference unavailable')
        captured = datetime.fromisoformat(evidence['capturedAt'].replace('Z', '+00:00'))
        age = ((now or datetime.now(timezone.utc)) - captured).total_seconds()
        require(0 <= age <= 1800, 'Stale or future reference evidence; refresh before preview')
        response = evidence['response']
        require(response.get('hasMore') is False and response.get('count') == 1 and response.get('offset') == 0, 'Incomplete or non-unique event result')
        items = response.get('items')
        require(isinstance(items, list) and len(items) == 1, 'Missing or ambiguous event result')
        if isinstance(items, list) and len(items) == 1:
            row = items[0]
            require(str(row.get('ApplicationId')) == application and row.get('EventClassCode') == event, 'Returned event does not match request')
            require(row.get('EventClassName') == WHT_EVENTS.get(event), 'Unverified event label/code mapping')
            # Native advertised composite key independently carries the SLA entity.
            key = unquote(row.get('@context', {}).get('key', '')).split(',')
            require(key == [application, entity, event], 'Returned entity/context key mismatch')
        package = adapter._read_package(baseline, adapter._load_contract(adapter._default_contract_path()))
        meta_origin = (u.hostname or '').split('.')[0].lower()
        require(package.metadata['ProcessEnv'].lower() == meta_origin, 'FSM environment mismatch')
        require(any(str(r.get('ApplicationId')) == application and r.get('EntityCode') == entity and r.get('EventClassCode') == event and r.get('IndirectTaxOrWhtFlag') == mode for rows in package.rows.values() for r in rows), 'No current FSM corroboration of requested tax-mode tuple')
    except (ValueError, TypeError, KeyError, OSError, AttributeError) as exc:
        errors.append('Invalid reference evidence or baseline: ' + str(exc))
    return {'status': 'BLOCKED' if errors else 'PASS', 'errors': errors,
            'scope': 'REST identity + documented AP WHT domain + fresh FSM corroboration',
            'nativeImportValidated': False, 'submit': False}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    for name in ('evidence', 'baseline', 'origin', 'application', 'entity', 'event', 'mode'):
        p.add_argument('--' + name, required=True)
    a = p.parse_args()
    try:
        result = validate(json.loads(Path(a.evidence).read_text()), a.baseline, a.origin, a.application, a.entity, a.event, a.mode)
    except (OSError, ValueError):
        result = {'status': 'BLOCKED', 'errors': ['Unreadable reference evidence'], 'submit': False}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 1

if __name__ == '__main__':
    raise SystemExit(main())
