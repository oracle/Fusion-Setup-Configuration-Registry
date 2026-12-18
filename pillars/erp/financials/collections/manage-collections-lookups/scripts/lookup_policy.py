"""Collections-owned business preflight; no authentication, HTTP or writes."""
from __future__ import annotations

from datetime import date
import copy
import re

CODE = 'FUN_APP_GENERIC_LOOKUP'
TRANSLATION = CODE + '_TRANSLATION'
COLLECTIONS_VIEW_APPLICATION_ID = '695'
CODE_FIELDS = frozenset({'Meaning', 'Description', 'DisplaySequence', 'EnabledFlag',
                         'StartDateActive', 'EndDateActive', 'Tag'})
TRANSLATION_FIELDS = frozenset({'Meaning', 'Description', 'SourceLang',
                                'LookupType', 'LookupCode', 'ViewApplicationId'})


class LookupPolicyError(ValueError):
    pass


def code_identity(entity, key):
    prefix = CODE + '.' if entity == TRANSLATION else ''
    return {field: str(key.get(prefix + field, ''))
            for field in ('LookupType', 'LookupCode', 'ViewApplicationId', 'SetCode')}


def prepare(blueprint):
    """Fill only translation parent transport columns from its exact target key."""
    result = copy.deepcopy(blueprint)
    for op in result.get('operations', []):
        if op.get('entity') != TRANSLATION or op.get('action') != 'create':
            continue
        identity = code_identity(TRANSLATION, op.get('targetKey', {}))
        values = op.setdefault('values', {})
        for field in ('LookupType', 'LookupCode', 'ViewApplicationId'):
            if field in values and str(values[field]) != identity[field]:
                raise LookupPolicyError('TRANSLATION_PARENT_MISMATCH: ' + field)
            values[field] = identity[field]
        # The duplicate child LookupCode is derived transport, not a second
        # independently resolved business value. Reuse its exact parent receipt;
        # baseline-aware validate still checks its provenance and every hard gate.
        context = [p for p in result.get('prerequisites', []) if isinstance(p, dict)
                   and p.get('resolver') == 'CLOOK_TARGET' and p.get('entity') == TRANSLATION
                   and p.get('status') == 'satisfied' and isinstance(p.get('evidence'), dict)
                   and p['evidence'].get('targetKey') == op['targetKey']]
        if len(context) == 1 and not any(p.get('entity') == TRANSLATION
                and p.get('field') == 'LookupCode' and p.get('resolver') == 'RES-CODE'
                for p in result.get('prerequisites', []) if isinstance(p, dict)):
            result['prerequisites'].append({'entity':TRANSLATION,'field':'LookupCode',
                'resolver':'RES-CODE','status':'satisfied','evidence':copy.deepcopy(context[0]['evidence'])})
    return result


def _calendar(value, *, exported=False):
    if value in ('', None):
        return None
    if not isinstance(value, str):
        raise LookupPolicyError('INVALID_DATE: expected a calendar date')
    if exported and re.fullmatch(r'\d{4}/\d{2}/\d{2}', value):
        value = value.replace('/', '-')
    if not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise LookupPolicyError('INVALID_DATE: use YYYY-MM-DD')
    try:
        return date.fromisoformat(value)
    except ValueError:
        raise LookupPolicyError('INVALID_DATE: invalid Gregorian day') from None


def _receipt(blueprint, operation, baseline):
    matches = [p for p in blueprint.get('prerequisites', []) if isinstance(p, dict)
               and p.get('resolver') == 'CLOOK_TARGET' and p.get('entity') == operation['entity']
               and p.get('status') == 'satisfied' and isinstance(p.get('evidence'), dict)
               and p['evidence'].get('targetKey') == operation['targetKey']]
    if len(matches) != 1:
        raise LookupPolicyError('TARGET_EVIDENCE_REQUIRED: exactly one target-bound receipt')
    evidence = matches[0]['evidence']
    if (evidence.get('reviewed') is not True
            or evidence.get('baselineSha256') != baseline.archive_sha256
            or str(evidence.get('environment', '')).casefold() != str(baseline.metadata['ProcessEnv']).casefold()
            or evidence.get('release') != baseline.metadata['ProcessRelease']
            or not isinstance(evidence.get('sourceRef'), str) or not evidence['sourceRef']
            or not isinstance(evidence.get('actor'), str) or not evidence['actor']):
        raise LookupPolicyError('STALE_TARGET_EVIDENCE: baseline, environment, release, actor and source must match')
    return evidence


def validate(contract, blueprint, baseline=None):
    """Enforce task policy after the common scalar/key/field validator.

    Without a baseline only deterministic design checks run. Baseline-aware
    normalize/build/validate/reconcile always require matching target evidence.
    Reviewed receipts do not grant privileges; the workflow must inspect sources.
    """
    for op in blueprint.get('operations', []):
        entity = op.get('entity')
        if entity not in {CODE, TRANSLATION}:
            raise LookupPolicyError('DEFINITION_WRITE_UNQUALIFIED: code/translation intent only')
        identity = code_identity(entity, op.get('targetKey', {}))
        raw_type = op.get('targetKey', {}).get(
            CODE + '.LookupType' if entity == TRANSLATION else 'LookupType')
        if (not isinstance(raw_type, str) or not raw_type.strip() or raw_type != raw_type.strip()
                or identity['ViewApplicationId'] != COLLECTIONS_VIEW_APPLICATION_ID):
            raise LookupPolicyError('LOOKUP_SCOPE_REQUIRED: exact existing type and view 695 required')
        # A name/prefix is not an ownership or write-eligibility check.
        # Baseline-aware preparation below still requires the fresh exact IEX
        # parent/set/actor/privilege/customization receipt for every operation.
        if not identity['LookupCode'] or not identity['SetCode']:
            raise LookupPolicyError('MISSING_IDENTITY: code and explicit reference set required')
        if op.get('preserveOtherValues', True) is not True or op.get('preserveUnspecifiedRows', True) is not True:
            raise LookupPolicyError('PRESERVATION_REQUIRED: omitted fields and unrelated rows')
        values = op.get('values', {})
        permitted = CODE_FIELDS if entity == CODE else TRANSLATION_FIELDS
        if op.get('action') == 'create':
            if 'Meaning' not in values:
                raise LookupPolicyError('MEANING_REQUIRED: code and translation creates require Meaning')
            permitted = permitted | {'ChangeSinceLastRefresh'}
            if 'ChangeSinceLastRefresh' in values and values['ChangeSinceLastRefresh'] != 'N':
                raise LookupPolicyError('INVALID_REFRESH_FLAG: fixed N on create only')
        if set(values) - permitted:
            raise LookupPolicyError('FIELD_OPERATION_UNQUALIFIED: ' + ','.join(sorted(set(values)-permitted)))
        if op.get('action') == 'update' and entity == TRANSLATION and set(values) - {'Meaning', 'Description'}:
            raise LookupPolicyError('TRANSLATION_METADATA_IMMUTABLE: update text only')
        if any(value is None or value == '' for value in values.values()):
            raise LookupPolicyError('EXPLICIT_CLEAR_UNQUALIFIED: preserve omission or qualify clearing')
        if 'EnabledFlag' in values and values['EnabledFlag'] not in {'Y', 'N'}:
            raise LookupPolicyError('INVALID_ENABLED_FLAG: Y or N required')
        if 'DisplaySequence' in values:
            v = values['DisplaySequence']
            if isinstance(v, bool) or not re.fullmatch(r'-?\d+', str(v)) or len(str(v).lstrip('-')) > 18:
                raise LookupPolicyError('INVALID_DISPLAY_SEQUENCE: source Long precision18 scale0')
        for field in ('StartDateActive', 'EndDateActive'):
            if field in values:
                _calendar(values[field])
        if entity == TRANSLATION:
            if not isinstance(op['targetKey'].get('Language'), str) or not op['targetKey']['Language']:
                raise LookupPolicyError('LANGUAGE_REQUIRED')
            if op.get('action') == 'create' and not values.get('SourceLang'):
                raise LookupPolicyError('SOURCE_LANGUAGE_REQUIRED')
            for field in ('LookupType', 'LookupCode', 'ViewApplicationId'):
                if field in values and str(values[field]) != identity[field]:
                    raise LookupPolicyError('TRANSLATION_PARENT_MISMATCH: ' + field)
        if baseline is None:
            continue
        evidence = _receipt(blueprint, op, baseline)
        parent = evidence.get('parent', {})
        if (str(parent.get('LookupType')) != identity['LookupType']
                or str(parent.get('ViewApplicationId')) != identity['ViewApplicationId']
                or parent.get('ApplicationShortName') != 'IEX'
                or evidence.get('SetCode') != identity['SetCode']
                or evidence.get('setVerified') is not True):
            raise LookupPolicyError('PARENT_SET_MISMATCH: exact IEX parent and configured set required')
        if evidence.get('permissionStatus') != 'confirmed' or not evidence.get('privilegeSourceRef'):
            raise LookupPolicyError('WRITE_PRIVILEGE_UNVERIFIED: read visibility cannot grant write permission')
        level = parent.get('CustomizationLevel')
        if level not in {'U', 'E'}:
            raise LookupPolicyError('SYSTEM_LEVEL_RESTRICTED: no code mutations')
        if type(evidence.get('codeExists')) is not bool:
            raise LookupPolicyError('CODE_EXISTENCE_UNVERIFIED')
        if entity == CODE and op['action'] == 'create' and evidence['codeExists']:
            raise LookupPolicyError('DUPLICATE_CODE: create cannot upsert an existing code')
        if op['action'] == 'update' and not evidence['codeExists']:
            raise LookupPolicyError('MISSING_UPDATE_TARGET')
        if level == 'E' and entity == CODE and op['action'] == 'update' and 'Tag' in values:
            raise LookupPolicyError('EXTENSIBLE_TAG_RESTRICTED: Tag updates require a User-level parent')
        if level == 'E' and op['action'] == 'update':
            creator = evidence.get('codeCreatedBy')
            if not creator or creator in {'SEED', 'SEED_DATA_FROM_APPLICATION'}:
                raise LookupPolicyError('SEEDED_EXTENSIBLE_CODE_RESTRICTED')
        if entity == TRANSLATION:
            available = evidence.get('availableLanguages', [])
            if op['targetKey']['Language'] not in available or (values.get('SourceLang') and values['SourceLang'] not in available):
                raise LookupPolicyError('LANGUAGE_UNAVAILABLE')
            # A new parent can be part of this same atomic preflight design.
            if not evidence['codeExists'] and not any(other.get('entity') == CODE and other.get('action') == 'create'
                and code_identity(CODE, other.get('targetKey', {})) == identity for other in blueprint['operations']):
                raise LookupPolicyError('TRANSLATION_PARENT_MISSING')
        before = next((row for row in baseline.rows.get(CODE, [])
                       if all(str(row.get(k, '')) == v for k, v in identity.items())), {})
        if entity == CODE:
            merged = {**before, **values}
            start = _calendar(merged.get('StartDateActive'), exported=True)
            end = _calendar(merged.get('EndDateActive'), exported=True)
            if start and end and start > end:
                raise LookupPolicyError('REVERSED_DATES: resulting start exceeds end')
            meaning = merged.get('Meaning')
            if meaning:
                for row in baseline.rows.get(CODE, []):
                    if (row.get('LookupType') == identity['LookupType'] and str(row.get('ViewApplicationId')) == identity['ViewApplicationId']
                            and row.get('SetCode') == identity['SetCode'] and row.get('LookupCode') != identity['LookupCode']
                            and row.get('Meaning') == meaning):
                        raise LookupPolicyError('DUPLICATE_MEANING: selected type/view/set')
