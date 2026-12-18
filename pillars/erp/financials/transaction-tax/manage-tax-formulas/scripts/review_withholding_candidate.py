"""Source-bound review for one GCO withholding Line Amount create, offline only.

This does not cover migrated withholding groups, compounding, other owners,
updates, or saved-state verification. Live dependency/code/absence checks and
the core loader's approval remain separate.
"""
from datetime import date
import hashlib

from review_formula_export import (
    HEADER, DETAIL, TRANSLATION, KEYS, SPECIAL_ADJUSTMENT_FLAGS,
    parse_archive, review,
)

AUDIT = ('LastUpdateLogin', 'LastUpdateDate', 'LastUpdatedBy', 'CreationDate',
         'CreatedBy', 'ProgramAppName', 'ProgramName')
CHANGES = {'FormulaCode', 'FormulaName', 'FormulaDescription',
           'EffectiveFrom', 'EffectiveTo'}


def review_withholding_candidate(template, source, candidate, contract, lookups,
                                 *, source_code, source_sha256, changes):
    if hashlib.sha256(source).hexdigest() != source_sha256:
        raise ValueError('Withholding source hash differs from selected evidence')
    # The ordinary reviewer supplies package/type/linkage checks. W deferral
    # is retained there; only this explicitly bounded branch evaluates W.
    review(template, source, contract, lookups)
    shape = review(template, candidate, contract, lookups)
    _, original, _ = parse_archive(source)
    _, proposed, _ = parse_archive(candidate)
    selected = [r for r in original[HEADER] if r['FormulaCode'] == source_code]
    if len(selected) != 1 or len(proposed[HEADER]) != 1:
        raise ValueError('Select exactly one source and one new withholding header')
    old, new = selected[0], proposed[HEADER][0]
    for row in (old, new):
        if (row['RegimeTypeFlag'] != 'W'
                or row['FormulaTypeCode'] != 'TAXABLE_BASIS'
                or row['TaxableBasisTypeCode'] != 'LINE_AMOUNT'
                or row['ContentOwnerPartyTypeCode'] != 'GCO'
                or row['ContentOwnerPartyId'] != '-99'
                or row['ContentOwnerPartyNumber']
                or row['RecordTypeCode'] != 'USER_DEFINED'
                or row['EnabledFlag'] != 'Y'
                or not row['TaxRegimeCode'] or not row['Tax']):
            raise ValueError('Outside the source-backed W/GCO/Line Amount create scope')
        if any(row[k] not in ('Y', 'N') for k in SPECIAL_ADJUSTMENT_FLAGS):
            raise ValueError('Preserve explicit source-backed native Y/N flags')
    key = tuple(old[k] for k in KEYS)
    if any(tuple(d['ZX_TAX_FORMULA.' + k] for k in KEYS) == key
           for d in original[DETAIL]) or proposed[DETAIL]:
        raise ValueError('Withholding compounding requires a separate contract')
    if set(changes) != CHANGES or not new['FormulaCode'] or new['FormulaCode'] == source_code:
        raise ValueError('Explicit new identity, names and dates are required')
    if len(new['FormulaCode']) > 30 or not new['FormulaName'] or len(new['FormulaName']) > 80:
        raise ValueError('Invalid new formula code or name')
    start = date.fromisoformat(new['EffectiveFrom'].replace('/', '-'))
    if new['EffectiveTo'] and date.fromisoformat(new['EffectiveTo'].replace('/', '-')) < start:
        raise ValueError('End date precedes start date')
    for field in old:
        expected = changes[field] if field in changes else '' if field in AUDIT else old[field]
        if new[field] != expected:
            raise ValueError('Unapproved withholding field change: ' + field)
    codes = {k: {v['LookupCode'] for v in values if v.get('EnabledFlag') == 'Y'}
             for k, values in lookups['lookups'].items()}
    for field, lookup in [('FormulaTypeCode', 'ZX_FORMULA_TYPES'),
                          ('TaxableBasisTypeCode', 'ZX_TAXABLE_BASIS_TYPES'),
                          ('RecordTypeCode', 'ZX_RECORD_TYPE')]:
        if new[field] not in codes[lookup]:
            raise ValueError('Mapped code missing from selected lookup evidence: ' + field)
    if shape['related_data_present'] or len(proposed[TRANSLATION]) != 1:
        raise ValueError('Only one header and one US translation are supported')
    tr = proposed[TRANSLATION][0]
    if (tr['Language'] != 'US' or tr['SourceLang'] != 'US'
            or tr['FormulaName'] != new['FormulaName']
            or tr['FormulaDescription'] != new['FormulaDescription']):
        raise ValueError('Translation differs from explicit create intent')
    return {'status': 'source_bound_withholding_candidate_reviewed',
            'formula_rows': 1, 'detail_rows': 0, 'translation_rows': 1,
            'source_sha256': source_sha256,
            'candidate_sha256': hashlib.sha256(candidate).hexdigest(),
            'fusion_calls': 0, 'rewritten_values': 0,
            'native_acceptance': 'not yet tested',
            'scope': 'W/GCO/TAXABLE_BASIS/LINE_AMOUNT, no compounding, create only'}
