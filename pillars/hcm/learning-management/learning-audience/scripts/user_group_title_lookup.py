"""Bounded accessible-title duplicate checks through the shared Fusion REST client."""
from __future__ import annotations

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security


from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import time

from user_group_followup import digest

ROOT = Path(__file__).resolve().parents[5]
CLIENT = ROOT / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'
sys.path.insert(0, str(CLIENT.parent))
sys.path.insert(0, str(ROOT / 'core/data-loader/scripts'))
import rest_client_common as shared
from rest_sample_data import REST_API_VERSION

COLLECTION = f'/hcmRestApi/resources/{REST_API_VERSION}/learningOrganizations'
PAGE_SIZE = 100
MAX_PAGES = 2
TIME_LIMIT = 20


class SharedTitleReads:
    def __init__(self, target, properties=None, *, run=subprocess.run):
        self.target = target
        self.properties = Path(properties or ROOT / 'core/auth/fusionEnv.properties').resolve()
        self.run = run

    def __call__(self, query, timeout):
        props = learning_security.checked_properties(shared.read_properties(self.properties))
        if (props.get('restBaseUrl', '').rstrip('/') != self.target.get('origin', '').rstrip('/')
                or props.get('environment') != self.target.get('environment')):
            raise ValueError('Title lookup target differs from the configured Fusion environment.')
        shared.build_url(props, COLLECTION, {})
        command = [sys.executable, str(CLIENT), COLLECTION, '--method', 'GET',
                   '--properties', str(self.properties), '--header', 'REST-Framework-Version=9',
                   '--timeout', str(max(1, int(timeout)))]
        for key, value in query.items():
            command.extend(['--query', f'{key}={value}'])
        with tempfile.TemporaryDirectory(prefix='fscr-group-title-') as folder:
            output = Path(folder) / 'response.json'
            try:
                result = self.run([*command, '--output', str(output)], cwd=ROOT,
                                  capture_output=True, text=True, timeout=timeout)
            except subprocess.TimeoutExpired as exc:
                raise ValueError('Title lookup timed out; duplicate check is incomplete.') from exc
            if result.returncode:
                raise ValueError('Title lookup failed; unavailable or denied reads are not zero matches.')
            try:
                return json.loads(output.read_text())
            except (OSError, ValueError) as exc:
                raise ValueError('Title lookup returned unreadable JSON; duplicate check is incomplete.') from exc


def title_key(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError('A nonblank group title is required for duplicate checking.')
    # Conservative task policy, not an assertion about Oracle database collation.
    return value.strip().casefold()


def identity(row):
    value = row.get('learningOrganizationId')
    if isinstance(value, bool) or not isinstance(value, (str, int)) or not str(value).isdecimal():
        raise ValueError('Title lookup returned a group without a valid stable ID.')
    return str(int(value))


def check_titles(roots, target, get, *, clock=time.monotonic):
    """One complete bounded read for all proposed names; no status filter or writes.

    Returned receipts are scoped to accessible records. The server remains the
    authority for duplicates outside that scope and races at submission time.
    """
    if not isinstance(target, dict) or not target.get('origin') or not target.get('environment'):
        raise ValueError('Title lookup requires the selected target environment.')
    selected = [r for r in roots if r['values'].get('RestAction') != 'PATCH' or 'title' in r['values']]
    if not selected:
        return {}
    proposed = {}
    for root in selected:
        key = title_key(root['values'].get('title'))
        if key in proposed:
            raise ValueError(f"Duplicate proposed group title in rows {proposed[key]} and {root['row_ref']}; correct the names.")
        proposed[key] = root['row_ref']
    started, offset, rows, seen_pages = clock(), 0, [], set()
    for _ in range(MAX_PAGES):
        remaining = TIME_LIMIT - (clock() - started)
        if remaining <= 0:
            raise ValueError('Title lookup exceeded its time limit; duplicate check is incomplete.')
        body = get({'fields': 'learningOrganizationId,learningOrganizationNumber,title',
                    'onlyData': 'true', 'limit': PAGE_SIZE, 'offset': offset}, remaining)
        page = body.get('items') if isinstance(body, dict) else None
        if (not isinstance(page, list) or type(body.get('hasMore')) is not bool
                or type(body.get('offset')) is not int or body['offset'] != offset
                or len(page) > PAGE_SIZE or any(not isinstance(row, dict) for row in page)):
            raise ValueError('Title lookup pagination is malformed or incomplete.')
        fingerprint = digest(page)
        if page and fingerprint in seen_pages:
            raise ValueError('Title lookup repeated a page; duplicate check is incomplete.')
        seen_pages.add(fingerprint)
        for row in page:
            identity(row)
            title_key(row.get('title'))
        rows.extend(page)
        if not body['hasMore']:
            break
        if not page:
            raise ValueError('Title lookup returned an empty nonterminal page.')
        offset += len(page)
    else:
        raise ValueError('Title lookup exceeds 200 accessible rows; a verified title-filtered endpoint is needed. No uniqueness result was produced.')
    evidence = {}
    for root in selected:
        values = root['values']
        own_id = None
        existing = {k: values[k] for k in ('learningOrganizationId', 'learningOrganizationNumber') if k in values}
        if values.get('RestAction') == 'PATCH':
            if not existing:
                raise ValueError('A rename needs the existing group ID or number to exclude only that group.')
            candidates = rows
            if 'learningOrganizationId' in existing:
                own_id = identity(existing)
                candidates = [r for r in candidates if identity(r) == own_id]
            if 'learningOrganizationNumber' in existing:
                candidates = [r for r in candidates if r.get('learningOrganizationNumber') == existing['learningOrganizationNumber']]
            ids = {identity(r) for r in candidates}
            if len(ids) != 1:
                raise ValueError('Rename target did not resolve uniquely in the accessible group read.')
            own_id = ids.pop()
        conflicts = {identity(r) for r in rows if identity(r) != own_id and title_key(r['title']) == title_key(values['title'])}
        if conflicts:
            raise ValueError(f"Group {root['row_ref']}: duplicate group title {values['title']!r}; choose another name.")
        evidence[root['row_ref']] = {
            'target': target, 'title': values['title'], 'operation': values['RestAction'],
            'existing_identity': existing, 'complete': True, 'source_ref': COLLECTION,
            'product_rules_ref': 'task-policy:trimmed-case-insensitive-accessible-title-check',
            'scope': 'accessible collection; server enforces final uniqueness',
            'checked_at': datetime.now(timezone.utc).isoformat(), 'proposal_sha256': digest(roots),
            'conflict_count': 0,
        }
    return evidence
