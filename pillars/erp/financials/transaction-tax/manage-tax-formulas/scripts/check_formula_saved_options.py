"""Compare saved options from an attributed exact-regime or bound exact-ID read.

Offline only. The routed collector owns authentication, metadata resolution,
complete pagination, identity checks across all owners and receipt truth.
This assessment does not establish the configuration owner, basis or children.
"""
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from urllib.parse import urlsplit

FIELDS = {
    'VolumeDiscountApplFlag': ('volume_discount', 'applyVolumeDiscountFlag'),
    'TransferChargeApplFlag': ('transfer_charge', 'applyTransferChargesFlag'),
    'BaseRateModifier': ('modifier', 'baseRateModifier'),
}


def assess_saved_options(expected, receipt, expected_origin, requested_fields, *, identity_mode='exact_regime'):
    if identity_mode not in ('exact_regime', 'bound_exact_id'):
        raise ValueError('Unknown saved-option identity mode')
    parsed = urlsplit(expected_origin)
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username
            or parsed.password or parsed.path not in ('', '/') or parsed.query or parsed.fragment):
        raise ValueError('A credential-free HTTPS origin is required')
    if receipt.get('origin', '').rstrip('/') != expected_origin.rstrip('/'):
        raise ValueError('Saved-option receipt belongs to a different environment')
    if (expected.get('RegimeTypeFlag') != 'I'
            or not isinstance(expected.get('FormulaCode'), str) or not expected['FormulaCode']
            or not isinstance(expected.get('TaxRegimeCode'), str)
            or (identity_mode == 'exact_regime' and not expected['TaxRegimeCode'])):
        raise ValueError('This route requires an ordinary formula with the selected identity scope')
    if (not requested_fields or len(requested_fields) != len(set(requested_fields))
            or any(field not in FIELDS for field in requested_fields)):
        raise ValueError('Select supported unique saved-option fields')
    if (receipt.get('http_status') != 200 or receipt.get('has_more') is not False
            or type(receipt.get('page_count')) is not int or receipt['page_count'] < 1
            or receipt.get('all_row_identities_consistent') is not True):
        raise ValueError('A complete successful exact-regime read is required')
    regime_id = receipt.get('regime_id')
    if identity_mode == 'exact_regime':
        if not regime_id or receipt.get('equals') != {'regime_id': regime_id}:
            raise ValueError('Read must cover the exact regime across all owners')
    else:
        binding = receipt.get('identity_binding', {})
        formula_id = receipt.get('formula_id')
        if (expected['TaxRegimeCode'] or expected.get('Tax')
                or not isinstance(formula_id, str) or not formula_id
                or receipt.get('equals') != {'formula_id': formula_id}
                or binding.get('method') != 'exact_creation_time_and_unique_ui_match'
                or binding.get('formula_id') != formula_id
                or binding.get('formula_code') != expected['FormulaCode']
                or binding.get('formula_name') != expected.get('FormulaName')
                or binding.get('origin', '').rstrip('/') != expected_origin.rstrip('/')
                or binding.get('locator_complete') is not True
                or binding.get('locator_equals') != {'created': binding.get('created')}
                or type(binding.get('locator_match_count')) is not int
                or binding.get('locator_match_count') != 1
                or type(binding.get('ui_exact_code_match_count')) is not int
                or binding.get('ui_exact_code_match_count') != 1
                or binding.get('ui_configuration_owner') != 'Global configuration owner'
                or expected.get('ContentOwnerPartyTypeCode') != 'GCO'
                or not isinstance(expected.get('CreationDate'), str)
                or not binding.get('locator_metadata_sha256')
                or not binding.get('baseline_sha256')):
            raise ValueError('Exact-ID options require an attributed same-target blank-regime identity binding')
        try:
            for field in ('locator_observed_at', 'ui_observed_at', 'created'):
                timestamp = datetime.fromisoformat(binding[field].replace('Z', '+00:00'))
                if timestamp.tzinfo is None:
                    raise ValueError('Missing timestamp zone')
            source_created = datetime.fromisoformat(expected['CreationDate'].replace('/', '-'))
            saved_created = datetime.fromisoformat(binding['created'].replace('Z', '+00:00'))
            if (saved_created.utcoffset().total_seconds() != 0
                    or source_created.tzinfo is not None
                    or source_created != saved_created.replace(tzinfo=None)):
                raise ValueError('Creation timestamp differs from the native locator source')
        except (KeyError, TypeError, ValueError) as exc:
            raise ValueError('Identity binding requires timezone-aware locator, UI and creation times') from exc
    contract = receipt.get('contract', {})
    required = {'formula_code': 'code', 'regime_id': 'taxRegime.id',
                'regime_code': 'taxRegime.code', 'formula_type': 'typeCode',
                'start': 'effectiveFrom', 'end': 'effectiveTo', 'enabled': 'enabledFlag'}
    required.update({FIELDS[field][0]: FIELDS[field][1] for field in requested_fields})
    if identity_mode == 'bound_exact_id':
        required.update(formula_id='id', formula_name='name', created='timeCreated',
                        tax_code='transactionTax.tax', tax_id='transactionTax.id')
    if (not contract.get('metadataSha256') or not contract.get('metadataEndpoint')
            or any(contract.get('fields', {}).get(k) != v for k, v in required.items())):
        raise ValueError('Missing live saved-option field contract')
    rows = receipt.get('rows')
    if not isinstance(rows, list) or not all(isinstance(row, dict) for row in rows):
        raise ValueError('Selected attributed saved rows are required')
    matches = [row for row in rows if row.get('formula_code') == expected.get('FormulaCode')]
    if len(matches) != 1:
        raise ValueError('Saved formula identity is absent or ambiguous across owners')
    row = matches[0]
    identity = {'regime_id': regime_id, 'regime_code': expected['TaxRegimeCode'],
                'formula_type': expected['FormulaTypeCode'],
                'start': date.fromisoformat(expected['EffectiveFrom'].replace('/', '-')).isoformat(),
                'end': (date.fromisoformat(expected['EffectiveTo'].replace('/', '-')).isoformat()
                        if expected.get('EffectiveTo') else None)}
    if expected.get('EnabledFlag') not in ('Y', 'N'):
        raise ValueError('Expected enabled state must be explicit Y or N')
    identity['enabled'] = expected['EnabledFlag'] == 'Y'
    if identity_mode == 'bound_exact_id':
        if len(rows) != 1:
            raise ValueError('Exact-ID read must return exactly one record')
        identity.update(formula_id=formula_id, formula_name=expected['FormulaName'],
                        created=binding['created'], regime_id=None, regime_code=None,
                        tax_code=None, tax_id=None)
    if any(key not in row or row[key] != value for key, value in identity.items()) or type(row['enabled']) is not bool:
        raise ValueError('Saved identity or lifecycle differs from the expected candidate')
    checks = []
    for field in requested_fields:
        want = expected.get(field)
        if want in (None, ''):
            raise ValueError('Requested option needs an explicit expected native value')
        key = FIELDS[field][0]
        if key not in row:
            checks.append({'field': field, 'status': 'unverified'})
            continue
        actual = row[key]
        if field == 'BaseRateModifier':
            try:
                target, saved = Decimal(str(want)), Decimal(str(actual))
                equal = (not isinstance(actual, bool) and target.is_finite()
                         and saved.is_finite() and target == saved)
            except (InvalidOperation, ValueError):
                equal = False
        else:
            if want not in ('Y', 'N'):
                raise ValueError('Expected option flag must be explicit Y or N')
            equal = type(actual) is bool and actual == (want == 'Y')
        checks.append({'field': field, 'status': 'verified' if equal else 'mismatch',
                       'expected': want, 'observed': actual})
    return {'status': 'verified_options' if all(x['status'] == 'verified' for x in checks) else 'incomplete',
            'method': ('boss_exact_regime_selected_options' if identity_mode == 'exact_regime'
                       else 'boss_bound_exact_id_selected_options'), 'assertions': checks,
            'owner_inferred_from_tax': False,
            'not_proven': ['configuration owner', 'basis', 'compounding children',
                           'unrequested native fields', 'transaction calculation'],
            'evidence_limit': 'Attributed read receipt; this offline helper does not authenticate the collector.'}
