#!/usr/bin/env python3
"""Validate immutable issuer packages and supplied tenant evidence; never call Fusion."""
import argparse
import json
from pathlib import Path
from dataclasses import replace
import fsm_task_adapter as adapter
from issuer_validation import check_references, verify_readback
from prepare_issuer_inputs import read_json


def evaluate(args):
    contract = adapter._load_contract(args.contract)
    design = read_json(args.blueprint)
    evidence = read_json(args.evidence)
    if not isinstance(evidence, dict):
        raise ValueError('Tenant evidence must be an object.')
    package = adapter.validate_candidate(contract, args.template, args.baseline, args.blueprint, args.requirements, args.candidate)
    if package.get('status') != 'PASS':
        return {'status': 'FAIL', 'stage': 'package', 'failureClass': 'input validation', 'package': package, 'submissionReady': False}
    baseline = adapter._read_package(args.baseline, contract)
    hashes = {name: adapter._sha256_path(getattr(args, name)) for name in ('template', 'baseline', 'blueprint', 'requirements', 'candidate')}
    expected = {'templateSha256': hashes['template'], 'baselineSha256': hashes['baseline'], 'release': baseline.metadata['ProcessRelease'], 'exportEnvironment': baseline.metadata['ProcessEnv']}
    if args.command == 'preflight':
        result = check_references(design, evidence, args.environment, args.base_url, args.max_age_seconds)
        if evidence.get('sourcePackages') != expected:
            result['errors'].append({'check': 'sourcePackages', 'message': 'Template/baseline hashes, export release and export environment must match the source collection receipt.'})
            result.update(status='BLOCKED', submissionReady=False)
        # A package can be reused only with a newly evaluated readiness report;
        # candidate approval and job-state checks remain owned by core.
        result['nextAction'] = 'Attach this immutable readiness report to CCI.DESIGN, then use core Task Hook and exact-candidate approval. Re-evaluate before submission if inputs, environment, snapshots or package change.'
    else:
        result = verify_readback(design, evidence, args.environment, args.base_url, args.max_age_seconds)
        if evidence.get('candidateSha256') != hashes['candidate']:
            result.update(status='UNVERIFIED'); result['errors'].append('Readback must identify the exact submitted candidate hash.')
        if not args.after_export:
            result['preservation'] = {'status': 'UNVERIFIED', 'reason': 'Fresh post-import FSM export is required for baseline preservation.'}
        else:
            after = adapter._read_package(args.after_export, contract)
            adapter._validate_source_pair(contract, replace(baseline, rows={n: [] for n in baseline.rows}), after)
            after_hash = adapter._sha256_path(args.after_export)
            losses = adapter._preservation_losses(contract, baseline, after)
            bound = evidence.get('afterExportSha256') == after_hash
            result['preservation'] = {'status': 'PASS' if bound and not losses else 'FAIL', 'losses': losses, 'evidenceBound': bound, 'afterExportSha256': after_hash}
        if result['preservation']['status'] != 'PASS': result['status'] = 'UNVERIFIED'
        result['submissionReady'] = False
    result.update(stage=args.command, environment=args.environment, baseUrl=args.base_url, artifactSha256=hashes, approvalGranted=False)
    if result['status'] != 'PASS': result['failureClass'] = 'input validation'
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('command', choices=['preflight', 'verify'])
    parser.add_argument('--contract', type=Path, default=Path(__file__).resolve().parents[1] / 'e2e-adapter.json')
    for field in ('template', 'baseline', 'blueprint', 'requirements', 'candidate', 'evidence'):
        parser.add_argument('--' + field, type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--base-url', required=True)
    parser.add_argument('--max-age-seconds', type=int, default=3600, help='Explicit evidence freshness policy, 1..86400 seconds; default one hour.')
    parser.add_argument('--after-export', type=Path)
    parser.add_argument('--report', type=Path)
    parser.add_argument('--dry-run', action='store_true', help='Local checks only; do not write a report.')
    args = parser.parse_args()
    try:
        result = evaluate(args)
        if args.report and not args.dry_run:
            with args.report.open('x', encoding='utf-8') as stream: stream.write(json.dumps(result, indent=2) + '\n')
    except (OSError, ValueError, TypeError, KeyError) as exc:
        result = {'status': 'FAIL', 'stage': args.command, 'failureClass': 'input validation', 'errors': [str(exc)], 'submissionReady': False}
    print(json.dumps(result, indent=2))
    return 0 if result['status'] == 'PASS' else 2


if __name__ == '__main__': raise SystemExit(main())
