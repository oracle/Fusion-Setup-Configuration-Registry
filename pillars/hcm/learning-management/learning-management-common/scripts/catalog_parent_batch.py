"""Learning parent batch planning and captured-row validation. No I/O or approval.

Descriptors must come from the owning task's resolver. Planning is not validation
or submission authority. Every captured row is subsequently checked by its owner.
"""
from copy import deepcopy
import hashlib
import json
import catalog_session_rules as S
from catalog_import import require

LIMIT = 20
TASKS = {'manage-catalog-administration-profiles', 'manage-official-communities',
         'manage-topics', 'manage-categories'}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, ensure_ascii=False,
                                    allow_nan=False).encode()).hexdigest()


def plan(rows):
    require(isinstance(rows, list) and rows, 'Supply populated parent rows.')
    groups, seen, refs = {}, set(), set()
    for row in rows:
        ref = row.get('row_id')
        require(isinstance(ref, str) and ref.strip() and ref not in refs, 'Unique source row references required.')
        refs.add(ref)
        require(row.get('task') in TASKS and row.get('operation') in ('create', 'update'),
                f'{ref}: parent create/update only.')
        binding = row.get('binding', {})
        require(set(binding) == {'host', 'environment', 'runbook_ref'}
                and all(isinstance(v, str) and v for v in binding.values()), f'{ref}: exact binding required.')
        fields = row.get('fields')
        require(isinstance(fields, dict) and fields and all(isinstance(k, str) and isinstance(v, str)
                for k, v in fields.items()), f'{ref}: resolved string fields required.')
        require(fields.get('RestAction') == ('POST' if row['operation'] == 'create' else 'PATCH'),
                f'{ref}: action differs from operation.')
        identity = row.get('identity')
        require(isinstance(identity, str) and identity.strip(), f'{ref}: resolved identity or create name required.')
        key = (row['task'], digest(binding), row['operation'], identity.strip().casefold())
        require(key not in seen, f'{ref}: duplicate target/name in request.')
        seen.add(key)
        headers = tuple(sorted(fields))
        group = (row['task'], digest(binding), row['operation'], headers)
        groups.setdefault(group, []).append(deepcopy(row))
    batches = []
    for members in groups.values():
        for offset in range(0, len(members), LIMIT):
            selected = members[offset:offset + LIMIT]
            first = selected[0]
            headers = sorted(first['fields'])
            section = {'discriminator': 'learningCatalogProfiles' if first['task'] ==
                       'manage-catalog-administration-profiles' else 'learningCommunities',
                       'headers': headers, 'rows': [[r['fields'][h] for h in headers] for r in selected]}
            batches.append({'batch_id': f'batch-{len(batches)+1}', 'task': first['task'],
                'operation': first['operation'], 'binding': first['binding'],
                'row_ids': [r['row_id'] for r in selected], 'section': section,
                'write_eligible': False})
    result = {'batches': batches, 'row_count': len(rows), 'automatic_retry': False}
    return {**result, 'sha256': digest(result)}


def intact(value):
    require(value.get('sha256') == digest({k: v for k, v in value.items() if k != 'sha256'}),
            'Batch plan changed; rebuild it.')


def dat(value, batch_id):
    """Render native source in memory for Core capture, never an approved artifact."""
    intact(value)
    matches = [b for b in value['batches'] if b['batch_id'] == batch_id]
    require(len(matches) == 1, 'Select an exact planned batch.')
    section = matches[0]['section']
    cells = [section['headers'], *section['rows']]
    require(all(not any(c in value for c in '|\r\n') for row in cells for value in row),
            'DAT delimiters/newlines require a separately supported input representation.')
    name = section['discriminator']
    return '\n'.join(['|'.join(['METADATA', name, *section['headers']]),
                      *['|'.join(['MERGE', name, *row]) for row in section['rows']]]) + '\n'


def row_events(event, count):
    """Project every captured row exactly once for existing owner validation."""
    sections = S.sections(event)
    require(type(count) is int and 1 <= count <= LIMIT, 'Batch size must be 1..20.')
    require(len(sections) == 1 and len(sections[0]['rows']) == count,
            'Captured parent section/row count differs from selected records.')
    result = []
    for row in sections[0]['rows']:
        item = deepcopy(event)
        item['nativeSources'] = []
        item['records'] = [{'source': 'core-captured-parent-row', 'sections':
                           [{**deepcopy(sections[0]), 'rows': [deepcopy(row)]}]}]
        result.append(item)
    return result


def combine(results, row_ids):
    require(len(results) == len(row_ids) and results, 'All row results required.')
    rules = deepcopy(results[0]['ruleResults'])
    for rule in rules:
        rule['issues'] = []; rule['changes'] = []
    for ref, result in zip(row_ids, results):
        require([r['source'] for r in result['ruleResults']] == [r['source'] for r in rules],
                'Batch rows have different task rules.')
        for aggregate, rule in zip(rules, result['ruleResults']):
            require(rule['status'] in ('passed', 'not_applicable'), f'{ref}: task rule failed.')
            require(rule['status'] == aggregate['status'], 'Incompatible rule applicability; split batch.')
            aggregate['issues'].extend({**issue, 'message': f"{ref}: {issue['message']}"}
                                       for issue in rule.get('issues', []))
    return {'ruleResults': rules, 'row_ids': list(row_ids), 'row_count': len(row_ids),
            'status': 'ready_for_session_preview', 'write_eligible': False,
            'readback_required': True, 'automatic_retry': False}


def observe(row_ids, verifier):
    """Keep independent row readbacks separate; never infer load attribution.

    verifier must call the selected owner's normal readback for each retained row.
    Exceptions preserve earlier successes and never create retry authorization.
    """
    require(row_ids and len(set(row_ids)) == len(row_ids), 'Unique row references required.')
    outcomes = []
    for ref in row_ids:
        try:
            outcomes.append({'row_id': ref, 'readback': verifier(ref)})
        except Exception as exc:
            outcomes.append({'row_id': ref, 'readback': {'status': 'pending_verification',
                             'error_type': type(exc).__name__}})
    return {'rows': outcomes, 'automatic_retry': False, 'load_attribution_verified': False,
            'retry_guidance': 'Reconcile accepted receipts; freshly validate only confirmed failures.'}


def load_summary(raw, receipt, expected_count):
    """Interpret Core's accepted dataset independently from per-row readback."""
    require(type(expected_count) is int and 1 <= expected_count <= LIMIT, 'Invalid batch size.')
    require(str(raw.get('RequestId')) == str(receipt['RequestId']), 'Load receipt mismatch.')
    if raw.get('dataSets') == [] and raw.get('dataSetCount') == 0 and raw.get('queriedDataSetIds') == []:
        return {'status': 'pending', 'automatic_retry': False}
    rows = raw.get('dataSets')
    require(isinstance(rows, list) and len(rows) == 1 and raw.get('dataSetCount') == 1,
            'Expected one correlated batch dataset.')
    row = rows[0]
    require(str(row.get('DataSetRequestId')) == str(receipt['RequestId'])
            and row.get('UcmContentId') == receipt['ContentId']
            and row.get('DataSetName') == receipt['dataSetName']
            and str(row.get('DataSetId', '')).isdecimal()
            and list(map(str, raw.get('queriedDataSetIds', []))) == [str(row['DataSetId'])],
            'Dataset identity differs from accepted batch.')
    if row.get('DataSetStatus') not in ('ORA_SUCCESS', 'ORA_IN_ERROR'):
        return {'status': 'pending', 'automatic_retry': False}
    def count(key):
        value = row.get(key)
        require(type(value) is int and value >= 0 or isinstance(value, str) and value.isascii()
                and value.isdecimal(), 'Missing or invalid batch load counts.')
        return int(value)
    require(type(raw.get('errorCount')) is int and raw['errorCount'] >= 0
            and all(isinstance(raw.get(k), list) for k in
                    ('dataSetErrors', 'nonFsmErrorLogs', 'nonFsmErrorLogErrors')),
            'Complete Core diagnostic collections required.')
    errors = bool(raw['errorCount'] or raw['dataSetErrors'] or raw['nonFsmErrorLogErrors'])
    for log in raw['nonFsmErrorLogs']:
        require(isinstance(log, dict) and all(isinstance(log.get(k), list) for k in
                ('failedLines', 'dataSetAllObjects', 'sectionErrors')), 'Incomplete diagnostic sections.')
        errors = errors or any(log[k] for k in ('failedLines', 'dataSetAllObjects', 'sectionErrors'))
    loaded, failed = count('LineLoadedCount'), count('LineErrorCount')
    complete = (row['DataSetStatus'] == 'ORA_SUCCESS' and not errors
        and row.get('SourceType') == 'ZIP_DAT_FILE'
        and all(row.get(k) == 'SUCCESS' for k in ('TransferStatus', 'ImportedStatus', 'LoadedStatus'))
        and row.get('PostProcessStatus') in (None, 'SUCCESS')
        and loaded == expected_count == count('FileLineTotalCount') == count('FileLineImportSuccessCount')
        and count('ObjectTotalCount') == count('ObjectLoadedCount') == expected_count
        and all(count(k) == 0 for k in ('LineErrorCount', 'ObjectErrorCount', 'FileLineImportErrorCount',
            'LineHeldCount', 'LineUnprocessedCount', 'UnprocessedCount', 'SkippedCount',
            'RollbackErrorCount', 'ImportErrorCount', 'MsgCount')))
    return {'status': 'loaded' if complete else 'needs_reconciliation', 'loaded': loaded,
            'failed': failed, 'expected': expected_count, 'automatic_retry': False,
            'row_attribution_verified': False, 'readback_required': True}
