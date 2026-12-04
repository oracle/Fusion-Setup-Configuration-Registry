#!/usr/bin/env python3
"""Prepare one original native ZIP; never starts a Data Loader session."""
import argparse
import json
from pathlib import Path
import sys
import native_fsm as fsm

REPO = Path(__file__).resolve().parents[6]

def project_path(value, project, allowed):
    """Enforce project storage and reject traversal and any symlink component."""
    fsm.require(project not in ('.', '..', '_template') and project and '/' not in project and '\\' not in project, 'Invalid project ID')
    path = Path(value)
    fsm.require('..' not in path.parts, 'Traversal is not allowed')
    path = path.absolute()
    base = REPO / 'project' / project
    try:
        relative = path.relative_to(base)
    except ValueError as exc:
        raise fsm.ContractError('Path must be inside selected project') from exc
    fsm.require(relative.parts and relative.parts[0] in allowed, 'Path is outside permitted project storage')
    current = REPO
    for part in path.relative_to(REPO).parts:
        current = current / part
        fsm.require(not current.is_symlink(), 'Symlink paths are not permitted')
    return path

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='command', required=True)
    capture = commands.add_parser('capture-export', help='Bind original export and terminal log to one run; exports must be at most 24 hours old')
    prepare = commands.add_parser('prepare', help='Verify both run-bound receipts and prepare one original input ZIP')
    suggest = commands.add_parser('suggest-sequences', help='Propose unused whole numbers for user confirmation; never prepare a ZIP')
    for command in (capture, prepare, suggest):
        for option in ('environment', 'project', 'run', 'run-started-at'):
            command.add_argument('--' + option, required=True)
    for option in ('archive', 'log', 'process-id', 'kind', 'receipt'):
        capture.add_argument('--' + option, required=True, **({'choices':('template','baseline')} if option == 'kind' else {}))
    for command in (prepare, suggest):
        for option in ('template', 'baseline', 'template-log', 'baseline-log', 'template-receipt', 'baseline-receipt', 'request', 'receipt'):
            command.add_argument('--' + option, required=True)
    prepare.add_argument('--output', required=True)
    args = parser.parse_args()
    try:
        context = dict(environment=args.environment, project=args.project, run=args.run, run_started_at=args.run_started_at)
        if args.command == 'capture-export':
            path = project_path(args.archive, args.project, {'exports'})
            log = project_path(args.log, args.project, {'exports'})
            receipt_path = project_path(args.receipt, args.project, {'artifacts','exports'})
            record = fsm.capture_receipt(path.read_bytes(), log.read_bytes(), **context, process_id=args.process_id, filename=path.name, template=args.kind == 'template')
            with receipt_path.open('x', encoding='utf-8') as stream: json.dump(record, stream, indent=2); stream.write('\n')
            print(json.dumps({'receipt':args.receipt, 'status':'captured'}))
            return 0
        names = ('template','baseline','template_log','baseline_log','template_receipt','baseline_receipt','request','receipt') + (('output',) if args.command == 'prepare' else ())
        paths = {name:project_path(getattr(args,name), args.project, {'exports'} if name in ('template','baseline','template_log','baseline_log') else {'artifacts','exports'}) for name in names}
        template_bytes = paths['template'].read_bytes()
        baseline_bytes = paths['baseline'].read_bytes()
        template = fsm.verify_receipt(json.loads(paths['template_receipt'].read_text()), template_bytes, paths['template_log'].read_bytes(), **context, filename=paths['template'].name, template=True)
        baseline = fsm.verify_receipt(json.loads(paths['baseline_receipt'].read_text()), baseline_bytes, paths['baseline_log'].read_bytes(), **context, filename=paths['baseline'].name, template=False)
        fsm.require(template['release'] == baseline['release'], 'Export releases differ')
        request_bytes = paths['request'].read_bytes()
        request = json.loads(request_bytes.decode('utf-8'))
        if args.command == 'suggest-sequences':
            proposal = fsm.suggest_sequences(baseline, request)
            proposal.update(environment=args.environment, project=args.project, run=args.run,
                            run_started_at=args.run_started_at, request_sha256=fsm.digest(request_bytes),
                            task='PJF_MANAGE_SERVICE_TYPES', template_sha256=template['sha256'])
            with paths['receipt'].open('x', encoding='utf-8') as stream:
                json.dump(proposal, stream, indent=2); stream.write('\n')
            print(json.dumps({'status':proposal['status'], 'receipt':str(paths['receipt']), 'output':None,
                              'suggestions':proposal['suggestions'], 'message':proposal['message']}))
            return 0
        package, outcomes = fsm.prepare(template, baseline, request)
        output, receipt = paths['output'], paths['receipt']
        fsm.require(output.resolve() != receipt.resolve() and not output.exists() and not receipt.exists(), 'Output and receipt must be distinct new files')
        status = 'prepared' if package is not None else ('review' if request['operation'] == 'review' else 'no-op')
        summary = {'environment':args.environment, 'project':args.project, 'run':args.run, 'run_started_at':args.run_started_at, 'task':'PJF_MANAGE_SERVICE_TYPES', 'template_sha256':template['sha256'], 'baseline_sha256':baseline['sha256'], 'template_request':template['request'], 'baseline_request':baseline['request'], 'original_input_sha256':fsm.digest(package) if package is not None else None, 'operation':request['operation'], 'status':status, 'outcomes':outcomes, 'limitations':['Preparation only; optional blank import behavior is unverified.', 'Receipt checks bind provided original evidence; they do not authenticate its issuer.']}
        if package is not None:
            with output.open('xb') as stream: stream.write(package)
        try:
            with receipt.open('x', encoding='utf-8') as stream: json.dump(summary, stream, indent=2); stream.write('\n')
        except Exception:
            if package is not None: output.unlink()
            raise
        print(json.dumps({'output':str(output) if package is not None else None, 'receipt':str(receipt), 'status':status}))
    except (OSError, ValueError, UnicodeError) as exc:
        print(str(exc), file=sys.stderr)
        return 1
    return 0

if __name__ == '__main__':
    raise SystemExit(main())
