"""Exact bank/BU default discovery; no writes to Fusion and no GL validation bypass."""
from __future__ import annotations
import csv
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import re
import zipfile
from xml.etree import ElementTree
import fsm_task_adapter as adapter

TASK = 'CE_MANAGE_BANK_ACCOUNTS'
PARENT = 'CE_BANK_ACCOUNT_INFORMATION'
USE = 'CE_BANK_ACCOUNT_USE'
GL = 'CE_BANK_ACCOUNT_GL_ACCOUNT'
# Exact business roles, not neighboring account assignments or parent-ledger guesses.
DEFAULT_FIELDS = {
    'CashCcidSegments': 'AssetSegments',
    'OnAccountCcidSegments': 'OnAccountSegments',
    'UnappliedCcidSegments': 'UnappliedSegments',
    'UnidentifiedCcidSegments': 'UnidentifiedSegments',
    'ReceiptClearingCcidSegments': 'ReceiptClearingSegments',
    'RemittanceCcidSegments': 'RemittanceSegments',
    'FactorCcidSegments': 'FactorSegments',
    'BankChargesCcidSegments': 'BankChargesSegments',
}

class BankDefaultError(ValueError):
    pass

def _one(rows, label):
    if len(rows) != 1:
        raise BankDefaultError(label + ' needs one exact match; clarify the bank/BU/ledger.')
    return rows[0]

def _instant(value):
    result = dt.datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.utcoffset() is None:
        raise ValueError('Timezone required.')
    return result.astimezone(dt.timezone.utc)

def read_bank_export(path, baseline):
    """Require an actually observed, fresh, completed exact-task export."""
    path = adapter.safe_local_path(Path(path))
    try:
        data = path.read_bytes()
        if len(data) > 32 * 1024 * 1024:
            raise BankDefaultError('Bank export is too large.')
        digest = hashlib.sha256(data).hexdigest()
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            infos = archive.infolist()
            if (len(infos) > 100 or len({x.filename for x in infos}) != len(infos)
                    or sum(x.file_size for x in infos) > 64 * 1024 * 1024
                    or any(x.flag_bits & 1 or x.file_size > 16 * 1024 * 1024
                           or '/' in x.filename or '\\' in x.filename for x in infos)):
                raise BankDefaultError('Unsafe or oversized bank export.')
            xml = archive.read('ASM_SETUP_CSV_METADATA.xml')
            if b'<!DOCTYPE' in xml.upper() or b'<!ENTITY' in xml.upper() or b'\x00' in xml:
                raise BankDefaultError('Unsupported bank metadata XML.')
            root = ElementTree.fromstring(xml)
            def field(name):
                values = [x.text or '' for x in root.iter() if x.tag.rsplit('}', 1)[-1] == name]
                return values[0] if len(values) == 1 else ''
            if (field('ObjectShortName') != TASK or field('ProcessStatus') != 'COMPLETED'
                    or field('ProcessType') != 'EXPORT'
                    or field('ProcessEnv') != baseline.metadata['ProcessEnv']
                    or field('ProcessRelease') != baseline.metadata['ProcessRelease']):
                raise BankDefaultError('Bank export task, environment, release or completion differs from the baseline.')
            receipt = json.loads(adapter.safe_local_path(path.with_name(path.name+'.observation.json')).read_text(encoding='utf-8'))
            started, completed, observed = [_instant(receipt[k]) for k in ('startedAt','completedAt','observedAt')]
            now = dt.datetime.now(dt.timezone.utc)
            if (receipt.get('schemaVersion') != 'rcm-bank-export-observation-v1'
                    or receipt.get('source') != 'shared.setup-export.task-level-export'
                    or receipt.get('taskCode') != TASK or receipt.get('status') != 'COMPLETED'
                    or receipt.get('processCompletedFlag') is not True
                    or not re.fullmatch(r'[1-9][0-9]*', str(receipt.get('processId', '')))
                    or receipt.get('artifactSha256') != digest
                    or receipt.get('environment') != field('ProcessEnv')
                    or receipt.get('release') != field('ProcessRelease')
                    or not now-dt.timedelta(hours=24) <= started <= completed <= observed <= now+dt.timedelta(seconds=300)):
                raise BankDefaultError('Bank export observation is stale or does not bind this ZIP.')
            tables = {}
            for name in (PARENT, USE, GL):
                reader = csv.DictReader(io.StringIO(archive.read(name+'.csv').decode('utf-8-sig'), newline=''))
                if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
                    raise BankDefaultError('Malformed bank CSV headers.')
                rows = list(reader)
                if any(None in row or any(v is None for v in row.values()) for row in rows):
                    raise BankDefaultError('Malformed bank CSV row.')
                tables[name] = rows
            return {'tables': tables, 'sha256': digest, 'observedAt': receipt['observedAt']}
    except (OSError, KeyError, TypeError, ValueError, RuntimeError, zipfile.BadZipFile, ElementTree.ParseError) as exc:
        if isinstance(exc, BankDefaultError):
            raise
        raise BankDefaultError('Obtain a fresh bank export and its observation with export_account_configuration.py.') from exc

def _dates(row, first, last, label, *, require_start=True):
    required = ('StartDate', 'EndDate') if require_start else ('EndDate',)
    if any(k not in row for k in required):
        raise BankDefaultError(label + ' effective-date evidence is incomplete.')
    def day(value):
        return adapter._canonical_date_text(value, context=label)
    if row.get('StartDate') and day(row['StartDate']) > first:
        raise BankDefaultError(label + ' starts after the requested assignment.')
    if row.get('EndDate') and (not last or day(row['EndDate']) < last):
        raise BankDefaultError(label + ' does not cover the requested period.')

def discover(bank, op, ledger_name, applicability):
    """Return only omitted create defaults plus provenance. Never mutate input."""
    if op['action'] != 'create':
        return {}, []
    if not isinstance(ledger_name, str) or not ledger_name.strip():
        raise BankDefaultError('Exact primary-ledger name is unresolved.')
    row = {**op['targetKey'], **op['values']}
    name, bu = row['BankAccountName'], row['BuName']
    tables = bank['tables']
    parent = _one([r for r in tables[PARENT] if r.get('BankAccountName') == name], 'Bank account')
    use = _one([r for r in tables[USE] if r.get(PARENT+'.BankAccountName') == name
                and r.get('BuName') == bu], 'Receivables bank/BU use')
    if use.get('ArUseEnableFlag') != 'Y':
        raise BankDefaultError('Bank account is not enabled for Receivables in this BU.')
    if parent.get('ArUseAllowedFlag') == 'N':
        raise BankDefaultError('Bank account explicitly disallows Receivables use.')
    first, last = row['StartDate'], row.get('EndDate', '')
    if last and last < first:
        raise BankDefaultError('Assignment end precedes start.')
    _dates(parent, first, last, 'Bank account')
    _dates(use, first, last, 'Bank/BU use', require_start=False)
    if not parent.get('CurrencyCode') or not row.get('CurrencyCode'):
        raise BankDefaultError('Bank currency evidence is incomplete.')
    if row['CurrencyCode'] != parent['CurrencyCode'] and parent.get('MultiCurrencyAllowedFlag') != 'Y':
        raise BankDefaultError('Bank currency is incompatible with the assignment.')
    candidates = [r for r in tables[GL] if r.get(PARENT+'.BankAccountName') == name
                  and r.get(USE+'.BuName') == bu and r.get('Name') == ledger_name]
    # No scoped GL row means no defaults, not permission to use another BU.
    gl = _one(candidates, 'Bank/BU/ledger accounting defaults') if candidates else {}
    if 'Name' in op['values'] and op['values']['Name'] != ledger_name:
        raise BankDefaultError('Supplied accounting ledger differs from the BU primary ledger.')
    values = {} if 'Name' in op['values'] else {'Name': ledger_name}
    provenance = []
    for target, source in DEFAULT_FIELDS.items():
        # Explicit blank is an instruction, not omission. Optional non-applicability
        # must come from the reviewed task branch; do not activate unused roles.
        if target in op['values'] or (target not in adapter.MANDATORY_ACCOUNT_FIELDS and applicability.get(target)):
            continue
        if gl.get(source, '').strip():
            values[target] = gl[source]
            provenance.append({'operationId': op['id'], 'field': target,
                'value': gl[source], 'sourceTask': TASK, 'sourceMember': GL+'.csv',
                'sourceField': source, 'bankAccount': name, 'businessUnit': bu,
                'ledger': ledger_name, 'sourceSha256': bank['sha256'],
                'sourceObservedAt': bank['observedAt']})
    return values, provenance

