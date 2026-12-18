"""Bounded SPL manifest and source-freeze checks. No approval or submission API."""
from copy import deepcopy
import hashlib
import re
from pathlib import Path
import subprocess

from catalog_access import fingerprint
from course_run_state import safe_id
import self_paced_state as state


EXECUTION_ROOTS = (
    'pillars/hcm/learning-management/learning-catalog/scripts',
    'pillars/hcm/learning-management/learning-catalog/manage-self-paced-learning',
    'core/data-loader', 'core/runbook', 'core/auth',
    'core/fusion-api/rest-api-client', 'core/fusion-api/ess-job-submitter',
    'core/project-mgmt/project-state-manager',
)


def execution_paths(repo):
    """Inventory shipped dependencies without Git or following directory links."""
    pending = [repo / name for name in EXECUTION_ROOTS]
    while pending:
        path = pending.pop()
        if (path.name in ('tests', 'templates', '__pycache__', '.git', '.tmp', '.DS_Store')
                or path.suffix == '.pyc'
                or path.name == '.fusionaudit_token.json'
                or path.name == '.fusionaim_token.json'
                or path.name.startswith('.fusionaim_') and path.name.endswith('_token.json')):
            continue
        if path.is_symlink():
            yield path.relative_to(repo).as_posix()
        elif path.is_dir():
            pending.extend(path.iterdir())
        elif path.exists():
            yield path.relative_to(repo).as_posix()


def source_snapshot(repo, *, project_scripts=(), relevant_only=False, private_runbook_ref=None):
    """Hash execution dependencies from a checkout or ZIP; exclude project evidence.

    This detects changes, not OS-level write protection. The executor must also
    disable edits, formatting and Git mutations during its source-frozen phase.
    Configuration contents are hashed locally, never copied into a report.
    Historical repository-wide freezes retain their Git HEAD/index contract.
    """
    repo = Path(repo).resolve(strict=True)
    def git(*args):
        return subprocess.check_output(['git', '-C', str(repo), *args])
    if relevant_only:
        paths = set(execution_paths(repo))
    else:
        paths = set(git('ls-files', '-z').decode().split('\0'))
        paths.update(git('ls-files', '--others', '--exclude-standard', '-z').decode().split('\0'))
    runtime = set()
    for path in project_scripts:
        selected = Path(path).resolve(strict=True)
        name = selected.relative_to(repo).as_posix()
        if not name.startswith('project/') or selected.suffix not in ('.py', '.sh'):
            raise ValueError('SPL-SOURCE: select only project runtime scripts under the repository')
        runtime.add(name)
    paths.update(runtime)
    files = {}
    for name in sorted(paths):
        if not name or name.startswith('project/') and name not in runtime:
            continue
        path = repo / name
        if path.is_symlink():
            data = str(path.readlink()).encode()
        elif path.is_file():
            data = path.read_bytes()
            if relevant_only and private_runbook_ref is not None and name == 'core/data-loader/config/env.properties':
                # Ordinary hosts pass a private --run-config to Core. Compare
                # that effective value, preserving every other byte of config.
                data = re.sub(rb'(?m)^([ \t]*runID[ \t]*=)[^\r\n]*',
                              lambda match: match[1] + str(private_runbook_ref).encode('utf-8'), data)
        else:
            files[name] = 'missing'
            continue
        files[name] = hashlib.sha256(data).hexdigest()
    if relevant_only:
        files = {k: v for k, v in files.items() if '/tests/' not in k and '/templates/' not in k}
        return {'scope': 'spl_execution_dependencies.v1', 'files': files, 'fingerprint': fingerprint(files)}
    return {'head': git('rev-parse', 'HEAD').decode().strip(), 'files': files,
            'index_fingerprint': hashlib.sha256(git('ls-files', '--stage', '-z')).hexdigest()}


def require_frozen(expected, current):
    if expected != current:
        raise ValueError('SPL-SOURCE-DRIFT: stop new submissions; do not repair source during execution')


def constraints(manifest):
    """Historical policy stays fixed; new requests declare their own exclusions."""
    if manifest.get('version') == 1 and manifest.get('g14_retry') is False:
        return {'excluded_case_ids': [], 'prohibited_field_values': {
            'learningItemLearnerDataCollectionTypeESS': ['ORA_FORM', 'ORA_FORM_QUESTIONNAIRE']}}
    policy = manifest.get('constraints')
    if (manifest.get('version') != 2 or 'g14_retry' in manifest or not isinstance(policy, dict)
            or set(policy) != {'excluded_case_ids', 'prohibited_field_values'}):
        raise ValueError('SPL-MANIFEST: explicit versioned execution constraints required')
    cases, values = policy['excluded_case_ids'], policy['prohibited_field_values']
    if (not isinstance(cases, list) or any(not isinstance(c, str) or not c.strip() for c in cases)
            or len(cases) != len(set(cases)) or not isinstance(values, dict)):
        raise ValueError('SPL-MANIFEST: invalid excluded cases or field values')
    for field, excluded in values.items():
        if (field not in state.fields.FIELDS or not isinstance(excluded, list) or not excluded
                or any(type(v) not in (str, int) for v in excluded) or len(set(excluded)) != len(excluded)):
            raise ValueError('SPL-MANIFEST: invalid prohibited field values')
    return policy


def unattempted(outcome):
    """A report-only blocker is resumable only with explicit zero-attempt proof."""
    return (isinstance(outcome, dict) and outcome.get('status') in ('BLOCKED', 'NOT RUN')
            and outcome.get('submitted') is False and type(outcome.get('submission_attempts')) is int
            and outcome['submission_attempts'] == 0
            and not any(outcome.get(k) for k in ('receipt', 'submission', 'checkpoint', 'attempt_checkpoint',
                                                'uncertain_attempt_checkpoint')))


def blocked_result(previous, blockers):
    result = deepcopy(previous or {})
    if result and result.get('blockers') != blockers:
        result.setdefault('history', []).append({k: deepcopy(v) for k, v in result.items() if k != 'history'})
    result.update(status='BLOCKED', blockers=blockers, submitted=False, submission_attempts=0, automaticRetry=False)
    return result


def validate(manifest):
    """Validate a business-request list, never a saved Core approval envelope."""
    policy = constraints(manifest)
    if (manifest.get('task_code') != 'CUSTOM_SELF_PACED_LEARNING'
            or manifest.get('failure_policy', 'stop_on_uncertainty') not in ('stop_on_uncertainty', 'continue_independent')
            or manifest.get('source_edits') is not False):
        raise ValueError('SPL-MANIFEST: exact task and bounded execution policies required')
    target = manifest.get('target', {})
    if any(not isinstance(target.get(k), str) or not target[k] for k in ('host', 'environment', 'principal', 'runbook_ref')):
        raise ValueError('SPL-MANIFEST: exact target and principal required')
    safe_id(manifest.get('manifest_id'))
    entries = manifest.get('entries')
    if not isinstance(entries, list) or not entries:
        raise ValueError('SPL-MANIFEST: finite nonempty requests required')
    ids, earlier = set(), {}
    for row in entries:
        key = safe_id(row.get('id'))
        if key in ids or row.get('max_attempts') != 1 or type(row.get('max_attempts')) is not int:
            raise ValueError('SPL-MANIFEST: unique once-only requests required')
        ids.add(key)
        if row.get('status') not in ('READY', 'BLOCKED'):
            raise ValueError('SPL-MANIFEST: preparation must resolve readiness or a named blocker')
        if not isinstance(row.get('depends_on'), list) or any(d not in ids - {key} for d in row['depends_on']):
            raise ValueError('SPL-MANIFEST: dependencies must be listed earlier, without cycles')
        if not isinstance(row.get('after', []), list) or any(d not in ids - {key} for d in row.get('after', [])):
            raise ValueError('SPL-MANIFEST: ordering references must be listed earlier')
        prior = dict(earlier)
        earlier[key] = row
        if not row.get('case_ids') or not row.get('expected') or not row.get('preserve'):
            raise ValueError('SPL-MANIFEST: coverage, expected effects and preservation required')
        if row['status'] == 'BLOCKED':
            if not row.get('blockers'):
                raise ValueError('SPL-MANIFEST: name the preparation blocker')
            continue
        request = row['request']
        if any(request.get(k) != v for k, v in target.items()) or request.get('task') != 'manage-self-paced-learning':
            raise ValueError('SPL-MANIFEST: request target differs from manifest')
        if request.get('row_id') != key or row.get('blockers'):
            raise ValueError('SPL-MANIFEST: row identity/readiness mismatch')
        if (any(case in policy['excluded_case_ids'] for case in row['case_ids'])
                or any(request.get('inputs', {}).get(field) in values
                       for field, values in policy['prohibited_field_values'].items())):
            raise ValueError('SPL-MANIFEST: request is excluded by this execution policy')
        producer = row.get('identity_from')
        if producer is not None:
            source = prior.get(producer, {}).get('request', {})
            if (producer not in row['depends_on'] or source.get('operation') != 'create'
                    or source.get('object_key') != request.get('object_key') or request.get('object_id') is not None):
                raise ValueError('SPL-MANIFEST: deferred identity must come from this exact verified create')
        state.proposed(request, require_resolved_identity=producer is None)
    routing_keys = [r['request']['inputs'][state.create_linkage.KEY] for r in entries
                    if isinstance(r.get('request'), dict) and state.create_linkage.selected(r['request'])]
    if len(routing_keys) != len(set(routing_keys)):
        raise ValueError('SPL-MANIFEST: each create request requires its own import key')
    return manifest


def next_row(manifest, results, *, expected_fingerprint, frozen_source, current_source):
    """Select only an untouched ready row; a decision never grants Core approval."""
    validate(manifest)
    require_frozen(frozen_source, current_source)
    if fingerprint(manifest) != expected_fingerprint:
        raise ValueError('SPL-MANIFEST: approved business requests changed; obtain new authorization')
    ids = {r['id'] for r in manifest['entries']}
    if set(results) - ids:
        raise ValueError('SPL-MANIFEST: unknown execution result row')
    known, waiting = deepcopy(results), []
    for row in manifest['entries']:
        key = row['id']
        if key in known and not unattempted(known[key]):
            # A receipt, failed attempt, pause or uncertainty is never permission
            # to reselect an already attempted row.
            continue
        if row['status'] == 'BLOCKED':
            known[key] = blocked_result(known.get(key), row['blockers'])
            continue
        pending_order = [d for d in row.get('after', []) if d not in known or known[d].get('status') not in ('PASS','FAIL','BLOCKED','NOT RUN')]
        if pending_order:
            waiting.extend(pending_order)
            continue
        pending_dependencies = [d for d in row['depends_on'] if d not in known
                                or known[d].get('status') not in ('PASS','FAIL','BLOCKED','NOT RUN')]
        if pending_dependencies:
            waiting.extend(pending_dependencies)
            continue
        blocked = [d for d in row['depends_on'] if known.get(d, {}).get('status') != 'PASS'
                   or known.get(d, {}).get('verification') != 'VERIFIED']
        if blocked:
            known[key] = blocked_result(known.get(key), ['dependency:' + d for d in blocked])
            continue
        # Successful or failed unrelated field groups need not be dependencies,
        # but an outstanding write to this same item must settle first.
        for prior in manifest['entries']:
            outcome = known.get(prior['id'], {})
            current, previous_request = row['request'], prior.get('request', {})
            same_item = state.create_linkage.same_item(current, previous_request)
            stop_all = manifest.get('failure_policy', 'stop_on_uncertainty') == 'stop_on_uncertainty'
            if (same_item or stop_all and outcome.get('status') == 'submission_uncertain') and (outcome.get('status') == 'submission_uncertain'
                             or outcome.get('receipt') and outcome.get('execution_settled') is not True):
                waiting.append(prior['id'])
                break
        else:
            if key in known:
                previous = known[key]
                history = deepcopy(previous.get('history', []))
                if previous.get('status') == 'BLOCKED' or previous.get('blocker') or previous.get('blockers'):
                    history.append({k: deepcopy(v) for k, v in previous.items() if k != 'history'})
                known[key] = {'status': 'NOT RUN', 'submitted': False, 'submission_attempts': 0,
                              'history': history, 'reassessment': 'eligible_pending_current_session'}
            return {'row_id': key, 'action': 'prepare_core_session', 'write_eligible': False,
                    'results': known, 'automaticRetry': False}
    if waiting:
        return {'row_id': None, 'action': 'resume_prerequisites', 'waiting_for': sorted(set(waiting)),
                'write_eligible': False, 'results': known, 'automaticRetry': False}
    return {'row_id': None, 'action': 'report', 'write_eligible': False, 'results': known, 'automaticRetry': False}


def bind_identity(row, parent):
    """Resolve a future item's technical ID after its successful independent read."""
    request = deepcopy(row['request'])
    if not row.get('identity_from') or parent.get('learningItemNumber') != request['object_key']:
        raise ValueError('SPL-MANIFEST: wrong created item for deferred identity')
    request['object_id'] = state.item_id(parent.get('learningItemId'))
    state.proposed(request)
    return request
