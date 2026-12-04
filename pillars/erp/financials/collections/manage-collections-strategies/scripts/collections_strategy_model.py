"""Pure Collections aggregate checks. No authentication, transport or execution.

Authority: task service view links, TL AltKey, work-link AltKey/Long type,
and segment service-VO projections recorded in the source register.
"""
from __future__ import annotations

from datetime import datetime
from decimal import Decimal, InvalidOperation
import re
import csv
import hashlib
import io
from pathlib import Path, PurePosixPath
import zipfile
import xml.etree.ElementTree as ET

GROUP = 'ORA_IEX_STRATEGY_TEMPLATE_GROUP'
TEMPLATE = 'ORA_IEX_STRATEGY_TEMPLATE'
TRANSLATION = 'ORA_COLLECTIONS_STRATEGY_TEMPLATE_TRANSLATED'
SEGMENT = 'ORA_COLLECTIONS_STRATEGY_SEGMENTS'
OTHER_SEGMENT = 'ORA_COLLECTIONS_OTHER_STRATEGY_SEGMENTS'
LINK = 'ORA_IEX_STRATEGY_WORK_TEMPLATE'
SEGMENT_LINK = 'ORA_COLLECTIONS_STRATEGY_SEGMENT_WORK_TEMPLATE'
OTHER_LINK = 'ORA_COLLECTIONS_OTHER_STRATEGY_SEGMENT_WORK_TEMPLATE'
FILTER = 'ORA_IEX_STRATEGY_OBJ_FILTER'

REFERENCE_SOURCES = {
    'task': ('ORA_IEX_MANAGE_COLLECTIONS_STRATEGY_TASKS', 'ORA_IEX_STRATEGY_TASK.csv'),
    'set': ('FND_MANAGE_REFERENCE_DATA_SETS', 'FND_APP_REFERENCE_DATA_SET.csv'),
    'transaction': ('AR_MANAGE_TRANSACTION_TYPES', 'AR_TRANSACTION_TYPE.csv'),
}


def _reference_source(receipt, kind, context, baseline):
    """Verify supplied native export bytes; acquisition/auth stay with the workflow.

    Coverage/authorization attestations are workflow inputs, not claims that a
    local ZIP authenticates its producer or proves tenant-wide visibility.
    """
    if not isinstance(receipt, dict):
        raise ValueError('REFERENCE_UNAVAILABLE: missing '+kind+' source receipt.')
    if receipt.get('outcome') == 'denied':
        raise ValueError('REFERENCE_DENIED: authorized read required; absence is unproven.')
    if (receipt.get('outcome') != 'success' or receipt.get('complete') is not True
            or receipt.get('authorized') is not True
            or receipt.get('coverage') != 'all-visible-task-rows'):
        raise ValueError('REFERENCE_UNAVAILABLE: incomplete or unauthorized '+kind+' evidence.')
    path = Path(str(receipt.get('path', '')))
    if path.is_symlink() or not path.is_file() or path.suffix.lower() != '.zip':
        raise ValueError('REFERENCE_UNAVAILABLE: source must be an existing regular ZIP.')
    if path.stat().st_size > 50_000_000:
        raise ValueError('REFERENCE_UNAVAILABLE: oversized source package.')
    raw = path.read_bytes()
    if (not re.fullmatch(r'[0-9a-f]{64}', str(receipt.get('sha256', '')))
            or hashlib.sha256(raw).hexdigest() != receipt['sha256']):
        raise ValueError('REFERENCE_STALE: source bytes differ from their reviewed binding.')
    task, member = REFERENCE_SOURCES[kind]
    try:
        with zipfile.ZipFile(io.BytesIO(raw)) as archive:
            infos = archive.infolist()
            names = [i.filename for i in infos]
            if (len(names) != len(set(names)) or sum(i.file_size for i in infos) > 50_000_000
                    or any(PurePosixPath(n.replace('\\', '/')).is_absolute()
                           or '..' in PurePosixPath(n.replace('\\', '/')).parts for n in names)):
                raise ValueError('REFERENCE_UNAVAILABLE: unsafe or oversized source package.')
            metadata = archive.read('ASM_SETUP_CSV_METADATA.xml')
            if b'<!DOCTYPE' in metadata.upper() or b'<!ENTITY' in metadata.upper():
                raise ValueError('REFERENCE_UNAVAILABLE: unsafe source metadata.')
            root = ET.fromstring(metadata)
            def text(name):
                values = [(e.text or '').strip() for e in root.iter()
                          if e.tag.rsplit('}', 1)[-1] == name]
                if len(values) != 1:
                    raise ValueError('REFERENCE_UNAVAILABLE: ambiguous metadata '+name)
                return values[0]
            if text('ObjectShortName') != task:
                raise ValueError('REFERENCE_WRONG_TASK: source task identity differs.')
            if (text('ProcessEnv') != context['environment']
                    or text('ProcessRelease') != baseline.metadata['ProcessRelease']):
                raise ValueError('REFERENCE_WRONG_ENVIRONMENT: source environment/release differs.')
            if text('ProcessStatus').upper() not in {'COMPLETED', 'SUCCEEDED', 'SUCCESS'}:
                raise ValueError('REFERENCE_UNAVAILABLE: source export did not succeed.')
            reader = csv.reader(io.StringIO(archive.read(member).decode('utf-8-sig'), newline=''))
            headers = next(reader, [])
            if not headers or len(headers) != len(set(headers)) or any(not h for h in headers):
                raise ValueError('REFERENCE_UNAVAILABLE: invalid source CSV header.')
            required = {'task': {'Name'}, 'set': {'SetCode'},
                        'transaction': {'Name', 'SetCode', 'Type', 'Status'}}[kind]
            if not required.issubset(headers):
                raise ValueError('REFERENCE_UNAVAILABLE: missing source identity/eligibility columns.')
            rows = []
            for row in reader:
                if len(row) != len(headers):
                    raise ValueError('REFERENCE_UNAVAILABLE: invalid source CSV row width.')
                rows.append(dict(zip(headers, row)))
            return rows
    except (OSError, RuntimeError, zipfile.BadZipFile, KeyError, UnicodeError, ET.ParseError, csv.Error) as exc:
        raise ValueError('REFERENCE_UNAVAILABLE: cannot read declared source contract.') from exc


def validate_reference_bindings(blueprint, baseline, candidate_rows):
    """Resolve each selected reference from its exact bound native source rows.

    No network/write route, status-only override or implicit prerequisite create.
    Binding to a newly selected baseline makes old evidence require an explicit
    refresh/review. It does not detect a remote edit after that snapshot.
    """
    selected = [op for op in blueprint['operations']
                if op['entity'] in (LINK, SEGMENT_LINK, OTHER_LINK, SEGMENT)]
    feature_ops = [op for op in blueprint['operations'] if op['entity'] == GROUP
                   and op['values'].get('CategoryType') in ('PREDELINQUENT', 'CURRENT')]
    if not selected and not feature_ops:
        return []
    if baseline is None or not hasattr(baseline, 'metadata') or not hasattr(baseline, 'archive_sha256'):
        raise ValueError('REFERENCE_UNAVAILABLE: exact current baseline is required.')
    context = blueprint.get('resolvedScope', {}).get('strategyReferenceVerification')
    if not isinstance(context, dict) or context.get('schemaVersion') != 'collections-strategy-references-v1':
        raise ValueError('REFERENCE_UNAVAILABLE: current value-specific reference verification required.')
    if context.get('environment') != baseline.metadata['ProcessEnv']:
        raise ValueError('REFERENCE_WRONG_ENVIRONMENT: reference evidence belongs to another target.')
    if context.get('baselineSha256') != baseline.archive_sha256:
        raise ValueError('REFERENCE_STALE: reference evidence is not bound to this baseline.')
    sources = context.get('sources', {})
    if not isinstance(sources, dict):
        raise ValueError('REFERENCE_UNAVAILABLE: source receipts must be an object.')
    cache = {}
    results = []
    def source(kind):
        if kind not in cache:
            cache[kind] = _reference_source(sources.get(kind), kind, context, baseline)
        return cache[kind]
    def exact(kind, wanted):
        rows = source(kind)
        if not rows or not set(wanted).issubset(rows[0]):
            # Empty successful exports can establish zero rows only when the
            # metadata/CSV contract is known; retain missing-column uncertainty.
            if rows:
                raise ValueError('REFERENCE_UNAVAILABLE: source lacks exact match fields.')
        matches = [r for r in rows if all(r.get(k) == v for k, v in wanted.items())]
        if len(matches) > 1:
            raise ValueError('REFERENCE_AMBIGUOUS: multiple exact '+kind+' matches; clarify identity.')
        if not matches:
            if kind == 'transaction' and any(r.get('Name') == wanted['Name'] for r in rows):
                raise ValueError('REFERENCE_WRONG_SET: transaction exists only in another set.')
            raise ValueError('REFERENCE_MISSING: no exact '+kind+' match in the declared authorized scope.')
        return matches[0]
    for op in selected:
        name = op['entity']
        row = {**op['targetKey'], **op['values']}
        if name in (LINK, SEGMENT_LINK, OTHER_LINK):
            task_name = row.get('Name', '')
            if not task_name:
                raise ValueError('REFERENCE_SCOPE_REQUIRED: exact reusable task Name required.')
            exact('task', {'Name': task_name})
            results.append({'operationId': op['id'], 'kind': 'task', 'identity': {'Name': task_name}})
        else:
            if row.get('TrxName') == 'ORA_ALL_OTHERS':
                raise ValueError('REFERENCE_WRONG_BRANCH: use the explicit all-others segment entity.')
            if not row.get('TrxName') or not row.get('SetCode'):
                raise ValueError('REFERENCE_SCOPE_REQUIRED: exact transaction name and SetCode required.')
            exact('set', {'SetCode': row['SetCode']})
            match = exact('transaction', {'Name': row['TrxName'], 'SetCode': row['SetCode']})
            if match.get('Type') != 'INV' or (match.get('Status') or 'A') != 'A':
                raise ValueError('REFERENCE_INELIGIBLE: transaction LOV requires active invoice type.')
            results.append({'operationId': op['id'], 'kind': 'transaction',
                            'identity': {'Name': row['TrxName'], 'SetCode': row['SetCode']}})
    for op in feature_ops:
        feature = {'PREDELINQUENT': 'ORA_STRATEGY_ASSIGNMENT_MATRIX',
                   'CURRENT': 'IEX_EXTERNAL_STR_TASK_INT'}[op['values']['CategoryType']]
        features = context.get('features', {})
        evidence = features.get(feature) if isinstance(features, dict) else None
        if (not isinstance(evidence, dict) or evidence.get('enabled') is not True
                or evidence.get('environment') != context['environment']
                or evidence.get('baselineSha256') != context['baselineSha256']
                or not evidence.get('sourceReference')):
            raise ValueError('FEATURE_EVIDENCE_REQUIRED: '+feature+' must be verified through its supported target workflow.')
    return results


def transport_rows(rows):
    """Derive only source-proven display/parent context, retaining every header."""
    result = {name: [dict(row) for row in values] for name, values in rows.items()}
    for row in result.get(SEGMENT, []):
        row['StrategySegmentTypeValue'] = row['TrxName']
    for row in result.get(OTHER_SEGMENT, []):
        row['StrategySegmentTypeValue'] = ''
    for row in result.get(OTHER_LINK, []):
        row[OTHER_SEGMENT + '.StrategySegmentTypeValue'] = ''
    for entity in (LINK, SEGMENT_LINK, OTHER_LINK):
        result.get(entity, []).sort(key=lambda r: (
            tuple((f,r[f]) for f in sorted(r) if '.' in f),
            _integer(r['WorkItemOrder'], 'WorkItemOrder'), r['Name']))
    return result


def _integer(value, field):
    try:
        number = Decimal(str(value))
    except InvalidOperation as exc:
        raise ValueError(f'{field} requires an integral Long value.') from exc
    if not number.is_finite() or number != number.to_integral_value() or abs(number) >= 10**18:
        raise ValueError(f'{field} requires an integral Long value of at most 18 digits.')
    return int(number)


def _tuple(row, fields):
    return tuple(str(row.get(field, '')) for field in fields)


def _calendar_date(value):
    """Read an ISO value or the declared date-only Fusion export form.

    The adapter still validates explicitly requested date inputs. Omitted
    baseline dates retain their raw YYYY/MM/DD representation in transport;
    this conversion is only for the group/template chronology comparison.
    """
    if re.fullmatch(r'[0-9]{4}/[0-9]{2}/[0-9]{2}', value):
        return datetime.strptime(value, '%Y/%m/%d').date()
    return datetime.fromisoformat(value.replace('Z', '+00:00')).date()


def validate_aggregate(contract, blueprint, baseline_rows, candidate_rows):
    """Validate selected rows atomically; retain existing unrelated anomalies.

    Parent rows must be explicitly represented in the reviewed aggregate. An
    unchanged parent is an explicit preservation update, never an invisible
    extra candidate row. Preflight atomicity does not imply database rollback.
    """
    entities = {e['name']: e for e in contract['package']['entities']}
    operations = blueprint['operations']
    selected = {}
    for op in operations:
        e = entities[op['entity']]
        key = _tuple(op['targetKey'], e['keyFields'])
        selected[(e['name'], key)] = op
    for op in operations:
        name = op['entity']; entity = entities[name]
        key = _tuple(op['targetKey'], entity['keyFields'])
        rows = [r for r in candidate_rows[name] if _tuple(r, entity['keyFields']) == key]
        if len(rows) != 1:
            raise ValueError(f'{name}: selected identity must resolve exactly once.')
        row = rows[0]
        required = entity.get('requiredFields', [])
        missing = [f for f in required if row.get(f, '') == ''
                   and (op['action'] == 'create' or f in op['values'])]
        if missing:
            raise ValueError(f'{name}: missing source-required {op["action"]} fields: {missing}.')
        supplied = {**op['targetKey'], **op['values']}
        if name == GROUP:
            if op['action'] == 'create' and str(supplied.get('StrategyLevel')) not in ('10', '20', '30'):
                raise ValueError('StrategyLevel is outside the source-backed group UI choices 10/20/30.')
            if ('CategoryType' in op['values'] and op['values']['CategoryType'] not in
                    ('', 'DELINQUENT', 'PREDELINQUENT', 'CURRENT')):
                raise ValueError('CategoryType is outside the source-backed strategy-group choices.')
        if name == OTHER_LINK and supplied.get(OTHER_SEGMENT+'.StrategySegmentTypeValue', '') != '':
            raise ValueError('Other-segment parent display context is source-derived blank, not an input value.')
        for field in ('WorkItemOrder', 'StrategyOrderId', 'CheckListTempId',
                      'ObjectFilterId', 'ScoringEngineId', 'StrategyGroupId', 'StrategyTempId'):
            if field in supplied and str(supplied[field]) != '':
                n = _integer(supplied[field], field)
                if field == 'WorkItemOrder' and n <= 0:
                    raise ValueError('WorkItemOrder must be positive under this ordered-treatment design policy.')
        if name in (GROUP, TEMPLATE):
            if row.get('ValidFromDt') and row.get('ValidToDt'):
                start = _calendar_date(row['ValidFromDt'])
                end = _calendar_date(row['ValidToDt'])
                if end < start:
                    raise ValueError('ValidToDt precedes ValidFromDt.')
        if name == OTHER_SEGMENT and row.get('TrxName') != 'ORA_ALL_OTHERS':
            raise ValueError('Other-transaction segment requires explicit ORA_ALL_OTHERS selection.')
        if name == SEGMENT and row['StrategySegmentTypeValue'] != row['TrxName']:
            raise ValueError('Transaction segment transport alias differs from resolved TrxName.')
        if name == OTHER_SEGMENT and row['StrategySegmentTypeValue'] != '':
            raise ValueError('Other-segment transport alias must remain source-derived blank.')
        if name == OTHER_LINK and row[OTHER_SEGMENT+'.StrategySegmentTypeValue'] != '':
            raise ValueError('Other-segment parent context must remain source-derived blank.')
        if name == TRANSLATION:
            if op['action'] == 'update' and 'StrategyName' in op['values']:
                raise ValueError('Translated-name update requires an export-language/base-name contract; this task does not expose that update.')
            alt = _tuple(row, ['Language', 'StrategyName'])
            own = _tuple(row, [TEMPLATE+'.StrategyLevel', TEMPLATE+'.StrategyName'])
            for existing in baseline_rows.get(name, []) + candidate_rows.get(name, []):
                if _tuple(existing, ['Language', 'StrategyName']) == alt and _tuple(existing, [TEMPLATE+'.StrategyLevel', TEMPLATE+'.StrategyName']) != own:
                    raise ValueError('Translation language/name alternate key collides across parents.')

        parents = []
        if name != GROUP:
            parents.append((GROUP, ['StrategyLevel', 'GroupName']))
        if name not in (GROUP, TEMPLATE, FILTER):
            parents.append((TEMPLATE, ['StrategyLevel', 'StrategyName']))
        if name == SEGMENT_LINK:
            parents.append((SEGMENT, ['StrategySegmentTypeCode', 'StrategySegmentTypeValue', 'SetCode']))
        if name == OTHER_LINK:
            parents.append((OTHER_SEGMENT, ['StrategySegmentTypeCode', 'StrategySegmentTypeValue']))
        for parent, fields in parents:
            wanted = _tuple(row, [parent+'.'+f for f in fields])
            matches = [p for p in candidate_rows.get(parent, []) if _tuple(p, fields) == wanted
                       and all(p[f] == row[f] for f in p.keys() & row.keys() if '.' in f)]
            if len(matches) != 1:
                raise ValueError(f'{name}: include exactly one explicit {parent} parent preservation/create row in the reviewed aggregate.')
            # A segment may share discriminator/display text across templates;
            # qualify the match with the complete template and group context.
            for owner in (GROUP, TEMPLATE):
                if owner == parent:
                    continue
                for field in (['StrategyLevel', 'GroupName'] if owner == GROUP else ['StrategyLevel', 'StrategyName']):
                    qualified = owner+'.'+field
                    if qualified in matches[0] and qualified in row and row[qualified] != matches[0][qualified]:
                        raise ValueError(f'{name}: conflicting {owner} parent context.')
        if name in (LINK, SEGMENT_LINK, OTHER_LINK):
            order = _integer(row['WorkItemOrder'], 'WorkItemOrder')
            parent_fields = [f for f in entity['headers'] if '.' in f]
            parent = _tuple(row, parent_fields)
            own_key = _tuple(row, entity['keyFields'])
            for existing in baseline_rows.get(name, []) + candidate_rows.get(name, []):
                if _tuple(existing, parent_fields) == parent and _integer(existing['WorkItemOrder'], 'WorkItemOrder') == order and _tuple(existing, entity['keyFields']) != own_key:
                    raise ValueError('Two different task identities occupy one requested parent/order position.')
