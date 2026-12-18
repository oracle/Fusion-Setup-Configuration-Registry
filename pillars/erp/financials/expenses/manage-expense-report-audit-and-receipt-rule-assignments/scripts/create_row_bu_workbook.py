"""Create a blank customer assignment sheet with a Business Unit dropdown per row."""
import argparse
import json
from pathlib import Path

from create_workbook import ROOT, artifact_paths
from create_shared_bu_workbook import read_json


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path,
                        help='Current-request bundle of complete prepared_models.')
    parser.add_argument('--output', required=True, type=Path)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--request-id', required=True)
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--dry-run', action='store_true')
    args = parser.parse_args()
    try:
        source, destination = artifact_paths(args.project_root, args.input, args.output)
        _, bundle = read_json(source)
        if (not isinstance(bundle, dict) or set(bundle) != {'schema_version', 'prepared_models'}
                or bundle['schema_version'] != '1.0'
                or not isinstance(bundle['prepared_models'], list) or not bundle['prepared_models']):
            raise ValueError('Supply the complete current-request prepared_models bundle.')
        models = bundle['prepared_models']
        if any(not isinstance(model, dict) or model.get('environment') != args.environment
               or model.get('request_id') != args.request_id for model in models):
            raise ValueError('Every prepared Business Unit must match this environment and current request.')
        from assignment_row_bu_workbook import build_row_bu_bytes
        raw = build_row_bu_bytes((ROOT/'assets/expense-rule-assignments.xlsx').read_bytes(),
                                 prepared_models=models)
        if not args.dry_run:
            with destination.open('xb') as stream:
                stream.write(raw)
        print(json.dumps({'status': 'valid' if args.dry_run else 'created',
                          'output_written': not args.dry_run,
                          'business_units': len(models), 'business_unit_selection': 'per_row',
                          'dynamic_rule_lovs': True, 'dynamic_saved_history_validation': True,
                          'import_ready': False}))
        return 0
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        print('Workbook generation failed: '+str(exc))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
