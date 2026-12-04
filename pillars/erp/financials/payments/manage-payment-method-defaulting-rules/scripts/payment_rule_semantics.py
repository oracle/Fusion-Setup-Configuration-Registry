#!/usr/bin/env python3
"""Task-specific offline guards layered on the unchanged Builder protocol."""
import importlib.util
import sys
from pathlib import Path

PARENT = 'ORA_IBY_PARENT_PYMT_METHOD_DEF_RULE'
CHILD = 'IBY_FD_PAYMENT_METHOD_DEFAULTING_RULE'
PARENT_NAME = PARENT + '.PaymentRuleName'
RESTRICTED_TYPES = frozenset({'PAYER_LE', 'PAYER_ORG', 'PAY_PROC_TRXN_TYPE'})


def condition_reference(operation, error_type=ValueError):
    """Read reviewed resolver evidence, never infer an ID from a display name.

    This operation-bound metadata is evidence, not an implementor CSV field or
    an automatic reference lookup. Its authority/freshness remains a governed
    pre-load prerequisite. It cannot waive any descriptor resolver blocker.
    """
    kind = operation['targetKey']['RuleConditionTypeCode']
    field = {'PAYER_ORG': 'BuName', 'PAYER_LE': 'LegalEntity'}.get(kind)
    values = operation.get('values')
    if not isinstance(values, dict):
        raise error_type('PMDR_REFERENCE_CONFLICT: condition values must be an object.')
    proof = operation.get('conditionReference')
    if not field or not values.get(field):
        if (proof is not None or any(values.get(f) for f in ('BuName', 'LegalEntity'))
                or (field and values.get('RuleConditionValue'))):
            raise error_type('PMDR_REFERENCE_CONFLICT: reference alias/type or ALL selection conflicts.')
        return None
    if not isinstance(proof, dict) or set(proof) != {
        'field', 'inputValue', 'canonicalId', 'exportValue', 'evidence'
    }:
        raise error_type('PMDR_REFERENCE_IDENTITY_UNRESOLVED: an operation-bound reviewed canonical reference is required.')
    if (proof['field'] != field or proof['inputValue'] != values[field]
            or not isinstance(proof['inputValue'], str) or not proof['inputValue'].strip()
            or not all(isinstance(proof[k], str) and proof[k].strip()
                       for k in ('canonicalId', 'exportValue', 'evidence'))
            or not proof['canonicalId'].isascii() or not proof['canonicalId'].isdigit()
            or proof['canonicalId'].startswith('0') or len(proof['canonicalId']) > 18
            or any(values.get(f) for f in {'BuName', 'LegalEntity'} - {field})
            or ('RuleConditionValue' in values
                and values['RuleConditionValue'] != proof['canonicalId'])):
        raise error_type('PMDR_REFERENCE_CONFLICT: alias, canonical ID and requested value must bind exactly.')
    return proof


def create_condition_identity(operation, error_type=ValueError):
    proof = condition_reference(operation, error_type)
    values = operation['values']
    return (operation['targetKey'][PARENT_NAME],
            operation['targetKey']['RuleConditionTypeCode'],
            str(values.get('OperatorCode', '')),
            proof['canonicalId'] if proof else str(values.get('RuleConditionValue', '')))


def persisted_identity(contract, operation, error_type=ValueError):
    """Derive new-child evidence without changing the import/update selector.

    This is immutable preview metadata for external cleanup verification. It
    never adds reference IDs to the customer CSV or qualifies their authority.
    Blank/ALL conditions retain their existing coarse identity.
    """
    if operation.get('entity') != CHILD or operation.get('action') != 'create':
        return None
    target = operation.get('targetKey', {})
    if not isinstance(target, dict) or not all(
            isinstance(target.get(field), str) and target[field].strip()
            for field in (PARENT_NAME, 'RuleConditionTypeCode')):
        return None  # The base validator reports invalid operation structure.
    identity = create_condition_identity(operation, error_type)
    if not identity[2] or not identity[3]:
        return None
    sources = contract.get('deletionPolicy', {}).get('sourceIds')
    if (not isinstance(sources, list) or not sources
            or any(not isinstance(s, str) or not s.strip() for s in sources)
            or len(sources) != len(set(sources))):
        raise error_type('PMDR_PERSISTED_IDENTITY_INVALID: explicit unique cleanup source IDs are required.')
    return {'key': {**target, 'OperatorCode': identity[2],
                    'RuleConditionValue': identity[3]},
            'sourceIds': list(sources)}


def normalize_persisted_identity(contract, operation, error_type=ValueError):
    expected = persisted_identity(contract, operation, error_type)
    if 'persistedIdentity' in operation and operation['persistedIdentity'] != expected:
        raise error_type('PMDR_PERSISTED_IDENTITY_INVALID: supplied metadata differs from the derived created identity.')
    if expected is not None:
        operation['persistedIdentity'] = expected
    elif 'persistedIdentity' in operation:
        raise error_type('PMDR_PERSISTED_IDENTITY_INVALID: this operation has no refined created identity.')


def condition_matches(rows, operation, persisted=False, error_type=ValueError):
    """New-rule identity only; existing updates deliberately retain coarse matching."""
    proof = condition_reference(operation, error_type)
    identity = create_condition_identity(operation, error_type)
    result = []
    for index, row in enumerate(rows):
        if (row[PARENT_NAME], row['RuleConditionTypeCode'], row['OperatorCode']) != identity[:3]:
            continue
        if proof:
            expected_alias = proof['exportValue'] if persisted else proof['inputValue']
            matches = row[proof['field']] == expected_alias
            if persisted:
                matches = matches and row['RuleConditionValue'] == proof['canonicalId']
            else:
                matches = matches and row['RuleConditionValue'] == str(operation['values'].get('RuleConditionValue', ''))
        else:
            matches = row['RuleConditionValue'] == identity[3]
        if matches:
            result.append((index, row))
    return result


def parent_context_rows(contract, blueprint, baseline, error_type=ValueError):
    """Plan explicit parent rows; dotted child keys do not create CSV parents."""
    entity = next(e for e in contract['package']['entities'] if e['name'] == PARENT)
    planned = {}
    for operation in blueprint['operations']:
        if operation['entity'] != PARENT:
            continue
        name = operation['targetKey']['PaymentRuleName']
        matches = [r for r in baseline.rows[PARENT] if r['PaymentRuleName'] == name]
        if operation['action'] == 'update' and len(matches) != 1:
            raise error_type('PMDR_PARENT_CONTEXT_AMBIGUOUS: expected one baseline parent.')
        row = dict(matches[0]) if operation['action'] == 'update' else dict.fromkeys(entity['headers'], '')
        row.update({k: str(v) for k, v in operation['targetKey'].items()})
        row.update({k: str(v) for k, v in operation['values'].items()})
        planned[name] = row
    contexts = {}
    for operation in blueprint['operations']:
        if operation['entity'] != CHILD:
            continue
        name = operation['targetKey'][PARENT_NAME]
        if name in planned:
            parent = planned[name]
        else:
            matches = [r for r in baseline.rows[PARENT] if r['PaymentRuleName'] == name]
            if len(matches) != 1:
                raise error_type('PMDR_PARENT_CONTEXT_AMBIGUOUS: expected one baseline parent.')
            parent = dict(matches[0])
            contexts[name] = parent
        child = dict(operation['values'])
        if operation['action'] == 'update':
            matches = [r for r in baseline.rows[CHILD]
                       if r[PARENT_NAME] == name
                       and r['RuleConditionTypeCode'] == operation['targetKey']['RuleConditionTypeCode']]
            if len(matches) != 1:
                raise error_type('PMDR_CHILD_CONTEXT_AMBIGUOUS: expected one baseline child.')
            child = {**matches[0], **child}
        for field in ('PaymentMethodCode', 'PaymentRulePriority'):
            if str(child.get(PARENT + '.' + field, '')) != str(parent[field]):
                raise error_type('PMDR_PARENT_CONTEXT_MISMATCH: dotted child context must equal its parent.')
    for row in contexts.values():
        for field in entity['auditFields']:
            row[field] = ''
    return list(contexts.values())


def validate_task_semantics(contract, blueprint, baseline=None, error_type=ValueError):
    """Enforce source-proven controls even after an unresolved-field override."""
    operations = blueprint['operations']
    created_parents = {}
    reference_ids = {}
    for operation in operations:
        expected = persisted_identity(contract, operation, error_type)
        if ((expected is not None and operation.get('persistedIdentity') != expected)
                or (expected is None and 'persistedIdentity' in operation)):
            raise error_type('PMDR_PERSISTED_IDENTITY_INVALID: created identity metadata is missing or altered.')
        if operation['entity'] == PARENT and operation['action'] == 'create':
            values = {**operation['targetKey'], **operation['values']}
            created_parents[values['PaymentRuleName']] = values

    for operation in operations:
        if operation['entity'] == PARENT:
            # These headers are transient; the import hook does not run the UI
            # code that materializes the intended persistent child conditions.
            if set(operation['values']) & {'Currency', 'Loc'}:
                raise error_type(
                    'PMDR_CHILD_MAPPING_UNRESOLVED: Currency/Loc headers alone '
                    'cannot establish the requested persisted child effect. '
                    'Provide a source-qualified child design; an unresolved '
                    'field override cannot make a transient header persistent.'
                )
            continue
        if operation['entity'] != CHILD:
            continue
        target = operation['targetKey']
        condition_type = target['RuleConditionTypeCode']
        name = target[PARENT_NAME]
        if condition_type == 'AMOUNT' and operation['action'] in {'create', 'update'}:
            raise error_type(
                'PMDR_AMOUNT_AUTHORING_UNSUPPORTED: amount-based rule authoring '
                'is unavailable through this task across UI, FSM import, service '
                'and REST. Prerequisite claims and unresolved-field overrides '
                'cannot enable it. Preserve existing exported rows. '
                'Source: SRC-PRODUCT-LEAD-AMOUNT-20261104.'
            )
        if operation['action'] == 'update' and condition_type in RESTRICTED_TYPES:
            raise error_type(
                'PMDR_UPDATE_FILTERED: existing-rule import removes condition '
                f'elements of type {condition_type}; no field override permits '
                'this ineffective update. Source: SRC-CODE-20261030-001.'
            )
        # The optional-baseline API also serves descriptor/field unit checks.
        # Actual normalize/build/validate/reversal commands require and pass a
        # package baseline, so candidate work always enforces linkage below.
        if baseline is None:
            continue
        if operation['action'] == 'create':
            proof = condition_reference(operation, error_type)
            if proof:
                alias = (condition_type, proof['field'], proof['inputValue'])
                if alias in reference_ids and reference_ids[alias] != proof['canonicalId']:
                    raise error_type('PMDR_REFERENCE_CONFLICT: one alias cannot resolve to conflicting canonical IDs.')
                reference_ids[alias] = proof['canonicalId']
            # The reviewed import only allocates a new child ID while inserting
            # its parent. Adding a condition to an existing parent is unproved.
            if name not in created_parents:
                raise error_type(
                    'PMDR_CHILD_INSERT_UNRESOLVED: adding a new child to an '
                    'existing rule has no qualified insert path.'
                )
            parent = created_parents[name]
            for field in ('PaymentMethodCode', 'PaymentRulePriority'):
                alias = PARENT + '.' + field
                if operation['values'].get(alias) != parent.get(field):
                    raise error_type(
                        'PMDR_PARENT_CONTEXT_MISMATCH: child context '
                        f'{alias} must equal its selected parent value.'
                    )
    if baseline is not None:
        parent_context_rows(contract, blueprint, baseline, error_type)


if __name__ == '__main__':
    spec = importlib.util.spec_from_file_location(
        'payment_rule_generated_core', Path(__file__).with_name('fsm_task_adapter.py')
    )
    adapter = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = adapter
    spec.loader.exec_module(adapter)
    raise SystemExit(adapter.main())
