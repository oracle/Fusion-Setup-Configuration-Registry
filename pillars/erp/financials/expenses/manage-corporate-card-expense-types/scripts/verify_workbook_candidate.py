"""Offline post-import reconciliation for a receipt-bound workbook candidate."""
import argparse
import json
from pathlib import Path

import fsm_task_adapter as adapter
from prepare_workbook_candidate import digest, captured_parent, PARENT
from workbook_intake import preflight, require


def verify(preparation, export, evidence_path):
    preparation = Path(preparation)
    receipt = json.loads((preparation/'preparation-receipt.json').read_text())
    require(receipt.get('parent_projection') is not True,
            'The parent CSV projection was withdrawn after duplicate-create failure; reconcile the separate Apps Common Lookups label stage')
    require(receipt['status']=='PREPARED' and receipt['candidate_ready'], 'No prepared candidate to reconcile')
    for item in receipt['generated_artifacts']:
        require(digest(item['path'])==item['sha256'], 'Prepared artifact changed after validation')
    evidence = json.loads(Path(evidence_path).read_text())
    # Reuse the exact task/environment, freshness and complete identity checks;
    # the frozen intake prevents a later workbook edit changing this request.
    design=preflight(json.loads((preparation/'workbook-intake.json').read_text()), evidence, receipt['environment'])
    require(design['status']=='validated_design' and not design['blockers'], 'Post-import workbook preflight blocked')
    parent_ops=[op for op in design['operations'] if op['entity']==PARENT]
    if parent_ops:
        parent=captured_parent(evidence,evidence['base_url'])
        require(len(parent_ops)==1 and receipt.get('verified_parent_labels')==parent_ops[0]['values']
                and all(parent.get(field)==value for field,value in parent_ops[0]['values'].items()),
                'Parent label readback no longer matches the original workbook request')
    contract = json.loads((preparation/'effective-contract.json').read_text())
    canonical = json.loads((Path(__file__).resolve().parents[1]/'e2e-adapter.json').read_text())
    persisted = adapter._read_package(Path(export), canonical)
    require(persisted.metadata['ProcessEnv'].casefold()==receipt['environment'].casefold(), 'Post-export environment mismatch')
    result=adapter.reconcile(contract,Path(receipt['effective_baseline']),preparation/'candidate.zip',
                             preparation/'blueprint.json',preparation/'requirements.json',Path(export))
    result['verified_parent_labels']=receipt.get('verified_parent_labels',{})
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('preparation','export','lookup-evidence','output'):
        parser.add_argument('--'+name,type=Path,required=True)
    args = parser.parse_args()
    try:
        require(not args.output.exists(), 'Reconciliation output already exists')
        result = verify(args.preparation,args.export,args.lookup_evidence)
        adapter._write_json(args.output,result)
        print(json.dumps(dict(status=result['status'],report=str(args.output))))
        return 0 if result['status']=='PASS' else 2
    except (OSError,ValueError,KeyError,TypeError) as exc:
        print(json.dumps(dict(status='BLOCKED',message=str(exc))))
        return 2


if __name__=='__main__':
    raise SystemExit(main())
