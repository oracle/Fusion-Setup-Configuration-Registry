"""Independent Course prepare/preview batches. Never submit, approve or replay."""
import argparse
from copy import deepcopy
import json
from pathlib import Path

from catalog_access import fingerprint
import course_run_state as state
import course_write_handoff as handoff


def process(rows, *, stage, previous=None, runner=None, checkpoint=None):
    """Persist each row before/after a read-only handoff; interrupted rows stop.

    Each row holds request plus that row's handoff arguments. A result/checkpoint
    can be resumed, but attempted rows are never invoked again automatically.
    This retired injected-runner interface retains historical per-row results;
    new creates use course_create_batch and one Core approval/submission.
    """
    if runner is None:
        raise ValueError('CRS-RETIRED-HANDOFF: use course_create_batch for creates or course_session_batch for maintenance')
    if stage not in ('prepare', 'preview') or not isinstance(rows, list) or not 1 <= len(rows) <= 100:
        raise ValueError('Select prepare/preview and 1..100 independent Course rows')
    ids = [state.safe_id(row['request']['row_id']) for row in rows]
    if len(ids) != len(set(ids)):
        raise ValueError('Duplicate stable Course row ID')
    if any(row['request'].get('task') != 'manage-courses' for row in rows):
        raise ValueError('Course batches cannot select sibling tasks')
    destinations = [str(Path(row['arguments'].get('output_dir' if stage == 'prepare' else 'output_path', '')).resolve()) for row in rows]
    if len(destinations) != len(set(destinations)):
        raise ValueError('Each Course requires a separate artifact destination')
    previous = previous or {'stage': stage, 'rows': []}
    if previous.get('stage') != stage or not isinstance(previous.get('rows'), list):
        raise ValueError('Batch checkpoint stage differs')
    retained = {row['row_id']: deepcopy(row) for row in previous['rows']}
    if len(retained) != len(previous['rows']) or list(retained) != ids[:len(retained)]:
        raise ValueError('Batch checkpoint row selection differs')
    runner = runner or getattr(handoff, stage)
    checkpoint = checkpoint or (lambda result: None)
    result = {'stage': stage, 'rows': [], 'automaticRetry': False, 'approval': None, 'write_eligible': False}
    # Repeated identities within the selection are input collisions, not upserts.
    keys = []
    for row in rows:
        req = row['request']; inputs = req.get('inputs', {})
        inputs = inputs if isinstance(inputs, dict) else {}
        keys.append([(req.get('environment'), req.get('host'), kind, value) for kind, value in
            (('title', inputs.get('learningItemTitle') if req.get('operation') == 'create' else None),
             ('number', inputs.get('learningItemNumber') or req.get('object_key')))
             if isinstance(value, str) and value and isinstance(req.get('environment'), str) and isinstance(req.get('host'), str)])
    for index, row in enumerate(rows):
        req, args = row['request'], row['arguments']
        row_id = ids[index]
        identity = fingerprint({'stage': stage, 'request': req, 'arguments': {k: str(v) for k, v in args.items()}})
        existing = retained.get(row_id)
        if existing:
            if existing.get('fingerprint') != identity:
                raise ValueError('Retained Course row changed; use a new row ID')
            result['rows'].append(existing)
            continue
        entry = {'row_id': row_id, 'fingerprint': identity, 'status': 'started', 'approval': None, 'receipt': None}
        result['rows'].append(entry)
        checkpoint(deepcopy(result))
        try:
            if any(set(keys[index]) & set(other) for i, other in enumerate(keys) if i != index):
                raise ValueError('CRS-NUMBER-COLLISION: duplicate identity in independent batch')
            output = runner(**args)
            entry.update(status=output['status'], result=output)
        except Exception as exc:
            entry.update(status='blocked', diagnostic=state.diagnostic(req, stage, exc))
        checkpoint(deepcopy(result))
    result['outcome'] = 'partial' if any(r['status'] in ('blocked', 'started') for r in result['rows']) else 'prepared'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('prepare', 'preview'))
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--checkpoint', type=Path, required=True)
    parser.add_argument('--project-root', type=Path, required=True)
    args = parser.parse_args()
    print(json.dumps({'status': 'blocked', 'message': 'CRS-RETIRED-HANDOFF: use course_create_batch for creates or course_session_batch for maintenance',
                      'automaticRetry': False}))
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
