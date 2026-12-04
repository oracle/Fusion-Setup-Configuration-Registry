"""Offline FSM code preparation after any requested parent labels are verified.

Raw exports are never overwritten. HTTP, approval and import remain core owned.
"""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import zipfile

import fsm_task_adapter as adapter
from assemble_lookup_evidence import collection, origin
from workbook_intake import parse_workbook, preflight, require, TYPE

PARENT = 'ORA_FINANCIALS_GENERIC_LOOKUP_TYPE'


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def scalar(value):
    return '' if value is None else str(value)


def captured_parent(evidence, base_url):
    require(origin(evidence.get('base_url', '')) == origin(base_url), 'Lookup origin differs from target')
    pages = []
    for item in evidence.get('source_artifacts', []):
        path = Path(item['path'])
        require(path.is_file() and digest(path) == item['sha256'], 'Lookup source missing or changed')
        if re.fullmatch(r'parents-\d+\.json', path.name):
            pages.append((int(path.stem.split('-')[-1]), json.loads(path.read_text())))
    pages.sort(key=lambda item:item[0])
    require([i for i,_ in pages] == list(range(len(pages))), 'Missing parent capture pages')
    rows = collection([page for _,page in pages], base_url)
    require(len(rows) == 1 and rows[0].get('LookupType') == TYPE, 'Fixed existing parent missing or ambiguous')
    parent = rows[0]
    checked = evidence['checks']['type']['rows']
    require(len(checked)==1 and all(str(parent.get(k))==str(checked[0].get(k))
            for k in ('LookupType','ViewApplicationId','ModuleId','CustomizationLevel')),
            'Raw parent differs from assembled identity')
    return parent


def prepare(workbook, template_path, baseline_path, evidence_path, environment, base_url, output):
    output = Path(output)
    require(not output.exists() and not output.is_symlink(), 'Preparation requires a new output directory')
    canonical_path = Path(__file__).resolve().parents[1]/'e2e-adapter.json'
    input_paths = (workbook,template_path,baseline_path,evidence_path,canonical_path)
    input_hashes = {str(Path(p).resolve()):digest(p) for p in input_paths}
    canonical = json.loads(canonical_path.read_text())
    evidence = json.loads(Path(evidence_path).read_text())
    intake = parse_workbook(workbook)
    design = preflight(intake, evidence, environment)
    require(design['status']=='validated_design' and not design['blockers'], 'Workbook preflight did not pass')
    require(origin(evidence.get('base_url',''))==origin(base_url), 'Evidence target origin mismatch')
    template = adapter._read_package(Path(template_path), canonical)
    baseline = adapter._read_package(Path(baseline_path), canonical)
    adapter._validate_source_pair(canonical, template, baseline)
    require(all(adapter._schema_fingerprint(canonical, source)==canonical['package']['schemaFingerprint']
                for source in (template,baseline)), 'Raw source schema differs from the canonical task contract')
    require(baseline.metadata['ProcessEnv'].casefold()==environment.casefold(), 'Export environment differs from target')
    parent_ops = [op for op in design['operations'] if op['entity']==PARENT]
    verified_parent_labels = {}
    if parent_ops:
        parent=captured_parent(evidence,base_url)
        require(len(parent_ops)==1 and parent_ops[0]['action']=='update'
                and parent_ops[0]['targetKey']==dict(LookupType=TYPE,ViewApplicationId=str(parent['ViewApplicationId'])),
                'Parent label identity differs from current readback')
        verified_parent_labels=parent_ops[0]['values']
        require(verified_parent_labels and set(verified_parent_labels)<={'Meaning','Description'}
                and all(parent.get(field)==value for field,value in verified_parent_labels.items()),
                'FSM cannot update lookup-type labels: complete and verify the Apps Common Lookups label stage first; do not emit a partial code import')
        design=dict(design,operations=[op for op in design['operations'] if op['entity']!=PARENT])
    contract = canonical
    output.mkdir(parents=True)
    receipt = dict(status='preparing', task_code=canonical['task']['code'], environment=environment,
                   base_url=base_url, generated_at=datetime.now(timezone.utc).isoformat(),
                   source_artifacts=[dict(path=p,sha256=sha) for p,sha in input_hashes.items()],
                   parent_projection=False,
                   verified_parent_labels=verified_parent_labels,
                   candidate_ready=False, import_approved=False)
    try:
        adapter._write_json(output/'effective-contract.json', contract)
        adapter._write_json(output/'workbook-intake.json', intake)
        adapter._write_json(output/'workbook-preflight.json', design)
        adapter._write_json(output/'design.json', dict(operations=design['operations']))
        (output/'request.txt').write_text('Apply all supplied workbook changes to the existing fixed corporate-card lookup. No import approval.\n')
        blueprint, preview, requirements = adapter.normalize_design(contract, Path(baseline_path), output/'request.txt', output/'design.json')
        for name,value in [('blueprint',blueprint),('preview',preview),('requirements',requirements)]:
            adapter._write_json(output/(name+'.json'),value)
        args = (contract,Path(template_path),Path(baseline_path),output/'blueprint.json',output/'requirements.json')
        build = adapter.build_candidate(*args,output/'candidate.zip')
        if build['status']=='NO_OP':
            receipt.update(status='NO_OP', candidate_ready=False)
        else:
            validation = adapter.validate_candidate(*args,output/'candidate.zip')
            require(validation['status']=='PASS', 'Candidate validation failed')
            adapter._write_json(output/'validation.json',validation)
            deterministic = adapter.determinism_check(*args)
            require(deterministic['status']=='PASS', 'Candidate is not deterministic')
            adapter._write_json(output/'determinism.json',deterministic)
            receipt.update(status='PREPARED',candidate_ready=True,candidate_sha256=digest(output/'candidate.zip'))
        receipt.update(effective_template=str(Path(template_path).resolve()),effective_baseline=str(Path(baseline_path).resolve()))
        receipt['generated_artifacts'] = [dict(path=str(p.resolve()),sha256=digest(p)) for p in sorted(output.iterdir()) if p.is_file()]
        require(all(digest(p)==sha for p,sha in input_hashes.items()), 'Preparation input changed during validation')
        return receipt
    except Exception:
        receipt.update(status='BLOCKED',candidate_ready=False)
        raise
    finally:
        adapter._write_json(output/'preparation-receipt.json',receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('workbook','template','baseline','lookup-evidence','output'):
        parser.add_argument('--'+name, type=Path, required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--base-url', required=True)
    args = parser.parse_args()
    try:
        receipt = prepare(args.workbook,args.template,args.baseline,args.lookup_evidence,
                          args.environment,args.base_url,args.output)
        print(json.dumps(dict(status=receipt['status'],candidate_ready=receipt['candidate_ready'],
                              import_approved=False,receipt=str(args.output/'preparation-receipt.json'))))
        return 0
    except (OSError,ValueError,KeyError,TypeError,zipfile.BadZipFile) as exc:
        print(json.dumps(dict(status='BLOCKED', failure_class='input_validation', message=str(exc))))
        return 2


if __name__=='__main__':
    raise SystemExit(main())
