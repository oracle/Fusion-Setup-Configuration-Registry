"""Source-backed CE_MANAGE_BANK_ACCOUNTS semantics; no network or live writes.

The service import graph, EO setters and exact portable keys are documented in
ora-resource. This module extends package mechanics only for this task.
"""
from __future__ import annotations

import copy
import datetime as dt
import re
from collections import defaultdict

ROOT = 'CE_BANK_ACCOUNT_INFORMATION'
USE = 'CE_BANK_ACCOUNT_USE'
DOC = 'CE_BANK_ACCOUNT_CHECKBOOK'
GL = 'CE_BANK_ACCOUNT_GL_ACCOUNT'
GRANT = 'ORA_CE_BANK_ACCOUNT_GRANT'
CAT = 'ORA_CE_BANK_ACCOUNT_PAY_DOC_CAT'
BOOK = 'ORA_CE_BANK_ACCOUNT_CHKBOOK'
PARENT = ROOT + '.BankAccountName'
GL_BU = USE + '.BuName'
SCOPE = ('BankHomeCountry', 'BankName', 'BankBranchName', 'Name', 'LedgerName')
ALIASES = {'CountryCodeT': 'BankHomeCountry', 'BankBranchNameT': 'BankBranchName', 'LegalEntityNameT': 'Name'}
PARENTS = {
    USE: (ROOT, ('BankAccountName',), (PARENT,)),
    DOC: (ROOT, ('BankAccountName',), (PARENT,)),
    GRANT: (ROOT, ('BankAccountName',), (PARENT,)),
    'CE_BANK_ACCOUNT_TRX_CREAT_RULE': (ROOT, ('BankAccountName',), (PARENT,)),
    GL: (USE, (PARENT, 'BuName'), (PARENT, USE + '.BuName')),
    CAT: (USE, (PARENT, 'BuName'), (PARENT, USE + '.BuName')),
    BOOK: (DOC, (PARENT, 'PaymentDocumentName'), (PARENT, DOC + '.PaymentDocumentName')),
}


class RuleError(ValueError):
    """A task-semantic issue that must stop preparation."""


def allows_empty_end_date_update(entity, field, value, action):
    """Qualify the ordinary nullable root date; never infer a missing date.

    FSCORE scalar staging and XML_EXPLICIT_NULL, plus BankAccountEO.EndDate's
    ordinary nullable setter, support an included empty-cell clear. This is
    deliberately field- and operation-specific, not generic date coercion.
    """
    return (
        action == 'update'
        and entity.get('name') == ROOT
        and field == 'EndDate'
        and str(entity.get('types', {}).get(field, '')).lower() == 'date'
        and isinstance(value, str)
        and value == ''
    )


def validate_export_identity(baseline, *packages):
    for package in packages:
        if any(package.metadata[f] != baseline.metadata[f] for f in ('ProcessEnv','ProcessRelease')):
            raise RuleError('Candidate/fresh export environment or release differs from the exact baseline.')


def _root_key(operation):
    target = operation.get('targetKey', {})
    return str(target.get('BankAccountName' if operation.get('entity') == ROOT else PARENT, ''))


def key_only_create(operation):
    return operation.get('action') == 'create' and operation.get('entity') in {GRANT, CAT}


def _integer(value, field):
    if not re.fullmatch(r'[0-9]+', str(value)):
        raise RuleError(f'{field} must be a nonnegative integral number.')
    return int(value)


def _date(value, field):
    # Export slash dates are accepted only in baseline evidence, never guessed.
    raw = str(value)
    if not re.fullmatch(r'\d{4}[-/]\d{2}[-/]\d{2}', raw):
        raise RuleError(f'{field} is not a complete unambiguous calendar date.')
    try:
        return dt.date.fromisoformat(raw.replace('/', '-'))
    except ValueError as exc:
        raise RuleError(f'{field} is not a valid calendar date.') from exc


def prepare_design(contract, design, baseline):
    """Bind resolved scope and source-proven propagation before design hashing."""
    result = copy.deepcopy(design)
    if not isinstance(result, dict) or not isinstance(result.get('operations'), list):
        return result  # The standard validator owns the malformed input message.
    entities = {e['name']: e for e in contract['package']['entities']}
    scope = result.setdefault('resolvedScope', {})
    if not isinstance(scope, dict):
        raise RuleError('resolvedScope must be an object.')
    if scope.get('baselineSha256', baseline.archive_sha256) != baseline.archive_sha256:
        raise RuleError('Stale baseline binding; normalize against a fresh exact-task export.')
    if scope.get('environment', baseline.metadata['ProcessEnv']) != baseline.metadata['ProcessEnv'] or scope.get('release', baseline.metadata['ProcessRelease']) != baseline.metadata['ProcessRelease']:
        raise RuleError('Supplied environment or release differs from the exact-task baseline.')
    scope.update(baselineSha256=baseline.archive_sha256,
                 environment=baseline.metadata['ProcessEnv'], release=baseline.metadata['ProcessRelease'])
    accounts = scope.setdefault('accounts', {})
    if not isinstance(accounts, dict):
        raise RuleError('resolvedScope.accounts must be an exact-name scope map.')
    creates = {_root_key(op): op for op in result['operations'] if op.get('entity') == ROOT and op.get('action') == 'create'}
    roots = {r['BankAccountName']: r for r in baseline.rows[ROOT]}
    requested = {(op.get('entity'), tuple(str(op.get('targetKey', {}).get(k, '')) for k in entities.get(op.get('entity'), {}).get('keyFields', []))): op for op in result['operations']}
    added = []
    for op in list(result['operations']):
        if op.get('entity') not in entities:
            continue
        name = _root_key(op)
        row = dict(roots.get(name, {}))
        if name in creates:
            row.update(creates[name].get('values', {}))
        actual = {f: str(row.get(f, '')) for f in SCOPE}
        if name in accounts and accounts[name] != actual:
            raise RuleError('Supplied scope differs from the exact account/create scope.')
        accounts[name] = actual
        if op.get('entity') != ROOT:
            continue
        for root_field, use_field in [('ApUseAllowedFlag', 'ApUseEnableFlag'), ('ArUseAllowedFlag', 'ArUseEnableFlag')]:
            if root_field not in op.get('values', {}):
                continue
            value = str(op['values'][root_field])
            if value == row.get(root_field) and op.get('action') == 'update':
                continue
            for use in baseline.rows[USE]:
                if use[PARENT] != name or use.get(use_field) == value:
                    continue
                keys = {f: use[f] for f in entities[USE]['keyFields']}
                identity = (USE, tuple(keys[f] for f in entities[USE]['keyFields']))
                if identity in requested:
                    child = requested[identity]
                    if use_field in child.get('values', {}) and str(child['values'][use_field]) != value:
                        raise RuleError('Conflicting root and BU-use flag changes.')
                    child.setdefault('values', {})[use_field] = value
                else:
                    child = {'id': 'DERIVED-' + str(len(added) + 1), 'entity': USE, 'action': 'update',
                             'targetKey': keys, 'values': {use_field: value}}
                    added.append(child)
                    requested[identity] = child
    result['operations'].extend(added)
    return result


def _normalize_cash_gl_creates(operations):
    """Bind an optional worksheet cash account to its exact GL child create."""
    uses = defaultdict(list)
    gl_accounts = defaultdict(list)
    for op in operations:
        if op['action'] == 'create':
            if op['entity'] == USE:
                uses[_root_key(op)].append(op)
            elif op['entity'] == GL:
                gl_accounts[_root_key(op)].append(op)

    derived = []
    for op in operations:
        if op['entity'] != ROOT or op['action'] != 'create':
            continue
        values = op['values']
        cash_values = []
        for field in ('AssetSegments', 'CashGLAccount'):
            value = values.pop(field, None)
            if value is None or (isinstance(value, str) and not value.strip()):
                continue
            if not isinstance(value, str):
                raise RuleError(f'{field} must be a string of accounting segment values.')
            cash_values.append(value)
        if not cash_values:
            continue
        segments = cash_values[0]
        if any(value != segments for value in cash_values):
            raise RuleError('Conflicting CashGLAccount and AssetSegments values for the same bank account.')
        values['AssetSegments'] = segments

        name = _root_key(op)
        if any(child['values'].get('AssetSegments') == segments for child in gl_accounts[name]):
            continue
        if len(uses[name]) != 1:
            raise RuleError('Cash GL Account requires an exact business unit or an explicit GL row for the intended business unit.')
        use = uses[name][0]
        bu_name = use['targetKey'].get('BuName')
        if not bu_name:
            raise RuleError('Cash GL Account requires an exact business unit on the bank account use.')
        existing = [child for child in gl_accounts[name] if child['targetKey'].get(GL_BU) == bu_name]
        if existing:
            if len(existing) != 1 or existing[0]['values'].get('AssetSegments'):
                raise RuleError('Conflicting Cash GL Account values for the same business unit.')
            existing[0]['values']['AssetSegments'] = segments
            continue
        ledger_name = values.get('LedgerName')
        if not ledger_name or not values.get('Name') or use['values'].get('LegalEntityName') != values['Name']:
            raise RuleError('Cash GL Account requires an explicit GL row with the verified ledger for this business unit.')
        derived.append({
            'id': f"DERIVED-CASH-GL-{op['id']}",
            'entity': GL,
            'action': 'create',
            'targetKey': {PARENT: name, GL_BU: bu_name},
            'values': {'Name': ledger_name, 'AssetSegments': segments},
            'preserveOtherValues': True,
            'preserveUnspecifiedRows': True,
        })
    operations.extend(derived)


def normalize(blueprint):
    """Derive exact create aliases/controls without replacing business values."""
    for op in blueprint['operations']:
        if op['action'] != 'create':
            continue
        values = op['values']
        aliases = ALIASES if op['entity'] == ROOT else {'BankAccountName': PARENT} if op['entity'] == DOC else {}
        for alias, canonical in aliases.items():
            source = values.get(canonical, op['targetKey'].get(canonical))
            if source is None:
                continue
            if alias in values and str(values[alias]) != str(source):
                raise RuleError(f'Conflicting derived alias {alias}; supply the canonical business input.')
            values[alias] = source
        if op['entity'] == ROOT:
            if values.get('ValidateCountrySpecific', 'Y') != 'Y':
                raise RuleError('ValidateCountrySpecific is a protected programmatic Y control.')
            values['ValidateCountrySpecific'] = 'Y'
        if op['entity'] == DOC and 'FirstAvailableDocumentNum' in values:
            first = _integer(values['FirstAvailableDocumentNum'], 'FirstAvailableDocumentNum')
            last_issued = str(first - 1)
            if 'LastIssuedDocumentNumber' in values and str(values['LastIssuedDocumentNumber']) != last_issued:
                raise RuleError('Initial issuance state must equal first available minus one.')
            values['LastIssuedDocumentNumber'] = last_issued
    _normalize_cash_gl_creates(blueprint['operations'])
    return blueprint


def _effective_rows(contract, baseline, blueprint):
    rows = {name: [dict(row) for row in values] for name, values in baseline.rows.items()}
    entities = {e['name']: e for e in contract['package']['entities']}
    for op in blueprint['operations']:
        entity = entities[op['entity']]
        matches = [r for r in rows[op['entity']] if all(r.get(k) == str(v) for k,v in op['targetKey'].items())]
        row = matches[0] if matches else {f: '' for f in entity['headers']}
        if not matches:
            rows[op['entity']].append(row)
        row.update({k: str(v) for k,v in op['targetKey'].items()})
        row.update({k: str(v) for k,v in op['values'].items()})
    return rows


def validate(contract, blueprint, baseline=None):
    entities = {e['name']: e for e in contract['package']['entities']}
    if baseline is not None:
        scope = blueprint.get('resolvedScope', {})
        if scope.get('baselineSha256') != baseline.archive_sha256:
            raise RuleError('Missing or stale baseline binding; normalize against this exact export.')
        if scope.get('environment') != baseline.metadata['ProcessEnv'] or scope.get('release') != baseline.metadata['ProcessRelease']:
            raise RuleError('Wrong environment or release binding.')
        rows = _effective_rows(contract, baseline, blueprint)
        baseline_account_names = {row['BankAccountName'] for row in baseline.rows[ROOT]}
    else:
        rows = None
    for op in blueprint['operations']:
        entity = entities[op['entity']]
        values = op['values']
        if baseline is None:
            # The standard field-only probe has no package/scope context.
            # Every normalize/build/validate/reconcile path supplies baseline.
            continue
        if op['action'] == 'create':
            missing = [f for f in entity['requiredFields'] if str(values.get(f, op['targetKey'].get(f, ''))) == '']
            if missing:
                raise RuleError('Missing mandatory create values: ' + ', '.join(missing))
        if values.get('ValidateCountrySpecific', 'Y') != 'Y':
            raise RuleError('ValidateCountrySpecific is a protected programmatic Y control.')
        if values.get('CreationSourceCode') and values['CreationSourceCode'] not in {'TURNKEY_ONBOARDING','PNC','BOFA'}:
            raise RuleError('Banking integration persistence is not qualified for this creation source.')
        for f, v in values.items():
            if f.endswith('Segments') and f != 'CashCcidFixedSegments' and v:
                if not isinstance(v, str) or v.count('\n') != 30 or not v.endswith('\n') or '\r' in v:
                    raise RuleError(f'{f} requires exactly 30 LF-terminated physical segment slots.')
        if rows is None:
            continue
        name = _root_key(op)
        scope = blueprint['resolvedScope'].get('accounts', {}).get(name)
        if not isinstance(scope, dict) or any(not scope.get(f) for f in SCOPE):
            raise RuleError('Missing exact bank/country/branch/owner/ledger scope.')
        roots = [r for r in rows[ROOT] if r['BankAccountName'] == name]
        if len(roots) != 1 or any(roots[0].get(f) != scope[f] for f in SCOPE):
            raise RuleError('Account scope does not match exactly one intended root.')
        root = roots[0]
        if (
            baseline.metadata['ProcessRelease'] == '11.13.26.10.0'
            and op['entity'] == USE
            and op['action'] == 'create'
            and name not in baseline_account_names
            and values.get('ApUseEnableFlag') == 'Y'
            and not root.get('AssetSegments')
            and not any(
                row[PARENT] == name and row[GL_BU] == op['targetKey']['BuName']
                for row in rows[GL]
            )
        ):
            raise RuleError(
                'Fusion 26.10 cannot import this new account with blank Cash GL Account '
                'and a Payables-enabled business-unit use without a GL child. For a '
                'bank-account-only create, omit Payables and the business-unit use. '
                'If Payables use is required, specify the GL child for that business unit.'
            )
        if root.get('BankHomeCountry') == 'GB' and 'SecondaryAccountReference' in values and len(str(values['SecondaryAccountReference'])) > 18:
            raise RuleError('GB SecondaryAccountReference exceeds the source maximum of 18 characters; supply corrected text.')
        for field,value in values.items():
            if not re.fullmatch(r'(?:Global)?Attribute(?:Category|(?:Number|Date)?[0-9]+)', field):
                continue
            receipts = [p for p in blueprint.get('prerequisites', []) if p.get('entity') == op['entity'] and p.get('field') == field and p.get('status') == 'satisfied']
            evidence = receipts[0].get('evidence') if len(receipts) == 1 else None
            if not isinstance(evidence, dict) or evidence.get('environment') != baseline.metadata['ProcessEnv'] or evidence.get('release') != baseline.metadata['ProcessRelease'] or evidence.get('storageField') != field or not evidence.get('context') or not re.fullmatch(r'[a-fA-F0-9]{64}', str(evidence.get('sourceSha256',''))):
                raise RuleError('Flexfield ' + field + ' requires exact deployed context, storage mapping and hash-bound environment evidence.')
            maximum = evidence.get('maxLength')
            if maximum is not None:
                if not isinstance(maximum,int) or isinstance(maximum,bool) or maximum <= 0 or evidence.get('lengthUnit') not in {'characters','bytes'}:
                    raise RuleError('Invalid flexfield size contract.')
                size = len(str(value)) if evidence['lengthUnit'] == 'characters' else len(str(value).encode('utf-8'))
                if size > maximum:
                    raise RuleError('Flexfield ' + field + ' exceeds its verified value-set maximum; supply corrected text.')
            if 'allowedValues' in evidence and value not in evidence['allowedValues']:
                raise RuleError('Flexfield value is outside its verified value-set domain.')
        if op['entity'] in PARENTS:
            parent, parent_fields, child_fields = PARENTS[op['entity']]
            matches = [r for r in rows[parent] if all(r.get(p) == str(op['targetKey'].get(c, '')) for p,c in zip(parent_fields, child_fields))]
            if len(matches) != 1:
                raise RuleError('Missing or ambiguous physical-to-logical parent context; do not discard EnterpriseId.')
        current = next(r for r in rows[op['entity']] if all(r[k] == str(v) for k,v in op['targetKey'].items()))
        if op['entity'] == CAT and len([r for r in rows[CAT] if r[PARENT] == name and r[USE+'.BuName'] == current[USE+'.BuName'] and r['PaymentMethodCode'] == current['PaymentMethodCode']]) != 1:
            raise RuleError('Payment method must be unique within the exact BU account use, independently of category.')
        if op['entity'] == GRANT and current.get('GranteeType') == 'USER' and len([r for r in rows[GRANT] if r[PARENT] == name and r.get('GranteeType') == 'USER' and r['UserRoleName'].casefold() == current['UserRoleName'].casefold()]) != 1:
            raise RuleError('User grant identity is case-insensitive; duplicate principal for this account.')
        start, end = current.get('StartDate'), current.get('EndDate')
        if start and end and _date(start, 'StartDate') > _date(end, 'EndDate'):
            raise RuleError('StartDate must not follow EndDate.')
        if op['entity'] == ROOT:
            previous = next((r for r in baseline.rows[ROOT] if r['BankAccountName'] == name), {})
            segments = values.get('AssetSegments')
            if op['action'] == 'create' and segments and not any(
                child['entity'] == GL and child['action'] == 'create'
                and _root_key(child) == name and child['values'].get('AssetSegments') == segments
                for child in blueprint['operations']
            ):
                raise RuleError('Cash GL Account requires a matching GL account create for the intended business unit.')
            for flag in ['ApUseAllowedFlag','ArUseAllowedFlag']:
                if values.get(flag) == 'Y' and previous.get(flag) != 'Y' and not any(r[PARENT] == name for r in rows[USE]):
                    raise RuleError('Enabling Payables or Receivables requires a qualified BU-use design.')
            if 'MultiCashReconEnabledFlag' in values and op['action'] == 'update' and not blueprint['resolvedScope'].get('hiddenStateAcknowledgement'):
                raise RuleError('Multi-cash reconciliation can rebuild hidden cash CCIDs; disclose the exact effect and verification limitation.')
        if op['entity'] == DOC:
            if root.get('ApUseAllowedFlag') != 'Y':
                raise RuleError('Payment documents require root Payables use enabled.')
            if 'Status' in values and values['Status'] not in {'Y', 'N'}:
                raise RuleError('Payment document Status must be Y or N.')
            first = _integer(current.get('FirstAvailableDocumentNum', ''), 'FirstAvailableDocumentNum')
            if first <= 0:
                raise RuleError('FirstAvailableDocumentNum must be positive.')
            last = current.get('LastAvailableDocumentNumber', '')
            if current.get('PaperStockType') == 'PRENUMBERED' and not last:
                raise RuleError('PRENUMBERED requires LastAvailableDocumentNumber.')
            if last and _integer(last, 'LastAvailableDocumentNumber') <= first:
                raise RuleError('LastAvailableDocumentNumber must exceed first available.')
            if current.get('AttachedRemittanceStubFlag') == 'Y' and _integer(current.get('NumberOfLinesPerRemitStub', ''), 'NumberOfLinesPerRemitStub') <= 0:
                raise RuleError('An attached remittance stub requires positive line count.')
            if values.get('Status') == 'N':
                evidence = blueprint['resolvedScope'].get('applicationDateEvidence', {})
                if not evidence.get('source') or not evidence.get('date'):
                    raise RuleError('Status N requires verified application-date evidence for the derived InactiveDate.')
                _date(evidence['date'], 'Application date')
            if op['action'] == 'update' and 'LastIssuedDocumentNumber' in values:
                original = next(r for r in baseline.rows[DOC] if all(r.get(k) == str(v) for k,v in op['targetKey'].items()))
                if _integer(values['LastIssuedDocumentNumber'], 'LastIssuedDocumentNumber') < _integer(original['LastIssuedDocumentNumber'], 'LastIssuedDocumentNumber'):
                    raise RuleError('LastIssuedDocumentNumber cannot be decreased; an evidence override cannot waive this known rule.')
        if op['entity'] == BOOK:
            first = _integer(current['StartNumber'], 'StartNumber')
            last = _integer(current['EndNumber'], 'EndNumber')
            if first <= 0 or last < first:
                raise RuleError('Checkbook numbers require a positive ordered range.')
            parent = next(r for r in rows[DOC] if r[PARENT] == name and r['PaymentDocumentName'] == op['targetKey'][DOC + '.PaymentDocumentName'])
            if first < _integer(parent['FirstAvailableDocumentNum'], 'FirstAvailableDocumentNum') or (parent.get('LastAvailableDocumentNumber') and last > _integer(parent['LastAvailableDocumentNumber'], 'LastAvailableDocumentNumber')):
                raise RuleError('Checkbook range must be within the payment document range.')


def preservation_effect_fields(entity, operation):
    fields = {'ValidateCountrySpecific'} if entity['name'] == ROOT else set()
    if entity['name'] == DOC and 'Status' in operation.get('values', {}):
        fields.add('InactiveDate')
    return fields


def candidate_rows(contract, baseline, blueprint, output):
    """Carry required ancestors without changing their independent business state."""
    entities = {e['name']: e for e in contract['package']['entities']}
    effective = _effective_rows(contract, baseline, blueprint)
    for name in reversed(list(output)):
        if name not in PARENTS:
            continue
        parent, parent_fields, child_fields = PARENTS[name]
        for child in list(output[name]):
            matches = [r for r in effective[parent] if all(r.get(p) == child.get(c) for p,c in zip(parent_fields, child_fields))]
            if len(matches) != 1:
                raise RuleError('Candidate ancestor context is missing or ambiguous.')
            row = dict(matches[0])
            key = tuple(row[f] for f in entities[parent]['keyFields'])
            if not any(tuple(r[f] for f in entities[parent]['keyFields']) == key for r in output[parent]):
                for audit in entities[parent]['auditFields']:
                    row[audit] = ''
                output[parent].append(row)
    for root in output[ROOT]:
        root['ValidateCountrySpecific'] = 'Y'
    for entity in entities.values():
        output[entity['name']].sort(key=lambda row: tuple(row[f] for f in entity['keyFields']))
    return output


def reconcile_requested_value(entity, operation, field, requested, candidate, current, blueprint):
    """Prove the document's transient Status through its stored setter effect."""
    if entity['name'] != DOC or field != 'Status':
        return None
    raw = '' if current is None else current.get('Status', '')
    actual_date = '' if current is None else current.get('InactiveDate', '')
    sources = entity.get('createFields', {}).get('Status', {}).get('sourceIds', [])
    passed = bool(current is not None and sources and requested in {'Y', 'N'}
                  and candidate == requested and raw in {'', requested})
    expected_date = ''
    if requested == 'Y':
        passed = passed and actual_date == ''
    elif requested == 'N':
        evidence = (blueprint or {}).get('resolvedScope', {}).get('applicationDateEvidence', {})
        expected_date = evidence.get('date', '')
        passed = passed and bool(evidence.get('source') and expected_date and actual_date)
        if passed:
            try:
                passed = _date(expected_date, 'Application date') == _date(actual_date, 'InactiveDate')
            except RuleError:
                passed = False
    result = {'passed': bool(passed), 'equivalence': None}
    if passed:
        result['equivalence'] = {
            'ruleId': 'CEBA.DOCUMENT.STATUS.STORED_EFFECT',
            'entity': DOC, 'field': 'Status', 'canonicalValue': requested,
            'rawValues': {'requested': requested, 'candidate': candidate, 'persisted': raw},
            'storedEffect': {'field': 'InactiveDate', 'expected': expected_date, 'persisted': actual_date},
            'semanticValue': 'Transient Status command verified through the exact stored InactiveDate effect',
            'contractEvidence': list(sources) + [
                'BankAccountPaymentDocumentEO.xml: Status IsPersistent=false; ColumnName=$none$',
                'BankAccountPaymentDocumentEOImpl.setStatus: N sets database date; Y clears InactiveDate',
            ],
        }
    return result


def rollback_value(entity, field, original):
    if entity['name'] != DOC or field != 'Status':
        return None
    if original.get('InactiveDate', '') or original.get('Status', '') not in {'', 'Y'}:
        raise RuleError('Cannot restore a prior inactive date through transient Status: N writes the current database date, not the historical date.')
    return 'Y'


def verify_forward_values(entity, operation, current, blueprint=None):
    """Do not overwrite intervening changes while deriving a restoration."""
    for field, requested in operation['values'].items():
        status = reconcile_requested_value(entity, operation, field, str(requested), str(requested), current, blueprint)
        if status is not None:
            if status['passed']:
                continue
            raise RuleError('Fresh restoration baseline does not match the forward result for Status and its stored InactiveDate effect.')
        actual = current.get(field, '')
        if str(requested) == actual:
            continue
        if operation['action'] == 'create' and field in entity.get('nonPersistedFields', {}) and actual == '':
            continue
        declared = entity.get('types', {}).get(field, '').lower()
        if declared == 'date' and requested and actual and _date(requested, field) == _date(actual, field):
            continue
        raise RuleError('Fresh restoration baseline does not match the forward result for ' + field + '; investigate concurrent or partial persistence.')


def reconciliation_effects(contract, blueprint, baseline, candidate, persisted):
    """Verify source-derived effects separately, retaining preservation checks."""
    matrix = []
    entities = {e['name']: e for e in contract['package']['entities']}
    for op in blueprint['operations']:
        name = op['entity']
        selected = [r for r in persisted.rows[name] if all(r.get(k) == str(v) for k,v in op['targetKey'].items())]
        if len(selected) != 1:
            continue  # Standard target requirements report the missing/duplicate row.
        row = selected[0]
        if name == ROOT:
            serialized = [r for r in candidate.rows[ROOT] if r['BankAccountName'] == _root_key(op)]
            valid = len(serialized) == 1 and serialized[0].get('ValidateCountrySpecific') == 'Y'
            prior = next((r for r in baseline.rows[ROOT] if r['BankAccountName'] == _root_key(op)), {})
            valid = valid and row.get('ValidateCountrySpecific','') in {'', 'Y', prior.get('ValidateCountrySpecific','')}
            matrix.append({'requirementId':op['id']+'.COUNTRY_CONTROL', 'requirement':'Serialize the protected country-validation control; it is not a persisted business change.',
                           'requested':'Y in candidate; source-qualified transient export', 'candidate':'Y' if serialized else 'missing',
                           'persisted':row.get('ValidateCountrySpecific',''), 'passed':valid,'detail':'Source import control; does not enable a disabled site profile.'})
        if name == DOC and 'Status' in op['values']:
            expected = blueprint['resolvedScope'].get('applicationDateEvidence', {}).get('date','') if op['values']['Status'] == 'N' else ''
            actual = row.get('InactiveDate','')
            passed = bool(expected and actual and _date(expected,'Application date') == _date(actual,'InactiveDate')) if expected else actual == ''
            matrix.append({'requirementId':op['id']+'.INACTIVE_DATE', 'requirement':'Verify Status setter-derived InactiveDate.',
                           'requested':expected,'candidate':'Status setter effect','persisted':actual,'passed':passed,
                           'detail':'Compare to verified application-date evidence, never workstation time.'})
    # Ancestor rows are context, not independent business updates. Protect every
    # ancestor's non-audit/non-control value through the existing baseline-row
    # matrix; verify the generated root control even for child-only requests.
    for root in candidate.rows[ROOT]:
        if root.get('ValidateCountrySpecific') != 'Y':
            matrix.append({'requirementId':'CEBA.ANCESTOR_CONTROL','requirement':'Protected root control',
                           'requested':'Y','candidate':root.get('ValidateCountrySpecific'),'persisted':'not applicable',
                           'passed':False,'detail':'Required for every imported root anchor.'})
    return matrix
