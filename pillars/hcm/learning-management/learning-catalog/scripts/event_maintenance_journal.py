"""Append-only phase reconciliation. Receipts are identity evidence, not approval.

There is deliberately no executor, mutation retry or saved-approval importer.
Owners normalize their readback to each phase's exact expected stable definition.
"""
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
import json
import os
import re

from catalog_access import fingerprint


def _write(path, value):
    with path.open('x', encoding='utf-8') as handle:
        json.dump(value, handle, indent=2)
        handle.write('\n')
        handle.flush()
        os.fsync(handle.fileno())


class Journal:
    def __init__(self, project, directory, binding, steps):
        allowed = Path(project).resolve() / 'artifacts/pillars/hcm/learning-management/learning-catalog/manage-events'
        self.directory = Path(directory).resolve()
        self.directory.relative_to(allowed.resolve())
        if not steps or any(not isinstance(s, dict) or set(s) != {'id', 'operation', 'expected'}
                or not re.fullmatch('[a-z0-9-]{1,64}', str(s['id'])) for s in steps):
            raise ValueError('EVT-JOURNAL: ordered phases with exact expected readback required')
        if len({s['id'] for s in steps}) != len(steps):
            raise ValueError('EVT-JOURNAL: duplicate phase identity')
        self.plan = {'binding': deepcopy(binding), 'steps': deepcopy(steps)}
        self.plan_id = fingerprint(self.plan)
        self.directory.mkdir(parents=True, exist_ok=True)
        path = self.directory / 'plan.json'
        if path.exists():
            if json.loads(path.read_text(encoding='utf-8')) != self.plan:
                raise ValueError('EVT-JOURNAL: phase scope changed; preserve the existing journal')
        else:
            _write(path, self.plan)

    def _step(self, phase):
        matches = [s for s in self.plan['steps'] if s['id'] == phase]
        if len(matches) != 1:
            raise ValueError('EVT-JOURNAL: unknown phase')
        return matches[0]

    def _read(self, phase, suffix):
        self._step(phase)
        path = self.directory / (phase + suffix)
        if not path.exists():
            return None
        row = json.loads(path.read_text(encoding='utf-8'))
        if row.get('plan_id') != self.plan_id or row.get('phase') != phase:
            raise ValueError('EVT-JOURNAL: receipt belongs to another phase or plan')
        return row

    def status(self, phase):
        if not self._read(phase, '.reserved.json'):
            return 'planned'
        if not self._read(phase, '.accepted.json'):
            return 'submission_uncertain'
        terminal = self._read(phase, '.terminal.json')
        if not terminal:
            return 'processing'
        if terminal['result']['status'] != 'success' or terminal['result']['errors'] != 0:
            return 'failed'
        checks = sorted(self.directory.glob(phase + '.readback-*.json'))
        if not checks:
            return 'loaded'
        rows = [json.loads(p.read_text(encoding='utf-8')) for p in checks]
        if any(r.get('plan_id') != self.plan_id or r.get('phase') != phase for r in rows):
            raise ValueError('EVT-JOURNAL: readback binding changed')
        latest = max(rows, key=lambda r: r['checked_at'])
        if (latest.get('status') == 'verified' and
                (latest.get('expected_sha256') != fingerprint(self._step(phase)['expected'])
                 or latest.get('observed_sha256') != latest.get('expected_sha256'))):
            raise ValueError('EVT-JOURNAL: verified readback hashes do not match the phase')
        return latest['status']

    def reserve(self, phase, captured_sha256):
        self._step(phase)
        if not re.fullmatch('[0-9a-f]{64}', str(captured_sha256)):
            raise ValueError('EVT-JOURNAL: exact captured artifact hash required')
        for step in self.plan['steps']:
            if step['id'] == phase:
                break
            if self.status(step['id']) != 'verified':
                raise ValueError('EVT-JOURNAL: reconcile preceding phases before continuing')
        row = {'plan_id': self.plan_id, 'phase': phase, 'captured_sha256': captured_sha256,
               'status': 'submission_uncertain', 'automaticRetry': False,
               'checked_at': datetime.now(timezone.utc).isoformat()}
        # Existing reservations always stop replay, including reconciled failures.
        _write(self.directory / (phase + '.reserved.json'), row)
        return deepcopy(row)

    def accept(self, phase, receipt):
        reserved = self._read(phase, '.reserved.json')
        if (not reserved or not isinstance(receipt, dict)
                or set(receipt) != {'source_sha256', 'external_id'}
                or receipt.get('source_sha256') != reserved['captured_sha256']
                or not isinstance(receipt.get('external_id'), str) or not receipt['external_id'].strip()):
            raise ValueError('EVT-JOURNAL: exact phase/captured-file receipt required')
        row = {'plan_id': self.plan_id, 'phase': phase, 'receipt': deepcopy(receipt)}
        _write(self.directory / (phase + '.accepted.json'), row)

    def finish(self, phase, read_terminal_receipt):
        accepted = self._read(phase, '.accepted.json')
        if not accepted or not callable(read_terminal_receipt):
            raise ValueError('EVT-JOURNAL: accepted identity and owner status reader required')
        result = read_terminal_receipt()
        if (not isinstance(result, dict) or set(result) != {'source_sha256', 'external_id', 'status', 'errors'}
                or any(result.get(k) != accepted['receipt'][k] for k in ('source_sha256', 'external_id'))
                or result.get('status') not in ('success', 'failed')
                or type(result.get('errors')) is not int or result['errors'] < 0):
            raise ValueError('EVT-JOURNAL: matching terminal owner receipt required; do not infer success')
        _write(self.directory / (phase + '.terminal.json'),
               {'plan_id': self.plan_id, 'phase': phase, 'result': deepcopy(result)})

    def reconcile(self, phase, read_stable_definition):
        step = self._step(phase)
        if not self._read(phase, '.reserved.json') or not callable(read_stable_definition):
            raise ValueError('EVT-JOURNAL: reserved phase and independent owner read required')
        actual = read_stable_definition()
        matched = actual == step['expected']
        accepted = self._read(phase, '.accepted.json')
        terminal = self._read(phase, '.terminal.json')
        if not accepted:
            status = 'submission_uncertain'
        elif not terminal:
            status = 'processing'
        elif terminal['result']['status'] != 'success' or terminal['result']['errors'] != 0:
            status = 'failed'
        else:
            status = 'verified' if matched else 'mismatched'
        row = {'plan_id': self.plan_id, 'phase': phase, 'status': status,
               'checked_at': datetime.now(timezone.utc).isoformat(),
               'expected_sha256': fingerprint(step['expected']), 'observed_sha256': fingerprint(actual),
               'automaticRetry': False}
        _write(self.directory / (phase + '.readback-' + uuid4().hex + '.json'), row)
        return deepcopy(row)

    def remaining(self):
        return [{'phase': s['id'], 'operation': s['operation'], 'status': self.status(s['id'])}
                for s in self.plan['steps'] if self.status(s['id']) != 'verified']
