#!/usr/bin/env python3
"""Read-only target accounting resolver for receipt-method bank assignments.

Uses existing Core OAuth/GET transport. Never creates GL combinations, changes
bank setup, or imports FSM data. Offline verification binds retained observations.
"""
from __future__ import annotations
import argparse
import copy
import csv
import datetime as dt
import hashlib
import io
import json
from pathlib import Path
import re
import sys
import urllib.parse
import zipfile
from xml.etree import ElementTree
from typing import Any

import fsm_task_adapter as adapter
import bank_account_defaults as bank_defaults

INSTANCE = 'ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_INSTANCE.csv'
SEGMENT = 'ORA_FND_APP_KEY_FLEXFIELD_STRUCTURE_SEGMENT.csv'
TASK_CODE = 'GL_MANAGE_CHARTS_OF_ACCOUNTS_STRUCTURE_INSTANCES'
FIXED_FIELDS = frozenset(('AccountType','JgzzReconFlag','DetailBudgetingAllowedFlag','FinancialCategory',
    'Reference5','Reference3','DetailPostingAllowedFlag','Reference4','SummaryFlag','StartDateActive',
    'EndDateActive','EnabledFlag','_CODE_COMBINATION_ID','_CHART_OF_ACCOUNTS_ID','@context','links'))
SCHEMA = 'rcm-target-accounting-validation-v1'

class ResolutionError(RuntimeError):
    """Target evidence is missing, ambiguous, stale, or ineligible."""


class AccountFollowUp(ResolutionError):
    """Only unresolved roles are exposed as one consolidated business question."""
    def __init__(self, questions):
        self.questions = questions
        super().__init__('Please provide or correct only these accounts: ' + '; '.join(
            q['operationId'] + ' / ' + q['account'] + ': ' + q['reason'] for q in questions))


def _role_label(field):
    return re.sub(r'(?<!^)(?=[A-Z])', ' ', field.removesuffix('CcidSegments'))


def _design_defaults(defaults):
    # Keep volatile export observations in the bound report, not the business
    # design: refreshing identical defaults must not change its confirmation.
    return [{k: v for k, v in item.items()
             if not (item.get('sourceTask') == bank_defaults.TASK
                     and k in ('sourceSha256', 'sourceObservedAt'))}
            for item in defaults]

def _one(rows: list[dict[str, Any]], label: str) -> dict[str, Any]:
    if len(rows) != 1:
        raise ResolutionError(f'{label} must have exactly one exact match.')
    return rows[0]


def _get(config: dict[str, Any], resource: str, q: str, *, offset: int = 0) -> dict[str, Any]:
    import data_loader_metadata as metadata
    url = config['host'] + '/fscmRestApi/resources/11.13.18.05/' + resource + '?' + urllib.parse.urlencode(
        {'q': q, 'onlyData': 'true', 'limit': 500, 'offset': offset, 'totalResults': 'true'})
    return metadata.get_json(url, config['auth'], stage='Receipt Methods accounting validation')


def _page(value: Any, offset: int) -> tuple[list[dict[str, Any]], bool]:
    if (not isinstance(value, dict) or not isinstance(value.get('items'), list)
            or len(value['items']) > 500 or any(not isinstance(x, dict) for x in value['items'])
            or type(value.get('hasMore')) is not bool
            or type(value.get('offset')) is not int or value['offset'] != offset
            or type(value.get('count')) is not int or value['count'] != len(value['items'])
            or (value['hasMore'] and not value['items'])):
        raise ResolutionError('Incomplete or malformed account lookup pagination; existence is unknown.')
    return value['items'], value['hasMore']


def _configuration(path: Path, baseline: Any, chart: dict[str, Any]) -> tuple[dict[str, str], list[dict[str, str]], str]:
    try:
        path = adapter.safe_local_path(path)
        data = path.read_bytes()
        if len(data) > 32 * 1024 * 1024:
            raise ResolutionError('COA configuration export is too large.')
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            infos = z.infolist()
            if (len(infos) > 100 or len({x.filename for x in infos}) != len(infos)
                    or sum(x.file_size for x in infos) > 64 * 1024 * 1024
                    or any(x.flag_bits & 1 or x.file_size > 16 * 1024 * 1024 for x in infos)):
                raise ResolutionError('Unsafe or oversized COA export.')
            xml = z.read('ASM_SETUP_CSV_METADATA.xml')
            if b'<!DOCTYPE' in xml.upper() or b'<!ENTITY' in xml.upper() or b'\x00' in xml:
                raise ResolutionError('Unsupported COA metadata XML.')
            root = ElementTree.fromstring(xml)
            def field(name):
                matches = [x.text or '' for x in root.iter() if x.tag.rsplit('}',1)[-1] == name]
                return matches[0] if len(matches) == 1 else ''
            if (field('ObjectShortName') != TASK_CODE or field('ProcessStatus') != 'COMPLETED'
                    or field('ProcessType') != 'EXPORT' or field('ProcessEnv') != baseline.metadata['ProcessEnv']
                    or field('ProcessRelease') != baseline.metadata['ProcessRelease']):
                raise ResolutionError('COA export task, environment, release or completion does not match this baseline.')
            observed = dt.datetime.fromisoformat(field('ProcessEndDate').replace('Z', '+00:00'))
            if observed.utcoffset() is None:
                # Native Fusion exports may omit the timezone. Do not assign one:
                # freshness can instead come from the observed new export run.
                observation_path = path.with_name(path.name + '.observation.json')
                try:
                    observation = json.loads(adapter.safe_local_path(observation_path).read_text(encoding='utf-8'))
                    def instant(name):
                        value = dt.datetime.fromisoformat(observation[name].replace('Z', '+00:00'))
                        if value.utcoffset() is None:
                            raise ValueError('Observation needs a timezone.')
                        return value.astimezone(dt.timezone.utc)
                    started, completed, seen = [instant(k) for k in ('startedAt', 'completedAt', 'observedAt')]
                    now = dt.datetime.now(dt.timezone.utc)
                    if (observation.get('schemaVersion') != 'rcm-coa-export-observation-v1'
                            or observation.get('source') != 'shared.setup-export.task-level-export'
                            or observation.get('taskCode') != TASK_CODE
                            or observation.get('status') != 'COMPLETED'
                            or observation.get('processCompletedFlag') is not True
                            or not re.fullmatch(r'[1-9][0-9]*', str(observation.get('processId', '')))
                            or observation.get('artifactSha256') != hashlib.sha256(data).hexdigest()
                            or observation.get('environment') != field('ProcessEnv')
                            or observation.get('release') != field('ProcessRelease')
                            or not now-dt.timedelta(hours=24) <= started <= completed <= seen <= now+dt.timedelta(seconds=300)):
                        raise ValueError('Export observation is stale or does not match this ZIP.')
                    observed = started
                except (OSError, ValueError, KeyError, TypeError) as exc:
                    raise ResolutionError('COA export has no timezone. Obtain a fresh export with export_account_configuration.py and retain its matching observation receipt.') from exc
            observed = observed.astimezone(dt.timezone.utc)
            age = (dt.datetime.now(dt.timezone.utc)-observed).total_seconds()
            if not -300 <= age <= 86400:
                raise ResolutionError('COA configuration export is stale or future-dated; obtain a fresh export.')
            def rows(name):
                reader = csv.DictReader(io.StringIO(z.read(name).decode('utf-8-sig')))
                headers = reader.fieldnames
                if not headers or len(headers) != len(set(headers)):
                    raise ResolutionError('Malformed COA CSV headers.')
                result = list(reader)
                if any(None in row or any(v is None for v in row.values()) for row in result):
                    raise ResolutionError('Malformed COA CSV rows.')
                return [r for r in result if r.get('FND_APP_KEY_FLEXFIELD.KeyFlexfieldCode') == 'GL#'
                        and r.get('FND_APP_KEY_FLEXFIELD.ApplicationId') == '101']
            instance = _one([r for r in rows(INSTANCE) if r.get('StructureInstanceCode') == chart.get('StructureInstanceCode')], 'Exported COA instance')
            segments = [r for r in rows(SEGMENT) if r.get('KEY_FLEXFIELD_STRUCTURE.StructureCode') == instance.get('StructureCode') and r.get('EnabledFlag') == 'Y']
    except (OSError, KeyError, ValueError, zipfile.BadZipFile, ElementTree.ParseError, RuntimeError) as exc:
        if isinstance(exc, ResolutionError):
            raise
        raise ResolutionError('Cannot read a complete matching COA configuration export.') from exc
    columns = [r.get('ColumnName','') for r in segments]
    if (not segments or len(columns) != len(set(columns))
            or any(not re.fullmatch(r'SEGMENT(?:[1-9]|[12][0-9]|30)', c) for c in columns)):
        raise ResolutionError('COA physical segment mapping is incomplete or ambiguous.')
    return instance, sorted(segments, key=lambda r: int(r['ColumnName'][7:])), hashlib.sha256(data).hexdigest()


def _normalized(value: str) -> str:
    # Fusion encodes punctuation in dynamic attribute names, e.g. Sub_2DAccount.
    value = re.sub(r'_([0-9][0-9A-Fa-f])', lambda m: chr(int(m[1],16)), value)
    return re.sub('[^a-z0-9]', '', value.casefold())


def _mapping(row: dict[str, Any], segments: list[dict[str, str]]) -> list[str]:
    keys = set(row)-FIXED_FIELDS
    mapped = []
    for segment in segments:
        key = None
        for field in ('SegmentCode','Name','ColumnName'):
            wanted = segment.get(field,'')
            if not wanted:
                continue
            matches = [k for k in keys if _normalized(k) == _normalized(wanted)]
            if len(matches) > 1:
                raise ResolutionError('Account LOV segment mapping is ambiguous.')
            if matches:
                key = matches[0]
                break
        if key is None or key in mapped:
            raise ResolutionError('Account LOV does not expose a complete unique segment mapping.')
        mapped.append(key)
    if set(mapped) != keys:
        raise ResolutionError('Account LOV dynamic fields differ from the exported COA segments.')
    return mapped



def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':')).encode()).hexdigest()


def _id(value, label):
    text = str(value)
    if not re.fullmatch(r'[1-9][0-9]*', text):
        raise ResolutionError(label + ' is unresolved.')
    return text


def _flag(value, label):
    if value is True or value == 'Y':
        return True
    if value is False or value == 'N':
        return False
    raise ResolutionError(label + ' is missing or unsupported; cannot infer eligibility.')


def _day(value, label):
    try:
        # Native export date normalization belongs to the adapter. REST dates
        # here must be ISO date or midnight date-time, not a locale guess.
        if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}(?:T00:00:00(?:\.0+)?(?:Z|[+-]00:00)?)?', value):
            raise ValueError()
        return dt.date.fromisoformat(value[:10])
    except ValueError as exc:
        raise ResolutionError(label + ' needs an exact ISO date.') from exc


def _window(row, start, end):
    for field in ('StartDateActive', 'EndDateActive'):
        if field not in row:
            raise ResolutionError('Account effective-date evidence is missing.')
    first = _day(start, 'Assignment start date')
    last = _day(end, 'Assignment end date') if end else None
    if last and last < first:
        raise ResolutionError('Assignment end precedes start.')
    if row['StartDateActive'] and _day(row['StartDateActive'], 'Account start date') > first:
        raise ResolutionError('Account is not active at the assignment start date.')
    if row['EndDateActive']:
        if last is None or _day(row['EndDateActive'], 'Account end date') < last:
            raise ResolutionError('Account does not cover the entire requested effective period.')


def _collection(config, resource, query, observations, get):
    result = []; offset = 0; identities = set()
    for _ in range(100):
        raw = get(config, resource, query, offset=offset)
        rows, more = _page(raw, offset)
        # Retain the exact response payload, not tokens/headers/configuration.
        observations.append({'resource': resource, 'query': query, 'offset': offset, 'response': raw})
        for row in rows:
            identity = _digest(row)
            if identity in identities:
                raise ResolutionError('Repeated lookup row; pagination is not stable.')
            identities.add(identity)
        result.extend(rows)
        offset += len(rows)
        if not more:
            return result
    raise ResolutionError('Lookup exceeded bounded pagination; completeness is unknown.')


def _context(config, bu_name, observations, get):
    escaped = bu_name.replace("'", "''")
    bus = _collection(config, 'finBusinessUnitsLOV', f"BusinessUnitName='{escaped}'", observations, get)
    bu = _one([r for r in bus if r.get('BusinessUnitName') == bu_name], 'Business unit')
    if not _flag(bu.get('ActiveFlag'), 'Business unit active flag'):
        raise ResolutionError('Business unit is inactive.')
    ledger_id = _id(bu.get('PrimaryLedgerId'), 'Primary ledger')
    ledgers = _collection(config, 'ledgersLOV', f'LedgerId={ledger_id}', observations, get)
    ledger = _one([r for r in ledgers if str(r.get('LedgerId')) == ledger_id], 'Primary ledger')
    coa = _id(ledger.get('ChartOfAccountsId'), 'Chart of accounts')
    charts = _collection(config, 'chartOfAccountsLOV', f'StructureInstanceNumber={coa}', observations, get)
    chart = _one([r for r in charts if str(r.get('StructureInstanceNumber')) == coa], 'Chart of accounts')
    if not _flag(chart.get('EnabledFlag'), 'Chart enabled flag'):
        raise ResolutionError('Chart of accounts is disabled.')
    return ledger_id, coa, chart, ledger.get('Name') or ledger.get('LedgerName')


def _vectors(rows, segments, coa):
    result = []; seen = set()
    indexes = [int(s['ColumnName'][7:]) - 1 for s in segments]
    for row in rows:
        ccid = _id(row.get('_CODE_COMBINATION_ID'), 'Combination identity')
        if str(row.get('_CHART_OF_ACCOUNTS_ID')) != coa or ccid in seen:
            raise ResolutionError('Wrong chart or repeated combination identity.')
        seen.add(ccid)
        slots = [''] * 30
        for index, key in zip(indexes, _mapping(row, segments), strict=True):
            value = '' if row[key] is None else row[key]
            if not isinstance(value, str) or '\n' in value or '\r' in value:
                raise ResolutionError('A configured account segment has an unsupported value type.')
            slots[index] = value
        # Incomplete/summary combinations elsewhere in the chart do not make
        # an unrelated exact account unusable. They cannot be valid matches.
        if any(not slots[index] for index in indexes):
            continue
        result.append((row, '\n'.join(slots) + '\n'))
    return result


def resolve(config, baseline, contract, design, coa_path, *, get=_get, bank_path=None):
    """Resolve all affected roles atomically. No partial report on failure."""
    bp = adapter._normalized_blueprint(contract, copy.deepcopy(design))
    entity = adapter._entity_map(contract)[adapter.ACCOUNT_ENTITY]
    fields = {f for f in entity['headers'] if f.endswith('CcidSegments')}
    before_index = adapter._row_index(baseline, entity)
    host = urllib.parse.urlparse(config['host'])
    export_host = urllib.parse.urlparse(baseline.metadata['ProcessEnv'])
    # ProcessEnv may be a URL or an exact host; environment label is not an origin.
    baseline_host = export_host.hostname or baseline.metadata['ProcessEnv'].rstrip('/')
    if re.fullmatch(r'[A-Za-z0-9-]+', baseline_host):
        # Fusion ProcessEnv is normally the pod label, not a URL.
        baseline_host = baseline_host.lower() + '.' + (host.hostname or '').partition('.')[2]
    if host.scheme != 'https' or host.username or host.password or host.port not in (None, 443) or host.path not in ('', '/') or host.query or host.fragment or host.hostname != baseline_host:
        raise ResolutionError('REST origin does not match the exact current-export environment.')
    observations = []; proofs = []; cached = {}; questions = []
    default_evidence = copy.deepcopy(bp['explicitDefaults'])
    bank = bank_defaults.read_bank_export(bank_path, baseline) if bank_path and any(
        op['entity'] == adapter.ACCOUNT_ENTITY and op['action'] == 'create'
        for op in bp['operations']) else None
    for op in bp['operations']:
        if op['entity'] != adapter.ACCOUNT_ENTITY:
            continue
        key = adapter._target_tuple(entity, op['targetKey'])
        before = before_index.get(key, {})
        row = {**before, **op['targetKey'], **op['values']}
        changed = fields if op['action'] == 'create' else {
            f for f in fields & set(op['values']) if not adapter._field_values_equal(entity, f, row.get(f, ''), before.get(f, ''))}
        if not changed:
            continue
        if op['action'] == 'create' and key in before_index:
            raise ResolutionError(op['id'] + ': assignment already exists; clarify update intent.')
        if op['action'] == 'update' and not before:
            raise ResolutionError(op['id'] + ': exact update target is absent.')
        if op['action'] == 'create' and bank is None and any(
                f not in op['values'] for f in adapter.MANDATORY_ACCOUNT_FIELDS):
            raise ResolutionError('Inspect a fresh bank export with --bank-export before asking for omitted accounts.')
        bu = row['BuName']
        if bu not in cached:
            ledger_id, coa, chart, ledger_name = _context(config, bu, observations, get)
            instance, segments, config_hash = _configuration(Path(coa_path), baseline, chart)
            if instance.get('EnabledFlag') != 'Y':
                raise ResolutionError('Exported COA instance is disabled.')
            rows = _collection(config, 'accountCombinationsLOV', f'_CHART_OF_ACCOUNTS_ID={coa}', observations, get)
            cached[bu] = (ledger_id, coa, _vectors(rows, segments, coa), config_hash,
                          ledger_name)
        ledger_id, coa, accounts, config_hash, ledger_name = cached[bu]
        roles = {}
        applicability = design.get('accountingApplicability', {}).get(op['id'], {})
        if bank is not None and op['action'] == 'create':
            defaults, provenance = bank_defaults.discover(bank, op, ledger_name, applicability)
            op['values'].update(defaults)
            bp['explicitDefaults'].extend(_design_defaults(provenance))
            default_evidence.extend(provenance)
            row.update(defaults)
        for field in sorted(changed):
            value = row.get(field, '')
            if not str(value or '').strip():
                reason = applicability.get(field)
                if field in adapter.MANDATORY_ACCOUNT_FIELDS or not isinstance(reason, str) or not reason.strip():
                    questions.append({'operationId': op['id'], 'field': field,
                        'account': _role_label(field), 'reason': 'No usable default or explicit account; which account should be used?'})
                    continue
                roles[field] = {'status': 'not_applicable', 'reason': reason.strip()}
                continue
            try:
                matches = [(r, native) for r, native in accounts if adapter._account_value_matches(value, native)]
                account, native = _one(matches, _role_label(field) + ' account')
                if (not _flag(account.get('EnabledFlag'), 'Account enabled flag')
                        or _flag(account.get('SummaryFlag'), 'Account summary flag')
                        or not _flag(account.get('DetailPostingAllowedFlag'), 'Account posting flag')):
                    raise ResolutionError('Account is disabled, summary, or posting prohibited.')
                start, end = row['StartDate'], row.get('EndDate', '')
                _window(account, start, end)
            except ResolutionError as exc:
                questions.append({'operationId': op['id'], 'field': field,
                    'account': _role_label(field), 'reason': str(exc)})
                continue
            roles[field] = {'status': 'valid', 'codeCombinationId': str(account['_CODE_COMBINATION_ID']),
                'ledgerId': ledger_id, 'chartOfAccountsId': coa, 'enabled': True, 'summary': False,
                'detailPostingAllowed': True, 'validForStartDate': start, 'validForEndDate': end,
                'nativeValue': native}
        proofs.append({'operationId': op['id'], 'evidence': {
            'environment': baseline.metadata['ProcessEnv'], 'release': baseline.metadata['ProcessRelease'],
            'baselineSha256': baseline.archive_sha256, 'targetKey': op['targetKey'],
            'ledgerId': ledger_id, 'chartOfAccountsId': coa, 'roles': roles,
            'coaConfigurationSha256': config_hash}})
    if questions:
        raise AccountFollowUp(questions)
    if not proofs:
        raise ResolutionError('No new or changed accounting values require resolution.')
    report = {'schemaVersion': SCHEMA, 'status': 'passed',
        'observedAt': dt.datetime.now(dt.timezone.utc).isoformat(),
        'taskCode': contract['task']['code'], 'origin': config['host'].rstrip('/'),
        'baselineSha256': baseline.archive_sha256, 'operationsSha256': _digest(bp['operations']),
        'proofs': proofs, 'observations': observations,
        'bankDefaults': default_evidence,
        'limits': 'Existing combination attributes only; no dynamic insertion, SOAP, account creation, or cross-validation simulation. Bank/method compatibility is a separate prerequisite.'}
    return report, bp


def attach(report, bp, reference, digest):
    resolved = copy.deepcopy(bp)
    ids = {p['operationId'] for p in report['proofs']}
    resolved['prerequisites'] = [p for p in resolved.get('prerequisites', [])
        if not (p.get('field') == 'AccountingCombinations' and p.get('operationId') in ids)]
    for proof in report['proofs']:
        evidence = copy.deepcopy(proof['evidence'])
        evidence['source'] = {'kind': 'target-accounting-validation', 'reference': reference, 'sha256': digest}
        resolved['prerequisites'].append({'entity': adapter.ACCOUNT_ENTITY, 'field': 'AccountingCombinations',
            'operationId': proof['operationId'], 'status': 'satisfied', 'evidence': evidence})
    return resolved


def verify(report_path, design, baseline, contract):
    raw = adapter.safe_local_path(Path(report_path)).read_bytes()
    report = json.loads(raw)
    bp = adapter._normalized_blueprint(contract, design)
    observed = dt.datetime.fromisoformat(report['observedAt'].replace('Z', '+00:00'))
    if observed.utcoffset() is None or not -300 <= (dt.datetime.now(dt.timezone.utc)-observed).total_seconds() <= 86400:
        raise ResolutionError('Accounting report is stale or has no timezone.')
    if (report.get('schemaVersion') != SCHEMA or report.get('status') != 'passed'
            or report.get('baselineSha256') != baseline.archive_sha256
            or report.get('operationsSha256') != _digest(bp['operations'])
            or _design_defaults(report.get('bankDefaults', [])) != bp['explicitDefaults']
            or not report.get('observations')):
        raise ResolutionError('Accounting report does not match this design/baseline.')
    expected = attach(report, bp, Path(report_path).name, hashlib.sha256(raw).hexdigest())
    actual_proofs = [p for p in bp.get('prerequisites', []) if p.get('field') == 'AccountingCombinations']
    expected_proofs = [p for p in expected['prerequisites'] if p.get('field') == 'AccountingCombinations']
    if actual_proofs != expected_proofs:
        raise ResolutionError('Retained report hash or contents differ from the design.')
    adapter._accounting_resolutions(contract, bp, baseline)
    return {'status': 'passed', 'reportSha256': hashlib.sha256(raw).hexdigest(), 'resolvedOperations': len(report['proofs'])}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--baseline', type=Path, required=True)
    p.add_argument('--design', type=Path, required=True)
    p.add_argument('--properties', type=Path)
    p.add_argument('--coa-export', type=Path)
    p.add_argument('--bank-export', type=Path, help='Fresh exact-task bank export and observation; fills only omitted create accounts.')
    p.add_argument('--output-dir', type=Path)
    p.add_argument('--verify-report', type=Path)
    args = p.parse_args()
    contract = adapter._load_contract(Path(__file__).resolve().parent.parent/'e2e-adapter.json')
    baseline = adapter._read_package(args.baseline, contract)
    design = adapter._read_json(args.design)
    if args.verify_report:
        print(json.dumps(verify(args.verify_report, design, baseline, contract), indent=2))
        return 0
    if not all((args.properties, args.coa_export, args.output_dir)):
        p.error('Resolution requires --properties, --coa-export, and --output-dir.')
    args.output_dir = adapter.safe_local_path(args.output_dir)
    args.properties = adapter.safe_local_path(args.properties)
    if args.output_dir.exists():
        raise ResolutionError('Use a new output directory for each immutable attempt.')
    helper = adapter.trusted_repository_path('core/data-loader/scripts/data_loader_metadata.py')
    previous = sys.modules.get('data_loader_metadata')
    if previous is not None and Path(getattr(previous, '__file__', '')).resolve() != helper.resolve():
        raise ResolutionError('A different Core transport is already loaded; use a fresh process.')
    sys.path.insert(0, str(helper.parent))
    import data_loader_metadata as metadata
    config = metadata.read_config(args.properties, token_cache='auto', open_browser=False)
    report, bp = resolve(config, baseline, contract, design, args.coa_export, bank_path=args.bank_export)
    raw = (json.dumps(report, indent=2, ensure_ascii=False)+'\n').encode('utf-8')
    resolved = attach(report, bp, 'accounting-validation.json', hashlib.sha256(raw).hexdigest())
    adapter._accounting_resolutions(contract, resolved, baseline)
    adapter.safe_local_path(args.output_dir).mkdir(parents=True)
    metadata.write_private_artifact(args.output_dir/'accounting-validation.json', raw)
    metadata.write_private_artifact(args.output_dir/'resolved-design.json', (json.dumps(resolved, indent=2, ensure_ascii=False)+'\n').encode('utf-8'))
    print(json.dumps({'status': 'passed', 'resolvedOperations': len(report['proofs']), 'output': str(args.output_dir)}, indent=2))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except Exception as exc:
        # Core transport redacts its own errors. Never serialize config/auth.
        print('FOLLOW_UP_REQUIRED: ' + str(exc), file=sys.stderr)
        raise SystemExit(1)

