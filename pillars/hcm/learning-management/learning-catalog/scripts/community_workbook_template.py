"""Project-specific template choices through declared Community GET providers."""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

import community_workbook as X
import community_workbook_storage as S
import community_parent_operations as O
from catalog_identity import IdentityError


def visibility_options(project, reads=None):
    reads = reads or O.LiveProvider(project)
    try:
        reads.authorize({'row_id': 'workbook_options', 'operation': 'read', 'inputs': {},
                         'selector': {}, 'children': []}, {})
    except IdentityError as exc:
        error = X.IntakeError('Fusion session or identity verification is unavailable; resume core authentication before generating project choices.')
        error.failure_class = 'auth/authz'
        raise error from exc
    attrs = O.R.attributes(O.R.resource(reads.get(O.R.ROOT+'/describe'), 'learningCommunities'))
    path = O.R.lookup_path(attrs.get('learningItemVisibility', {}))
    O.R.lookup_metadata(reads.get(path+'/describe'))
    lookup = 'ORA_WLF_SS_CMNTY_VISIBILITY'
    rows = reads.pages(path, {'finder': 'LookupTypeFinder;LookupType='+lookup})
    if rows and all('EnabledFlag' not in row for row in rows):
        codes = reads.pages(f'/fscmRestApi/resources/{O.R.VERSION}/commonLookups/{lookup}/child/lookupCodes')
        by_code = {row.get('LookupCode'): row for row in codes}
        X.require(len(by_code) == len(codes), 'Duplicate visibility setup codes.')
        rows = [{**row, **{k: v for k, v in by_code.get(row.get('LookupCode'), {}).items()
                          if k in ('EnabledFlag', 'StartDateActive', 'EndDateActive')}} for row in rows]
    X.require(len({r.get('LookupCode') for r in rows}) == len(rows), 'Duplicate visibility lookup codes.')
    X.require(all(r.get('LookupCode') and r.get('EnabledFlag') in ('Y', 'N', True, False) for r in rows),
              'Visibility choices need complete code and enabled-state evidence.')
    choices = []
    for row in rows:
        try:
            code = O.R.resolve_lookup(rows, expected=row.get('LookupCode'))
        except O.R.ResolutionError as exc:
            if str(exc) in ('Lookup value is disabled or enabled evidence is absent.', 'Lookup value is outside its active dates.'):
                continue
            raise
        label = row.get('Meaning', '')
        # Workbook operations support Open/Closed/Secret, not arbitrary new enums.
        if isinstance(label, str) and label.casefold() in ('open', 'closed', 'secret'):
            choices.append({'label': label.capitalize(), 'meaning': label, 'code': code})
    X.require(choices and len({c['label'] for c in choices}) == len(choices), 'No unambiguous supported active visibility choices; inspect current metadata.')
    return {'values': [c['label'] for c in choices], 'choices': choices,
            'binding': {k: getattr(reads, k) for k in ('environment', 'host', 'runbook_ref')},
            'read_at': datetime.now(timezone.utc).isoformat(), 'lookup_type': lookup,
            'scope': 'Supported Open/Closed/Secret meanings only; fresh metadata remains authoritative.'}


def write_project_spreadsheet(output_dir, project, node, node_modules, dry_run=False, reads=None, preview_dir=None):
    destination = S.template_destination(output_dir)
    options_file = destination.with_suffix('.options.json')
    X.require(not options_file.exists() and not options_file.is_symlink(), 'Template evidence exists; choose a new private directory.')
    node = Path(node).resolve() if node else None
    modules = Path(node_modules).resolve() if node_modules else None
    X.require(node and node.is_file() and os.access(node, os.X_OK) and modules and (modules/'@napi-rs/canvas').is_dir(),
              'Project-specific generation requires Node, openpyxl and the configured canvas modules.')
    if dry_run:
        return {'status': 'dry_run', 'file': str(destination), 'metadata_reads': False,
                'next_step': 'Generate after the project read prerequisites pass.', 'submission_approved': False}
    if preview_dir is not None:
        preview_dir = S.private_path(preview_dir)
        X.require(not preview_dir.exists(), 'Use a new private preview directory.')
    options = visibility_options(project, reads)
    destination.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    # Keep metadata and render output private; publish only a
    # complete validated workbook. Subprocess output can contain package internals.
    with tempfile.TemporaryDirectory(dir=destination.parent) as folder:
        folder = Path(folder)
        builder = Path(__file__).with_name('build_community_template.mjs')
        source = folder/'options.json'; source.write_text(json.dumps(options)); source.chmod(0o600)
        target = folder/'template.xlsx'
        try:
            result = subprocess.run([str(node), str(builder), '--output', str(target),
                                     '--preview-dir', str(preview_dir or folder/'previews'), '--visibility-options', str(source)],
                                    cwd=folder, env={**os.environ, 'NODE_PATH': str(modules),
                                        'LEARNING_SPREADSHEET_PYTHON': sys.executable,
                                        **{key: str(folder) for key in ('TMP', 'TEMP', 'TMPDIR')}},
                                    capture_output=True, timeout=120)
        except subprocess.TimeoutExpired as exc:
            error = X.IntakeError('Template generation timed out; no workbook was published.')
            error.failure_class = 'process timeout'
            raise error from exc
        X.require(result.returncode == 0 and target.is_file(), 'Template generation failed; no workbook was published.')
        data = target.read_bytes()
        X.require(X.plan(X._parse(data))['status'] == 'empty', 'Generated template contains unexpected input data.')
        S.write_json(options_file, {**options, 'workbook_sha256': hashlib.sha256(data).hexdigest()})
        S.publish(destination, data)
    return {'status': 'created', 'file': str(destination), 'submission_approved': False,
            'direct_load_supported': False, 'options_file': str(options_file), 'visibility_options': options}
