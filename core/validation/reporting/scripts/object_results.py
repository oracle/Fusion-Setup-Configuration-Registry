"""Validation-owned execution evidence extension; no runtime payload ingestion."""
from html import escape


def execution_evidence(data):
    """Validate optional evidence without changing the repository-wide run schema."""
    if not isinstance(data, dict):
        raise ValueError('validation run must be an object')
    evidence = data.get('execution_evidence')
    if 'execution_evidence' not in data:
        return None
    if not isinstance(evidence, dict) or set(evidence) != {'schema_version', 'complete', 'objects'}:
        raise ValueError('execution_evidence requires schema_version, complete and objects')
    if evidence['schema_version'] != '1.0' or type(evidence['complete']) is not bool or not isinstance(evidence['objects'], list):
        raise ValueError('invalid execution evidence version, completeness or objects')
    keys = set()
    for row in evidence['objects']:
        fields = {'execution_id', 'object_id', 'object_type', 'outcome', 'evidence_refs'}
        if not isinstance(row, dict) or set(row) != fields:
            raise ValueError('invalid execution object fields')
        for key in fields - {'evidence_refs'}:
            if not isinstance(row[key], str) or not row[key].strip():
                raise ValueError('execution object fields must be nonempty strings')
        if row['outcome'] not in {'created', 'failed', 'updated', 'unchanged', 'unknown'}:
            raise ValueError('invalid execution object outcome')
        refs = row['evidence_refs']
        if not isinstance(refs, list) or not refs or any(not isinstance(ref, str) or not ref.strip() for ref in refs):
            raise ValueError('execution objects require sanitized evidence references')
        identity = tuple(row[k] for k in ('execution_id', 'object_type', 'object_id'))
        if identity in keys:
            raise ValueError('duplicate execution object in run')
        keys.add(identity)
    return evidence


def summarize(runs):
    """Deduplicate repeated execution observations, not distinct executions."""
    rows, missing, incomplete = {}, 0, False
    legacy_counts, legacy_unknown = {}, not runs
    for data in runs:
        evidence = execution_evidence(data)
        if evidence is None:
            missing += 1
            transactions = [c['transaction'] for c in data.get('checks', []) if 'transaction' in c]
            # Existing single-transaction evidence supplies creation counts only.
            if transactions:
                for tx in transactions:
                    count = tx['new_primary_count']
                    legacy_unknown |= count is None
                    identity = tx.get('request_id') or data['run_id'] + ':' + tx['test_key']
                    if identity in legacy_counts and legacy_counts[identity] != count:
                        raise ValueError('conflicting creation counts for the same execution')
                    legacy_counts[identity] = count
            else:
                legacy_unknown = True
            continue
        incomplete |= not evidence['complete']
        for row in evidence['objects']:
            key = tuple(row[k] for k in ('execution_id', 'object_type', 'object_id'))
            if key in rows and rows[key]['outcome'] != row['outcome']:
                raise ValueError('conflicting outcomes for the same execution object')
            if key not in rows:
                rows[key] = {**row, 'evidence_refs': list(row['evidence_refs'])}
            else:
                rows[key]['evidence_refs'] = sorted(set(rows[key]['evidence_refs'] + row['evidence_refs']))
    objects = [rows[key] for key in sorted(rows)]
    unknown = incomplete or any(row['outcome'] == 'unknown' for row in objects)
    # request_id is the execution_id when the same operation is reported in both formats.
    explicit_executions = {row['execution_id'] for row in objects}
    legacy_created = sum(count or 0 for execution, count in legacy_counts.items() if execution not in explicit_executions)
    created = sum(row['outcome'] == 'created' for row in objects) + legacy_created
    failed = sum(row['outcome'] == 'failed' for row in objects)
    return {'objects_created': None if unknown or legacy_unknown else created,
            'objects_failed': None if unknown or missing or not runs else failed,
            'known_created': created, 'known_failed': failed,
            'runs_without_object_evidence': missing, 'objects': objects}


def cards(metrics):
    def card(key, label):
        value = metrics[key]
        shown = 'Unknown / Not recorded' if value is None else str(value)
        tone = 'negative' if key == 'objects_failed' and metrics['known_failed'] else ''
        return (f'<div class="metric {tone}"><strong>{shown}</strong><span>{label}</span>'
                f'<small>{metrics["known_created" if key == "objects_created" else "known_failed"]} explicitly recorded</small></div>')
    return ('<section class="panel"><h2>Execution objects</h2><div class="metrics">'
            + card('objects_created', 'Objects created') + card('objects_failed', 'Objects failed')
            + '</div><p>Execution outcomes, separate from check results and Run Book completion. '
              'Repeated observations of the same execution/object count once; different executions count separately. '
              'Unknown totals retain known observations. Counts do not establish current retained records or cleanup.</p></section>')


def details(metrics):
    if not metrics['objects']:
        return ''
    headers = ('Execution', 'Object type', 'Object ID', 'Outcome', 'Evidence')
    rows = ''.join('<tr>' + ''.join('<td>' + escape(str(v), quote=True) + '</td>' for v in
                   (r['execution_id'], r['object_type'], r['object_id'], r['outcome'], ', '.join(r['evidence_refs'])))
                   + '</tr>' for r in metrics['objects'])
    return ('<section class="panel"><h2>Detailed execution objects</h2><table><thead><tr>'
            + ''.join('<th>' + h + '</th>' for h in headers) + '</tr></thead><tbody>' + rows
            + '</tbody></table></section>')
