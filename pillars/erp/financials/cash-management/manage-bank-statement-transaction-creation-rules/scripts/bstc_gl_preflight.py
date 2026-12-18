"""Bind BSTC requested account values to existing-only lookup evidence.

This offline guard cannot authenticate caller-supplied evidence. The owning
workflow must acquire and retain the observations through declared core routes.
No successful local check qualifies FSM persistence or authorizes an import.
"""
from datetime import date, datetime, timedelta, timezone

from bstc_account_snapshot import Segment, normalize_snapshot
from bstc_existing_account import AccountCheckError, Context, existing_account, parse_segments

GL_FIELDS = ('GlCashSegments', 'GlOffsetSegments')


def validate_operation_accounts(blueprint, *, baseline_rows, baseline_sha256, environment):
    """Check requested GL values and accounts affected by a ledger change.

    Contexts are bound to the exact baseline, operation, ledger, COA and current
    observation window. Eligibility is checked for the explicit business date.
    A generic satisfied-prerequisite assertion never substitutes for this guard.
    """
    records = blueprint.get('glAccountEvidence', [])
    if not isinstance(records, list):
        raise AccountCheckError('GL account evidence must be an array.')
    indexed = {}
    for record in records:
        if (not isinstance(record, dict) or set(record) != {
                'operationId', 'context', 'definitions', 'pages', 'ledger', 'observedAt'}
                or not isinstance(record['operationId'], str) or not record['operationId']
                or record['operationId'] in indexed):
            raise AccountCheckError('Invalid or duplicate GL evidence operation binding.')
        indexed[record['operationId']] = record
    used = set()
    for operation in blueprint['operations']:
        if operation['entity'] != 'CE_CASHFLOW_MAPPING_RULE':
            continue
        values = operation['values']
        row = next((r for r in baseline_rows if r['RuleName'] == operation['targetKey']['RuleName']), {})
        effective = {**row, **operation['targetKey'], **values}
        required = [field for field in GL_FIELDS if effective.get(field)
                    and (field in values or 'LedgerName' in values)]
        if not required:
            continue
        record = indexed.get(operation['id'])
        if record is None:
            raise AccountCheckError('Requested GL values require baseline-bound existing-account evidence.')
        used.add(operation['id'])
        raw = record['context']
        if not isinstance(raw, dict) or set(raw) != {
                'environment', 'principal', 'ledger_name', 'ledger_id', 'coa_id',
                'baseline_sha256', 'physical_fields', 'as_of'}:
            raise AccountCheckError('Incomplete GL context binding.')
        if (not isinstance(raw['physical_fields'], list)
                or not isinstance(record['definitions'], list)
                or not isinstance(record['pages'], list)
                or not isinstance(blueprint.get('resolvedScope'), dict)):
            raise AccountCheckError('Malformed GL evidence arrays or resolved scope.')
        try:
            context = Context(**{**raw, 'physical_fields': tuple(raw['physical_fields']),
                                  'as_of': date.fromisoformat(raw['as_of'])})
            seen = datetime.fromisoformat(record['observedAt'])
        except (TypeError, ValueError):
            raise AccountCheckError('Malformed GL context or observation time.') from None
        context.validate()
        now = datetime.now(timezone.utc)
        if (seen.utcoffset() is None or not now - timedelta(hours=24) <= seen <= now + timedelta(minutes=5)
                or abs((context.as_of - now.date()).days) > 1
                or context.as_of.isoformat() != blueprint.get('resolvedScope', {}).get('businessDate')):
            raise AccountCheckError('GL evidence must be current and bind the selected business eligibility date.')
        if (context.environment != environment or context.baseline_sha256 != baseline_sha256
                or context.ledger_name != effective.get('LedgerName')
                or context.principal != blueprint['resolvedScope'].get('executor')):
            raise AccountCheckError('GL evidence differs from the exact baseline, environment, selected executor or effective ledger.')
        ledger = record['ledger']
        if (not isinstance(ledger, dict) or ledger.get('Name') != context.ledger_name
                or str(ledger.get('LedgerId')) != context.ledger_id
                or str(ledger.get('ChartOfAccountsId')) != context.coa_id):
            raise AccountCheckError('GL ledger lookup does not bind the selected ledger and COA.')
        try:
            definitions = tuple(Segment(**item) for item in record['definitions'])
            pages = tuple(record['pages'])
        except (TypeError, ValueError):
            raise AccountCheckError('Malformed GL segment definitions or lookup pages.') from None
        snapshot = normalize_snapshot(context=context, definitions=definitions, pages=pages)
        for field in required:
            existing_account(context, parse_segments(effective[field]), snapshot)
    if set(indexed) != used:
        raise AccountCheckError('GL evidence contains an unrelated or unused operation binding.')
