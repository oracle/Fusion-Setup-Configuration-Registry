"""Prepare or verify a mapping candidate from literal workbook intent.

Offline only. The active workflow supplies complete reference captures through
core services. This helper cannot authenticate, submit, approve, or mark a
Fusion task complete.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import fsm_task_adapter as adapter
import workbook_intake as intake


def prepare(workbook, baseline, template, references, environment, base_url,
            output, project_root, candidate=None, now=None):
    paths = [Path(p) for p in (workbook, baseline, template, references)]
    if candidate is not None:
        paths.append(Path(candidate))
    for path in paths:
        intake.require(path.is_file() and not path.is_symlink(),
                       'Input must be a regular local file: ' + str(path))
    output = Path(output)
    project_root = Path(project_root)
    intake.require(project_root.is_dir() and not project_root.is_symlink(),
                   'The active project root must be an existing regular directory.')
    intake.require((project_root / 'state/project-state.json').is_file(),
                   'The active project state record is required.')
    intake.require(output.resolve().is_relative_to((project_root / 'artifacts').resolve()),
                   'Output must remain under the active project artifacts directory.')
    intake.require(not output.exists() and not output.is_symlink(),
                   'Output must be a new directory; no overwrite or retry.')
    for parent in [output.parent, *output.parents]:
        intake.require(not parent.is_symlink(), 'Output ancestors must not be symlinks.')
    before = {str(p): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
    contract = adapter._load_contract(adapter._default_contract_path())
    baseline_data = adapter._read_package(Path(baseline), contract)
    template_data = adapter._read_package(Path(template), contract)
    adapter._validate_source_pair(contract, template_data, baseline_data)
    intake.require(baseline_data.metadata['ProcessEnv'] == environment,
                   'Source export environment differs from the selected target.')
    intent = intake.read_workbook(Path(workbook), environment, base_url)
    evidence = adapter._read_json(Path(references))
    validated = intake.validate_references(intent, baseline_data, evidence,
                                          baseline_data.archive_sha256, now)
    # Only this result, derived from actual captured rows, supplies prerequisites.
    # Workbook values or caller-provided "satisfied" assertions are not used.
    binding = {
        'workbookSha256': intent['source_sha256'],
        'baselineSha256': baseline_data.archive_sha256,
        'templateSha256': template_data.archive_sha256,
        'referencesSha256': before[str(Path(references))],
        'environment': environment, 'baseUrl': base_url,
        'capturedAt': evidence['captured_at'],
    }
    design = {'operations': intent['operations'],
              'resolvedScope': binding, 'prerequisites': [], 'warnings': []}
    for field, resolver in [('Name', 'CCETM-NAME'), ('Name1', 'CCETM-NAME1')]:
        design['prerequisites'].append({
            'entity': 'EXM_CARD_EXP_TYPE_MAP', 'field': field,
            'resolver': resolver, 'status': 'satisfied',
            'evidence': dict(binding, result='exact contextual references validated')})
    for operation in intent['operations']:
        key = operation['targetKey']
        parent = next(row for row in baseline_data.rows['EXM_EXPENSE_TEMPLATE']
                      if row['BuName'] == key['EXM_EXPENSE_TEMPLATE.BuName']
                      and row['Name'] == key['EXM_EXPENSE_TEMPLATE.Name'])
        if parent.get('EnableCcMappingFlag') != 'Y':
            design['warnings'].append({
                'code': 'TEMPLATE_MAPPING_DISABLED', 'operationId': operation['id'],
                'message': 'Template corporate card mapping is not enabled. This '
                           'candidate preserves that setting; any enablement needs '
                           'the owning template task and separate approval.'})
    blueprint = adapter._normalized_blueprint(contract, design)
    adapter._validate_blueprint(contract, blueprint, baseline_data)
    requirements = adapter._requirements(contract, blueprint)
    # Preserve a complete failed-run record for errors after artifact creation.
    output.mkdir(parents=True, exist_ok=False)
    try:
        for name, data in [('input-intent.json', intent), ('normalized-design.json', design),
                           ('blueprint.json', blueprint), ('requirements.json', requirements)]:
            adapter._write_json(output / name, data)
        if candidate is None:
            result = adapter.build_candidate(contract, Path(template), Path(baseline),
                                             output / 'blueprint.json', output / 'requirements.json',
                                             output / 'candidate.zip')
        else:
            result = adapter.validate_candidate(contract, Path(template), Path(baseline),
                                                output / 'blueprint.json', output / 'requirements.json',
                                                Path(candidate))
        intake.require(all(hashlib.sha256(p.read_bytes()).hexdigest() == before[str(p)]
                           for p in paths), 'Inputs changed during preparation; candidate is invalid.')
        report = {'status': result['status'], 'taskCode': intake.TASK,
                  'binding': binding, 'referenceValidation': validated,
                  'candidateResult': result, 'warnings': design['warnings'],
                  'importApproved': False, 'liveQualified': False}
        adapter._write_json(output / 'preparation-report.json', report)
        return report
    except Exception as exc:
        adapter._write_json(output / 'preparation-error.json', {
            'status': 'failed', 'stage': 'candidate_preparation',
            'failureClass': 'artifact_persistence' if isinstance(exc, OSError) else 'input_validation',
            'message': str(exc), 'environment': environment,
            'recommendedAction': 'Correct the inputs and prepare in a new output directory; do not submit partial artifacts.'})
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for argument in ('workbook', 'baseline', 'template', 'references', 'output', 'project-root'):
        parser.add_argument('--' + argument, type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--candidate', type=Path,
                        help='Verify an existing immutable candidate instead of building one.')
    args = parser.parse_args()
    try:
        report = prepare(**vars(args))
        print(json.dumps({'status': report['status'], 'importApproved': False,
                          'liveQualified': False, 'output': str(args.output)}))
        return 0 if report['status'] in ('PASS', 'NO_OP') else 1
    except (ValueError, KeyError, OSError) as exc:
        print(json.dumps({'status': 'failed', 'message': str(exc)}))
        return 1


if __name__ == '__main__':
    raise SystemExit(main())
