"""Assess an exact-regime, fully paginated BOSS formula read in memory.

The routed caller owns authentication, live contract resolution and truth of
the receipt. This helper makes no network calls and never publishes raw rows.
"""
from urllib.parse import urlsplit


def assess_absence(candidate, lookup, expected_origin):
    """Prove absence across all owners, or stop when owner resolution is needed."""
    origin = urlsplit(expected_origin)
    if (origin.scheme != 'https' or not origin.hostname or origin.username
            or origin.password or origin.path not in ('', '/')
            or origin.query or origin.fragment):
        raise ValueError('A credential-free HTTPS origin is required')
    if lookup.get('origin', '').rstrip('/') != expected_origin.rstrip('/'):
        raise ValueError('Duplicate receipt belongs to a different environment')
    if candidate.get('RegimeTypeFlag') != 'I':
        raise ValueError('Only the declared ordinary formula scope is supported')
    regime = candidate.get('TaxRegimeCode')
    code = candidate.get('FormulaCode')
    if not isinstance(regime, str) or not regime or not isinstance(code, str) or not code:
        raise ValueError('This bounded route requires an explicit regime and formula code')
    if (lookup.get('http_status') != 200 or lookup.get('has_more') is not False
            or type(lookup.get('page_count')) is not int or lookup['page_count'] < 1):
        raise ValueError('A successful complete paginated read is required')
    if not lookup.get('regime_id') or lookup.get('regime_code') != regime:
        raise ValueError('Exact verified parent regime is missing or mismatched')
    required_fields = {'formula_code': 'code', 'regime_id': 'taxRegime.id',
                       'regime_code': 'taxRegime.code'}
    contract = lookup.get('contract', {})
    fields = contract.get('fields', {})
    if any(fields.get(k) != v for k, v in required_fields.items()):
        raise ValueError('Missing declared formula response-field contract')
    if not contract.get('metadataSha256') or not contract.get('metadataEndpoint'):
        raise ValueError('Live instance contract provenance is required')
    if lookup.get('equals') != {'regime_id': lookup['regime_id']}:
        raise ValueError('Read must cover the whole exact regime, without tax/type/date restrictions')
    rows = lookup.get('rows')
    if not isinstance(rows, list):
        raise ValueError('Complete in-memory rows are required')
    matches = []
    for row in rows:
        if (not isinstance(row, dict) or row.get('regime_id') != lookup['regime_id']
                or row.get('regime_code') != regime
                or not isinstance(row.get('formula_code'), str) or not row['formula_code']):
            raise ValueError('Returned row has a missing code or inconsistent regime identity')
        if row['formula_code'] == code:
            matches.append(row)
    return {
        'status': 'clear' if not matches else 'blocked',
        'method': 'boss_exact_regime_all_pages_local_code_comparison',
        'origin': expected_origin.rstrip('/'), 'formula_code': code,
        'regime_code': regime, 'regime_id': lookup['regime_id'],
        'rows_examined': len(rows), 'same_code_matches_all_owners': len(matches),
        'reason': ('No matching code exists in this exact regime across any owner; '
                   'therefore the requested owner cannot have that code here.' if not matches else
                   'Same code exists in this regime. Formula owner is not projected; '
                   'resolve the complete owner/key before classifying duplicate or update. Creation stopped.'),
        'owner_inferred_from_tax': False,
        'not_proven': ['absence in other regimes', 'generic formula absence',
                       'formula update semantics', 'saved formula values'],
    }
