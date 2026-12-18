"""Read-only Analysis catalog qualification for native Community criteria.

The source-declared POST lists reports; it does not create a criterion, execute
a report, or grant membership. Catalog presence is not audience qualification.
"""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

import json
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import time

import community_selection_resolution as S

require, fingerprint = S.require, S.fingerprint
PATH = '/hcmRestApi/redwood/' + S.G.M.O.R.VERSION + '/analysisReportList'
PAGE_LIMIT, MAX_PAGES, MAX_REPORTS = 25, 21, 500


def catalog(exchange, *, clock=time.monotonic):
    """Advance by actual returned rows; the inspected service may return limit+1."""
    rows, seen, folder = [], set(), None
    started = clock()
    for _ in range(MAX_PAGES):
        require(clock() - started < 180, 'Analysis catalog read timed out; results are incomplete.',
                'process timeout')
        status, body = exchange(method='POST', path=PATH,
            body={'searchTerm': '*', 'offset': len(rows), 'limit': PAGE_LIMIT})
        require(status == 200 and isinstance(body, dict)
                and isinstance(body.get('analysisReports'), list),
                'Analysis catalog query failed or returned invalid data.', 'Fusion API')
        current = body.get('analysisReportPath')
        require(isinstance(current, str) and current.startswith('/') and not current.endswith('/')
                and all(part not in ('', '.', '..') for part in current[1:].split('/'))
                and all(ord(c) >= 32 and ord(c) != 127 for c in current),
                'Analysis catalog location is unavailable or invalid.', 'catalog mismatch')
        require(folder in (None, current), 'Analysis catalog location changed during pagination.',
                'catalog mismatch')
        folder = current
        batch = body['analysisReports']
        require(len(batch) <= PAGE_LIMIT + 1, 'Unexpected Analysis catalog page size.', 'Fusion API')
        if not batch:
            # The server also returns an empty list after some BI connection
            # failures. Never label a zero-result response a healthy empty catalog.
            require(rows, 'No Analysis reports were returned. Check the configured BI folder and '
                    'BI access; the response does not distinguish an empty folder from a provider failure.',
                    'Fusion API')
            result = {'status': 'catalog_read', 'folder': folder, 'reports': rows,
                      'source': PATH, 'terminal_empty_page': True,
                      'report_execution_verified': False, 'population_verified': False,
                      'provider_health_verified': False, 'write_eligible': False}
            return {**result, 'snapshot_fingerprint': fingerprint(result)}
        for row in batch:
            require(isinstance(row, dict), 'Invalid Analysis catalog entry.', 'Fusion API')
            name = row.get('analysisReportName')
            S.C.text(name)
            require('/' not in name and '\\' not in name and name not in ('.', '..'),
                    'Expected a report name relative to the returned catalog folder.', 'catalog mismatch')
            require(name not in seen, 'Repeated Analysis report; catalog may have changed during reading.',
                    'catalog mismatch')
            require(not rows or rows[-1]['analysisReportName'] < name,
                    'Analysis catalog order changed during reading.', 'catalog mismatch')
            modified = row.get('lastModifiedDate')
            require(modified is None or isinstance(modified, str),
                    'Invalid Analysis report revision metadata.', 'Fusion API')
            seen.add(name)
            rows.append({'analysisReportName': name, 'lastModifiedDate': modified})
            require(len(rows) <= MAX_REPORTS, 'Analysis catalog exceeds the bounded qualification scope.',
                    'input validation')
    require(False, 'Analysis catalog pagination did not complete.', 'process timeout')


def select(snapshot, name):
    S.C.text(name)
    require(snapshot.get('snapshot_fingerprint') == fingerprint(
                {k: v for k, v in snapshot.items() if k != 'snapshot_fingerprint'})
            and snapshot.get('status') == 'catalog_read' and snapshot.get('source') == PATH
            and snapshot.get('terminal_empty_page') is True,
            'Use an intact report catalog snapshot.', 'catalog mismatch')
    matches = [r for r in snapshot['reports'] if r['analysisReportName'] == name]
    require(len(matches) == 1, 'Resolve one exact report name in the returned catalog.', 'catalog mismatch')
    return {'status': 'identity_resolved', 'report_name': name, 'folder': snapshot['folder'],
            'last_modified': matches[0]['lastModifiedDate'], 'source': PATH,
            'catalog_fingerprint': snapshot['snapshot_fingerprint'],
            'report_execution_verified': False, 'population_verified': False,
            'write_eligible': False}


class Reads(S.Reads):
    def exchange(self, *, method, path, body):
        require(method == 'POST' and path == PATH and isinstance(body, dict)
                and set(body) == {'searchTerm', 'offset', 'limit'} and body['searchTerm'] == '*'
                and type(body['offset']) is int and 0 <= body['offset'] <= MAX_REPORTS
                and type(body['limit']) is int and body['limit'] == PAGE_LIMIT,
                'Only the declared read-only Analysis catalog query is allowed.')
        require(S.G.M.W.binding(self.project, self)['serverUrl'].rstrip('/') == self.host,
                'Analysis catalog target differs from the active Run Book.')
        auth = S.G.M.O.R.module('community_analysis_core',
            'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        props = learning_security.checked_properties(auth.read_properties(self.properties))
        require(props.get('restBaseUrl', '').rstrip('/') == self.host
                and props.get('environment') == self.environment, 'Analysis query environment changed.')
        command = [sys.executable,
            str(S.G.M.O.R.REPO / 'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
            PATH, '--method', 'POST', '--properties', str(self.properties),
            '--header', 'REST-Framework-Version=9', '--timeout', '25', '--callback-timeout', '25',
            '--no-open-browser', '--token-cache', str(self.token_cache), '--body', json.dumps(body)]
        with tempfile.TemporaryDirectory(prefix='community-analysis-read-') as folder:
            output = Path(folder) / 'response'
            try:
                run = subprocess.run([*command, '--output', str(output)], capture_output=True,
                    timeout=50, text=True, cwd=S.G.M.O.R.REPO)
                if run.returncode or not output.is_file():
                    diagnostic = (run.stdout + run.stderr).lower()
                    auth_failure = ('oauth' in diagnostic or 'callback' in diagnostic
                                    or re.search(r'http(?: error)? (401|403)', diagnostic))
                    require(False, 'Analysis catalog query requires Core authentication.' if auth_failure
                            else 'Analysis catalog query failed; inspect Core transport/API diagnostics.',
                            'auth/authz' if auth_failure else 'transport/environment')
                codes = re.findall(r'^HTTP ([0-9]{3})$', run.stdout, re.M)
                require(len(codes) == 1, 'Core Analysis response has no unambiguous HTTP status.', 'Fusion API')
                data = output.read_bytes()
                return int(codes[0]), json.loads(data) if data else None
            except (subprocess.TimeoutExpired, UnicodeError, json.JSONDecodeError):
                require(False, 'Analysis catalog query timed out or returned invalid content.',
                        'transport/environment')


def inspect_catalog(project, task, *, report_name=None, factory=Reads):
    """No load preview or ESS can be produced by this readiness-only entry point."""
    project = Path(project).resolve()
    reads = factory(project, task=task)
    binding = S.G.M.W.binding(project, reads)
    snapshot = catalog(reads.exchange)
    result = select(snapshot, report_name) if report_name is not None else snapshot
    require(S.G.M.W.binding(project, reads) == binding,
            'Analysis catalog environment or Run Book changed during reading.')
    return {**result, 'task': task, 'binding': binding, 'environment': reads.environment}
