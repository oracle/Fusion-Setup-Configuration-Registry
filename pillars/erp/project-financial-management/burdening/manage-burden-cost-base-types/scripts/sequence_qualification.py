"""Bind the released numeric profile and validate explicit historical evidence; no transport."""
import hashlib
import importlib.util
import argparse
import json
from pathlib import Path


def module(name, filename):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name(filename))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


ev = module('pjf_sequence_evidence', 'resolve_dff.py')
numbers = module('pjf_sequence_numbers', 'business_values.py')
REPO = Path(__file__).resolve().parents[6]
SKILL = 'erp.project-financial-management.burdening.manage-burden-cost-base-types'
COLLECTION = ev.BASE + '/standardLookups/' + ev.PARENT + '/child/lookupCodes'
REQUIRED = {'1.1', '1.5', '1.9', '0.9', '-1.1', '-1.5', '-1.9', '-0.9', '1.9999999999999999'}
AUDIT = {'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin', 'links'}
ORDINARY = {'LookupCode', 'Meaning', 'Description', 'EnabledFlag', 'StartDateActive',
            'EndDateActive', 'DisplaySequence', 'Tag'}


def resolve_business_profile(request, evidence):
    """Bind the released exact-decimal business rule to fresh native metadata.

    This is offline preparation, not a test, transport, or execution approval.
    Historical qualification is checked only when explicitly supplied.
    """
    if not isinstance(request, dict) or not isinstance(evidence, dict):
        ev.stop('invalid_evidence', 'Require request identity and deployed numeric metadata')
    for field in ('environment', 'target', 'not_before'):
        if not isinstance(request.get(field), str) or not request[field]:
            ev.stop('invalid_evidence', 'Numeric profile requires ' + field)
    ev.origin(request['target'])
    ev.instant(request['not_before'])
    metadata, ref = ev.bound(evidence.get('metadata'), request, ev.DESCRIBE)
    try:
        attrs = metadata['Resources']['standardLookups']['children']['lookupCodes']['attributes']
    except (KeyError, TypeError):
        ev.stop('metadata_unknown', 'Missing deployed lookup-code numeric attributes')
    if not isinstance(attrs, list) or not all(isinstance(a, dict) for a in attrs):
        ev.stop('metadata_unknown', 'Numeric attribute collection must be structured')
    matches = [a for a in attrs if a.get('name') == 'DisplaySequence']
    if (len(matches) != 1 or matches[0].get('type') != 'integer'
            or type(matches[0].get('precision')) is not int or matches[0]['precision'] != 18):
        ev.stop('metadata_unknown', 'Require the released 18-digit native integer profile')
    historical = None
    if 'sequence_normalization_verification' in evidence:
        historical = verify(evidence['sequence_normalization_verification'], request, evidence['metadata'])
    return {'profile': 'exact_decimal_toward_zero',
            'authority': 'ora-resource/ora_input_validation.md#business-numeric-profile',
            'metadata_authority': ref, 'metadata_sha256': evidence['metadata']['receipt']['sha256'],
            'native_precision': 18, 'historical_verification': historical,
            'saved_state_verified': False, 'execution_authorized': False}


def ui_capture(capture):
    if not isinstance(capture, dict):
        ev.stop('missing_evidence', 'Require retained qualification input and saved-state captures')
    raw = capture.get('response')
    if (not isinstance(raw, str) or not capture.get('source_ref')
            or hashlib.sha256(raw.encode()).hexdigest() != capture.get('sha256')):
        ev.stop('hash_mismatch', 'Retained numeric qualification capture differs from its receipt')
    value = ev.strict_json(raw)
    if not isinstance(value, dict) or capture.get('captured_at') != value.get('captured_at'):
        ev.stop('invalid_evidence', 'Retained numeric qualification timestamp is not bound to its captured data')
    return value


def rows(value):
    items = value.get('items')
    if (value.get('hasMore') is not False or value.get('offset', 0) != 0
            or not isinstance(items, list) or value.get('count') != len(items)):
        ev.stop('invalid_evidence', 'Require complete before/after numeric qualification collections')
    if not all(isinstance(row, dict) and isinstance(row.get('LookupCode'), str) for row in items):
        ev.stop('invalid_evidence', 'Malformed qualification collection')
    result = {row['LookupCode']: row for row in items}
    if len(result) != len(items):
        ev.stop('ambiguous_reference', 'Duplicate qualification identities')
    return result


def ui_rows(value):
    records = value.get('records')
    if not isinstance(records, list) or not all(isinstance(r, dict) and isinstance(r.get('code'), str)
                                               and isinstance(r.get('fields'), dict) for r in records):
        ev.stop('invalid_evidence', 'Malformed retained qualification records')
    result = {r['code']: r['fields'] for r in records}
    if len(result) != len(records):
        ev.stop('ambiguous_reference', 'Duplicate retained input or saved-state qualification identity')
    return result


def verify(proof, request, current_metadata):
    if not isinstance(proof, dict) or proof.get('kind') != 'pjf_ui_sequence_qualification':
        ev.stop('sequence_semantics_unverified', 'No retained sequence conversion qualification')
    if proof.get('environment') != request['environment'] or proof.get('target') != request['target']:
        ev.stop('invalid_evidence', 'Numeric qualification belongs to a different target')
    current, current_ref = ev.bound(current_metadata, request, ev.DESCRIBE)
    before_capture = proof.get('before')
    if not isinstance(before_capture, dict) or not isinstance(before_capture.get('receipt'), dict):
        ev.stop('invalid_evidence', 'Numeric qualification requires a structured before capture and receipt')
    start = before_capture['receipt'].get('captured_at')
    historical = {**request, 'not_before': start}
    metadata, metadata_ref = ev.bound(proof.get('metadata'), historical, ev.DESCRIBE)
    if proof['metadata']['receipt']['sha256'] != current_metadata['receipt']['sha256']:
        ev.stop('sequence_metadata_changed', 'Deployed metadata differs from retained sequence qualification')
    try:
        attrs = metadata['Resources']['standardLookups']['children']['lookupCodes']['attributes']
    except (KeyError, TypeError):
        ev.stop('metadata_unknown', 'Missing deployed sequence metadata')
    if not isinstance(attrs, list) or not all(isinstance(a, dict) for a in attrs):
        ev.stop('metadata_unknown', 'Malformed deployed sequence metadata')
    matches = [a for a in attrs if a.get('name') == 'DisplaySequence']
    if len(matches) != 1 or matches[0].get('type') not in {'integer', 'long'} or str(matches[0].get('precision')) != '18':
        ev.stop('metadata_unknown', 'Qualified sequence profile requires deployed integer precision18 metadata')
    before, before_ref = ev.bound(proof.get('before'), historical, COLLECTION)
    after, after_ref = ev.bound(proof.get('after'), historical, COLLECTION)
    for capture in (proof['before'], proof['after']):
        query = capture['receipt'].get('query', {})
        if (not isinstance(query, dict) or set(query) - {'limit', 'offset'}
                or str(query.get('offset', 0)) != '0'):
            ev.stop('invalid_evidence', 'Numeric qualification requires unfiltered full parent collections')
    entered, reopened = ui_capture(proof.get('entered')), ui_capture(proof.get('reopened'))
    chronology = [start, entered['captured_at'], proof['after']['receipt']['captured_at'],
                  proof['metadata']['receipt']['captured_at'], proof['reopened']['captured_at'],
                  current_metadata['receipt']['captured_at']]
    if any(ev.instant(a) > ev.instant(b) for a, b in zip(chronology, chronology[1:])):
        ev.stop('invalid_evidence', 'Numeric qualification chronology must order before/input/after/metadata/reopen/current')
    old, saved = rows(before), rows(after)
    if old.keys() != saved.keys():
        ev.stop('unexpected_change', 'Numeric qualification created or removed a row')
    entry, display = ui_rows(entered), ui_rows(reopened)
    cases = proof.get('cases')
    if not isinstance(cases, list) or not all(isinstance(c, dict) for c in cases):
        ev.stop('invalid_evidence', 'Missing numeric qualification cases')
    lexemes = [c.get('requested_numeric_lexeme') for c in cases]
    codes = [c.get('code') for c in cases]
    if not REQUIRED.issubset(lexemes) or len(set(codes)) != len(codes):
        ev.stop('sequence_semantics_unverified', 'Incomplete or duplicate numeric qualification coverage')
    for case in cases:
        code, text = case.get('code'), case.get('requested_numeric_lexeme')
        if not isinstance(text, str) or code not in old or code in {'OTHER', 'INDIRECT COST'}:
            ev.stop('invalid_identity', 'Require exact nonprotected run-created qualification identities')
        numeric = numbers.strict_business_json(text)
        expected = numbers.normalize_sequence(numeric)
        if not ORDINARY.issubset(old[code]) or not ORDINARY.issubset(saved[code]) or old[code].keys() != saved[code].keys():
            ev.stop('missing_evidence', 'Every ordinary property and preserved row key must be acquired before and after qualification')
        reopened_value = display.get(code, {}).get('DisplaySequence')
        if (type(old[code].get('DisplaySequence')) is not int or old[code]['DisplaySequence'] == expected
                or type(saved[code].get('DisplaySequence')) is not int
                or saved[code]['DisplaySequence'] != expected or entry.get(code, {}).get('DisplaySequence') != text
                or not isinstance(reopened_value, str) or reopened_value.replace(',', '') != str(expected)):
            ev.stop('sequence_semantics_unverified', 'Entered numeric lexeme, actual state change and reopened integer must agree')
        if any(old[code].get(k) != saved[code].get(k) for k in old[code] if k not in AUDIT | {'DisplaySequence'}):
            ev.stop('unexpected_change', 'Retained numeric qualification changed an omitted property')
    for code in old.keys() - set(codes):
        if old[code] != saved[code]:
            ev.stop('unexpected_change', 'Retained numeric qualification changed another record')
    return {'normalization_rule': 'decimal_truncation_toward_zero', 'metadata_ref': current_ref,
            'qualification_metadata_ref': metadata_ref, 'before_ref': before_ref, 'after_ref': after_ref,
            'entered_ref': proof['entered']['source_ref'], 'reopened_ref': proof['reopened']['source_ref'],
            'qualified_cases': len(cases), 'execution_authorized': False}


def resolve(request, evidence, project_root):
    if (not isinstance(request, dict) or not {'environment', 'target', 'not_before'}.issubset(request)
            or not isinstance(request['environment'], str) or not request['environment']
            or not isinstance(evidence, dict)):
        ev.stop('invalid_evidence', 'Require numeric request identity and fresh metadata evidence')
    ev.origin(request['target'])
    ev.instant(request['not_before'])
    if 'sequence_normalization_verification' in evidence:
        return verify(evidence['sequence_normalization_verification'], request, evidence.get('metadata'))
    if project_root is None:
        ev.stop('sequence_semantics_unverified', 'Select a project to resolve retained numeric conversion qualification')
    root = Path(project_root).resolve(strict=True)
    if root.parent != (REPO / 'project').resolve() or root.name == '_template':
        ev.stop('invalid_project', 'Numeric qualification requires the selected project workspace')
    index_path = root / 'artifacts/artifact-index.json'
    if not index_path.resolve(strict=True).is_relative_to(root) or not (root / 'state/project-state.json').resolve(strict=True).is_relative_to(root):
        ev.stop('invalid_project', 'Numeric qualification index or project state escapes the selected workspace')
    index = ev.strict_json(index_path.read_text())
    state = ev.strict_json((root / 'state/project-state.json').read_text())
    if (not isinstance(index, dict) or not isinstance(state, dict) or not isinstance(index.get('artifacts'), list)
            or index.get('project_id') != root.name or state.get('project_id') != root.name):
        ev.stop('invalid_project', 'Project identity mismatch')
    valid, rejected = [], []
    for artifact in index.get('artifacts', []):
        if (not isinstance(artifact, dict) or artifact.get('skill_id') != SKILL
                or artifact.get('artifact_type') != 'validation_result'
                or not isinstance(artifact.get('status'), str)
                or artifact['status'] not in {'reviewed', 'approved'}):
            continue
        try:
            ref = artifact.get('location')
            if not isinstance(ref, str) or Path(ref).is_absolute() or '..' in Path(ref).parts or '\\' in ref:
                raise ValueError('Unsafe qualification path')
            path = ((REPO / ref) if ref.startswith('project/') else (root / ref)).resolve(strict=True)
            if not path.is_relative_to(root / 'artifacts') or path.suffix != '.json':
                raise ValueError('Qualification must stay in selected project artifacts')
            raw_bytes = path.read_bytes()
            digest = hashlib.sha256(raw_bytes).hexdigest()
            if artifact.get('checksum') != digest:
                raise ValueError('Registered qualification checksum is missing or differs from the artifact bytes')
            proof = ev.strict_json(raw_bytes.decode('utf-8'))
            result = verify(proof, request, evidence.get('metadata'))
            valid.append((ev.instant(proof['after']['receipt']['captured_at']), digest, str(path.relative_to(root)), result))
        except (ValueError, KeyError, TypeError, OSError) as error:
            rejected.append({'artifact_id': artifact.get('artifact_id'), 'reason': str(error)})
    if not valid:
        ev.stop('sequence_semantics_unverified', 'No valid registered target/metadata-bound conversion qualification; fractional preparation is blocked')
    newest = max(v[0] for v in valid)
    candidates = [v for v in valid if v[0] == newest]
    if len({v[1] for v in candidates}) != 1:
        ev.stop('ambiguous_reference', 'Newest retained numeric qualifications differ')
    _, digest, ref, result = sorted(candidates, key=lambda v: v[2])[0]
    return {**result, 'lookup_authority': 'artifacts/artifact-index.json',
            'index_sha256': hashlib.sha256(index_path.read_bytes()).hexdigest(),
            'qualification_ref': ref, 'qualification_sha256': digest, 'rejected_candidates': rejected}


def registration_candidate(project_root, proof_path, context_path, artifact_id):
    """Validate existing evidence and produce a registry handoff; never edit the index."""
    root = Path(project_root).resolve(strict=True)
    if root.parent != (REPO / 'project').resolve() or root.name == '_template':
        ev.stop('invalid_project', 'Numeric qualification requires the selected project workspace')
    state_path = root / 'state/project-state.json'
    index_path = root / 'artifacts/artifact-index.json'
    if not state_path.resolve(strict=True).is_relative_to(root) or not index_path.resolve(strict=True).is_relative_to(root):
        ev.stop('invalid_project', 'Project state or index escapes the selected workspace')
    state = ev.strict_json(state_path.read_text())
    index = ev.strict_json(index_path.read_text())
    if (not isinstance(state, dict) or not isinstance(index, dict)
            or state.get('project_id') != root.name or index.get('project_id') != root.name
            or not isinstance(index.get('artifacts'), list)):
        ev.stop('invalid_project', 'Project identity mismatch')
    if not isinstance(artifact_id, str) or not artifact_id.strip():
        ev.stop('invalid_input', 'Require a nonempty artifact ID')
    path = Path(proof_path).resolve(strict=True)
    if not path.is_relative_to(root / 'artifacts') or path.suffix != '.json':
        ev.stop('invalid_project', 'Qualification must stay in selected project artifacts')
    raw_bytes = path.read_bytes()
    proof = ev.strict_json(raw_bytes.decode('utf-8'))
    context = ev.strict_json(Path(context_path).read_text())
    if not isinstance(context, dict) or not isinstance(context.get('evidence'), dict):
        ev.stop('invalid_evidence', 'Require request and fresh metadata evidence')
    request = context.get('request')
    if (not isinstance(request, dict) or not {'environment', 'target', 'not_before'}.issubset(request)):
        ev.stop('invalid_evidence', 'Require numeric request identity and freshness boundary')
    ev.origin(request['target'])
    ev.instant(request['not_before'])
    result = verify(proof, request, context['evidence'].get('metadata'))
    return {'status': 'validated_registration_candidate', 'execution_authorized': False,
            'registration_performed': False,
            'artifact_metadata': {'artifact_id': artifact_id, 'skill_id': SKILL,
                                  'artifact_type': 'validation_result',
                                  'location': str(path.relative_to(REPO.resolve())),
                                  'checksum': hashlib.sha256(raw_bytes).hexdigest()},
            'verification': result,
            'pending': ['review retained qualification evidence and test-record ownership',
                        'register reviewed artifact through core.project-mgmt.artifact-registry-manager']}


def main():
    parser = argparse.ArgumentParser(description='Validate retained numeric qualification and prepare a registry handoff; no network or writes.')
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--proof', required=True, type=Path)
    parser.add_argument('--context', required=True, type=Path,
                        help='JSON request and fresh evidence.metadata capture')
    parser.add_argument('--artifact-id', required=True)
    args = parser.parse_args()
    try:
        result = registration_candidate(args.project_root, args.proof, args.context, args.artifact_id)
    except (ev.DffError, OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({'status': 'blocked', 'code': getattr(exc, 'code', 'invalid_evidence'),
                          'message': str(exc)}))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
