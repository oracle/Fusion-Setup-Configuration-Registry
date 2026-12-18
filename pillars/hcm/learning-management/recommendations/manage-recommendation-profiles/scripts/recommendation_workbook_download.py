"""Prepare the customer workbook using current, complete Core lookup reads.

Selected only by the task's workbook-download route. No writes to Fusion,
caller-supplied lookup snapshots, static-template fallback, or credential access.
The caller registers returned artifact references and logs the skill run.
"""
import argparse
from datetime import date, datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import time
from uuid import uuid4
from urllib.parse import urlsplit

import recommendation_contract as C
from recommendation_discovery import CoreReads

TASK = Path(__file__).resolve().parents[1]
REPO = next(p for p in TASK.parents if (p / 'schemas/skill-manifest.schema.json').is_file())
FILENAME = 'recommendation_profiles_template.xlsx'
LOOKUPS = {'Category': 'ORA_WLF_RECOM_CATEGORY',
           'Recommend as': 'ORA_WLF_RECOM_ATTR_LOOKUP',
           'Priority': 'ORA_WLF_RECOM_PRIORITY'}
BASE = '/fscmRestApi/resources/11.13.18.05/commonLookups/'


class WorkbookReads(CoreReads):
    """Reuse Core's target/principal binding and bounded GET transport."""
    def get_before(self, path, query, deadline):
        C.require(path in {BASE + lookup + suffix for lookup in LOOKUPS.values()
                           for suffix in ('', '/child/lookupCodes')},
                  'Undeclared workbook lookup path')
        self._check_principal(deadline)
        result = self._read(path, query, deadline)
        self._check_principal(deadline)
        return result


def project_context(project):
    project = Path(project).resolve()
    C.require(project.parent == REPO / 'project' and project.name != '_template',
              'Select an initialized project under project/')
    state = json.loads((project / 'state/project-state.json').read_text())
    C.require(state.get('project_id') == project.name, 'Project identity mismatch')
    binding = state.get('runbook_control', {})
    C.require(binding.get('status') == 'active' and binding.get('active_runbook_ref'),
              'Current project Run Book binding required')
    host = binding.get('server_url')
    C.require(isinstance(host, str) and host.startswith('https://') and host == host.rstrip('/'),
              'Current project target origin required')
    origin = urlsplit(host)
    C.require(origin.scheme == 'https' and origin.hostname and not origin.username
              and not origin.password and not origin.path and not origin.query and not origin.fragment,
              'Current project target must be an HTTPS origin')
    return project, host, str(binding['active_runbook_ref'])


def lookup_choices(reads, lookup, product_date, deadline):
    path = BASE + lookup
    metadata = reads.get_before(path, {'fields': 'LookupType', 'onlyData': 'true'}, deadline)
    C.require(metadata.get('LookupType') == lookup, 'Lookup type identity mismatch')
    rows, codes = [], set()
    for _ in range(20):
        C.require(time.monotonic() < deadline, 'Workbook lookup deadline exceeded')
        page = reads.get_before(path + '/child/lookupCodes', {
            'fields': 'LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive',
            'onlyData': 'true', 'limit': '100', 'offset': str(len(rows))}, deadline)
        items = page.get('items')
        C.require(isinstance(items, list) and type(page.get('count')) is int
                  and page['count'] == len(items) and type(page.get('offset')) is int
                  and page['offset'] == len(rows) and type(page.get('hasMore')) is bool,
                  'Incomplete lookup pagination')
        for row in items:
            C.require(isinstance(row, dict), 'Malformed lookup row')
            code = row.get('LookupCode')
            C.require(isinstance(code, str) and bool(code.strip()) and code not in codes,
                      'Missing or duplicate lookup code')
            codes.add(code)
        rows.extend(items)
        if not page['hasMore']:
            break
        C.require(bool(items), 'Nonadvancing lookup pagination')
    else:
        raise C.ContractError('Lookup page limit exceeded; no partial workbook supplied')
    result, meanings = [], set()
    for row in rows:
        C.require(row.get('EnabledFlag') in ('Y', 'N'), 'Unknown lookup enabled state')
        active = []
        for key in ('StartDateActive', 'EndDateActive'):
            C.require(key in row, 'Missing lookup effective-date evidence')
            value = row[key]
            active.append(None if value is None else date.fromisoformat(value))
        if row['EnabledFlag'] == 'N' or (active[0] and active[0] > product_date) or (active[1] and active[1] < product_date):
            continue
        meaning = row.get('Meaning')
        C.require(isinstance(meaning, str) and meaning.strip() and len(meaning) <= 250
                  and not any(ord(c) < 32 for c in meaning) and meaning[0] not in '=+@-'
                  and meaning not in meanings, 'Missing, unsafe or ambiguous lookup meaning')
        meanings.add(meaning)
        result.append({'code': row['LookupCode'], 'meaning': meaning})
    C.require(bool(result), 'No currently available lookup choices')
    return {'lookup_type': lookup, 'complete': True, 'choices': result}


def prepare_download(project, runtime_directory, *, node='node', product_date=None,
                     dry_run=False, preview=False, reader_factory=WorkbookReads):
    project, host, runbook = project_context(project)
    runtime = Path(runtime_directory).resolve()
    C.require((runtime / 'node_modules/@oai/artifact-tool').exists(),
              'Bundled artifact runtime required')
    effective_date = date.fromisoformat(product_date) if product_date else datetime.now(timezone.utc).date()
    plan = {'status': 'planned', 'origin': host, 'runbook': runbook,
            'filename': FILENAME, 'lookup_types': list(LOOKUPS.values()),
            'product_date': effective_date.isoformat(), 'fusion_writes': False}
    if dry_run:
        return plan
    rid = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ') + '-workbook-download-' + uuid4().hex[:8]
    exports = project / 'exports' / rid
    destination = project / 'artifacts/hcm/learning-management/recommendations/workbook-download' / rid
    exports.mkdir(parents=True, exist_ok=False)
    destination.mkdir(parents=True, exist_ok=False)
    output = destination / FILENAME
    stage = 'lookup_acquisition'
    try:
        reads = reader_factory(host)
        C.require(reads.host == host and isinstance(reads.principal, str) and reads.principal,
                  'Unresolved target or principal')
        deadline = time.monotonic() + 180
        principal = hashlib.sha256(reads.principal.encode()).hexdigest()
        observations = {field: lookup_choices(reads, lookup, effective_date, deadline)
                        for field, lookup in LOOKUPS.items()}
        # Reject target/principal drift across collections, including renewed auth.
        reads._check_configuration()
        reads._check_principal(deadline)
        C.require(project_context(project)[1:] == (host, runbook), 'Project target binding changed')
        proof = {**{key: plan[key] for key in ('origin', 'product_date')},
                 'principal': principal, 'observed_at': datetime.now(timezone.utc).isoformat(),
                 'source_reference': str(exports.relative_to(REPO)), 'choices': observations}
        snapshot = exports / 'qualified-choices.json'
        snapshot.write_text(json.dumps(proof, indent=2) + '\n')
        stage = 'workbook_generation'
        command = [node, str(TASK / 'scripts/build_recommendation_workbook.mjs'), str(TASK),
                   str(runtime), '--output', str(output), '--choices-json', str(snapshot),
                   '--expected-origin', host, '--expected-principal', principal,
                   '--product-date', effective_date.isoformat()]
        if preview:
            command.append('--preview')
        generated = subprocess.run(command, capture_output=True, timeout=120)
        C.require(generated.returncode == 0 and output.is_file(),
                  'Workbook generation failed; no generic template substituted')
        stage = 'delivery_identity'
        reads._check_configuration()
        reads._check_principal(time.monotonic() + 45)
        C.require(project_context(project)[1:] == (host, runbook), 'Project target binding changed')
        receipt = {**plan, 'status': 'ready', 'run_id': rid,
                   'artifact': str(output.relative_to(REPO)),
                   'source_reference': str(snapshot.relative_to(REPO)),
                   'sha256': hashlib.sha256(output.read_bytes()).hexdigest(),
                   'choice_counts': {field: len(value['choices']) for field, value in observations.items()}}
        (destination / 'download-receipt.json').write_text(json.dumps(receipt, indent=2) + '\n')
        return receipt
    except (C.ContractError, OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        # Remove only this run's output; never expose an incomplete download.
        output.unlink(missing_ok=True)
        (destination / 'diagnostic.json').write_text(json.dumps({
            'status': 'blocked', 'stage': stage, 'origin': host, 'fusion_writes': False,
            'message': str(exc) if isinstance(exc, C.ContractError) else 'Runtime or artifact operation failed',
            'failure_class': 'transport_environment' if stage == 'lookup_acquisition' else 'process_failed',
            'next_action': 'Resolve current Core access/lookup/runtime evidence and run preparation again. '
                           'No static or historical fallback is allowed.'}, indent=2) + '\n')
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project', required=True)
    parser.add_argument('--runtime-directory', required=True)
    parser.add_argument('--node', default='node')
    parser.add_argument('--product-date', help='Current target business date, YYYY-MM-DD')
    parser.add_argument('--dry-run', action='store_true')
    parser.add_argument('--preview', action='store_true')
    args = parser.parse_args()
    try:
        result = prepare_download(args.project, args.runtime_directory, node=args.node,
                                  product_date=args.product_date, dry_run=args.dry_run,
                                  preview=args.preview)
        print(json.dumps(result, indent=2))
        return 0
    except (C.ContractError, OSError, ValueError, TypeError, subprocess.SubprocessError) as exc:
        print(json.dumps({'status': 'blocked', 'message': 'Workbook download unavailable. '
                          'Resolve project binding, Core authentication/access, complete current lookups '
                          'or bundled runtime. No unpopulated workbook was supplied.',
                          'detail': str(exc) if isinstance(exc, C.ContractError) else 'Runtime or artifact operation failed'}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
