#!/usr/bin/env python3
"""Check only the COTO provider component; never certify all dependencies."""
import argparse
import json
from pathlib import Path
import fsm_task_adapter as adapter

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--baseline',type=Path,required=True)
    parser.add_argument('--blueprint',type=Path,required=True)
    args=parser.parse_args()
    try:
        contract=adapter._load_contract(adapter._default_contract_path());baseline=adapter._read_package(args.baseline,contract);blueprint=adapter._read_json(args.blueprint)
        adapter._validate_blueprint(contract,blueprint,baseline)
        proofs=adapter._coto_provider_bindings(contract,blueprint,baseline)
        status='passed' if proofs else 'not_applicable'
        result={'status':'PASS_COMPONENT' if proofs else 'NOT_APPLICABLE','scope':'COTO-PROVIDER only; owner/PTP and other dependencies are not certified',
                'componentResult':{'id':'COTO-PROVIDER','status':status,'bindings':proofs},
                'aggregateCommand':'verify_coto_dependencies.py'}
    except (OSError,ValueError,TypeError) as exc:
        result={'status':'BLOCKED','componentResult':{'id':'COTO-PROVIDER','status':'blocked','message':str(exc)}}
    print(json.dumps(result,indent=2))
    return 0 if result['status'] in ('PASS_COMPONENT','NOT_APPLICABLE') else 1

if __name__=='__main__':raise SystemExit(main())
