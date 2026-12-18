"""Load environment choices through the governed REST client, then create customer Excel."""
from __future__ import annotations
import argparse
import csv
from datetime import datetime, timezone
import json
import re
from pathlib import Path
import subprocess
import sys
from urllib.parse import urlsplit
from workbook_io import read_input_bytes, validate_new_outputs

ROOT = Path(__file__).resolve().parents[1]
TASK = 'EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES'
RESOURCES = {
    'currencies': ('/fscmRestApi/resources/11.13.18.05/preferredCurrenciesLOV',
                   'CurrencyCode,Name,CurrencyFlag,EnabledFlag,DisplaySequence', 'CurrencyCode'),
}


def repository():
    for parent in ROOT.parents:
        if (parent/'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py').is_file() and (parent/'AGENTS.md').is_file():
            return parent
    raise ValueError('The installed FSCR REST client could not be located.')


def check_profile(properties, environment):
    # Inspect only target labels, never retain or print authentication properties.
    selected = {}
    for line in read_input_bytes(properties).decode('utf-8').splitlines():
        key, separator, value = line.partition('=')
        if separator and key.strip() in ('environment','restBaseUrl'):
            if key.strip() in selected:
                raise ValueError('Duplicate environment target property.')
            selected[key.strip()] = value.strip()
    target = urlsplit(selected.get('restBaseUrl',''))
    if (selected.get('environment') != environment or target.scheme != 'https'
            or not target.hostname or target.username or target.password
            or target.query or target.fragment or target.path not in ('','/')):
        raise ValueError('Select a matching environment profile with an HTTPS Fusion origin.')
    return selected['restBaseUrl'].rstrip('/')


def collect_pages(fetch, folder, kind):
    """Require complete, contiguous server pages; never manufacture completeness."""
    rows = []; evidence = []; offset = 0
    for index in range(100):
        destination = folder/f'{kind}-{index:03d}.json'
        page = fetch(kind, offset, destination)
        items = page.get('items'); count = page.get('count'); limit = page.get('limit')
        if (not isinstance(items,list) or type(count) is not int or count != len(items)
                or page.get('offset') != offset or type(limit) is not int or limit <= 0
                or count > limit or type(page.get('hasMore')) is not bool):
            raise ValueError(f'{kind}: the environment returned an incomplete or inconsistent page.')
        rows.extend(items); evidence.extend([str(destination)]*count)
        if len(rows) > (4999 if kind == 'currencies' else 30000):
            raise ValueError(f'{kind}: choice capacity exceeded; no workbook was created.')
        if not page['hasMore']:
            return rows, evidence
        if count == 0:
            raise ValueError(f'{kind}: pagination made no progress.')
        offset += count
    raise ValueError(f'{kind}: pagination did not finish; no workbook was created.')


def normalize_choices(currency_rows, currency_evidence):
    currencies = []; codes = set()
    for row, evidence in zip(currency_rows,currency_evidence):
        code = row.get('CurrencyCode'); name = row.get('Name')
        if (not isinstance(code,str) or not code or code != code.strip() or code in codes
                or type(row.get('CurrencyFlag')) is not bool or type(row.get('EnabledFlag')) is not bool):
            raise ValueError('Currencies contain an unknown contract or duplicate code.')
        codes.add(code)
        if row['CurrencyFlag'] and row['EnabledFlag']:
            if not isinstance(name,str) or not name:
                raise ValueError('A currency name is missing.')
            currencies.append({'code':code,'name':name,'currency_flag':'Y','enabled_flag':'Y',
                               'evidence':evidence+'#CurrencyCode='+code,
                               'display_sequence':row.get('DisplaySequence')})
    currencies.sort(key=lambda r:(r['display_sequence'] if isinstance(r['display_sequence'],(int,float)) else 1e12,r['code']))
    if not currencies:
        raise ValueError('Currency choices must be available before customer delivery.')
    return currencies


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--environment',required=True); parser.add_argument('--properties',type=Path,required=True)
    parser.add_argument('--project-root',type=Path,required=True); parser.add_argument('--output',type=Path,required=True)
    inputs=parser.add_mutually_exclusive_group()
    inputs.add_argument('--input',type=Path)
    inputs.add_argument('--csv','--ebs-rules',dest='ebs_rules',type=Path,help='Audit-list rules CSV to populate a requested review workbook.')
    parser.add_argument('--ebs-assignments',type=Path,help=argparse.SUPPRESS);parser.add_argument('--ebs-decisions',type=Path)
    parser.add_argument('--node',type=Path,help=argparse.SUPPRESS)
    parser.add_argument('--node-modules',type=Path,help=argparse.SUPPRESS); parser.add_argument('--preview',type=Path)
    parser.add_argument('--repository',type=Path,help='Explicit FSCR checkout when authoring in an isolated stage.')
    parser.add_argument('--dry-run',action='store_true')
    args = parser.parse_args()
    try:
        if args.preview:
            raise ValueError('Open the generated workbook to review the template layout; PNG rendering is not part of this portable generator.')
        if args.ebs_assignments:
            raise ValueError('Business Unit assignments are outside this skill scope. Supply only the EBS rules CSV.')
        if args.ebs_decisions and not args.ebs_rules:
            raise ValueError('Mapping decisions require a source rules CSV.')
        repo = args.repository.absolute() if args.repository else repository()
        if not (repo/'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py').is_file() or not (repo/'AGENTS.md').is_file():
            raise ValueError('Select the FSCR checkout containing the governed REST client.')
        project = args.project_root.absolute(); output = args.output.absolute()
        validate_new_outputs([output],[p for p in (args.input,args.properties,args.ebs_rules,args.ebs_assignments,args.ebs_decisions) if p])
        # Validate local EBS inputs before any environment calls.
        if args.ebs_rules:
            from ebs_intake import read_csv, read_decisions, RULE_KEYS, CRITERIA
            read_csv(args.ebs_rules,RULE_KEYS | {v[0] for v in CRITERIA})
            if args.ebs_decisions:read_decisions(args.ebs_decisions)
        if not (project/'state/project-state.json').is_file() or not output.is_relative_to(project/'artifacts'):
            raise ValueError('Select an initialized project and a new workbook under its artifacts directory.')
        origin = check_profile(args.properties,args.environment)
        stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
        exports = project/'exports/financials/expenses/manage-expense-audit-list-rules'/('customer-references-'+stamp)
        references = output.with_name(output.stem+'-references.json')
        model_output = (output.with_name(output.stem+'-ebs-intake.json') if args.ebs_rules else
                        output.with_name(output.stem+'-captured-entries.json') if args.input else None)
        # Preflight every destination, including derived artifacts and the export
        # tree, before creating directories or starting a governed live lookup.
        validate_new_outputs([output,references,exports]+([model_output] if model_output else []),
                             [p for p in (args.input,args.properties,args.ebs_rules,args.ebs_decisions) if p])
        if args.dry_run:
            print(json.dumps({'status':'planned','environment':args.environment,'readOnlyResources':[v[0] for v in RESOURCES.values()],'outputWritten':False}));return 0
        exports.mkdir(mode=0o700,parents=True,exist_ok=False)
        def fetch(kind,offset,destination):
            endpoint,fields,order = RESOURCES[kind]
            cmd = [sys.executable,'-B',str(repo/'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),endpoint,
                   '--properties',str(args.properties),'--token-cache','auto','--open-browser',
                   '--header','REST-Framework-Version=9','--query','onlyData=true','--query','limit=500',
                   '--query','offset='+str(offset),'--query','fields='+fields,'--query','orderBy='+order,
                   '--output',str(destination)]
            result = subprocess.run(cmd,cwd=repo,capture_output=True,text=True)
            if result.returncode:
                raise ValueError(f'Could not load {kind} from {args.environment} (client exit {result.returncode}). No customer workbook was produced.')
            return json.loads(read_input_bytes(destination))
        cr,ce = collect_pages(fetch,exports,'currencies')
        currencies = normalize_choices(cr,ce)
        catalog = {'task_code':TASK,'environment':args.environment,'base_url':origin,'complete':True,
                   'captured_at':datetime.now(timezone.utc).isoformat(),'visibility':'Complete returned collection for the authenticated user; not global enterprise visibility',
                   'currency_filters':{'currency_flag':'Y','enabled_flag':'Y'},'currencies':currencies}
        output.parent.mkdir(parents=True,exist_ok=True)
        validate_new_outputs([references],[output])
        with references.open('x') as stream:json.dump(catalog,stream,indent=2);stream.write('\n')
        model = None
        if args.ebs_rules:
            from ebs_intake import convert, read_decisions
            parsed=convert(args.ebs_rules,args.ebs_assignments,read_decisions(args.ebs_decisions) if args.ebs_decisions else {},references,args.environment)
            model=model_output
            validate_new_outputs([model],[p for p in (args.ebs_rules,args.ebs_assignments,args.ebs_decisions) if p])
            with model.open('x') as stream:json.dump(parsed,stream,indent=2);stream.write('\n')
            if parsed['status']!='parsed':
                print(json.dumps({'status':'invalid','issues':parsed['issues'],'report':str(model),'outputWritten':False},indent=2));return 2
        if args.input:
            from intake_workbook import parse_workbook
            parsed = parse_workbook(args.input,references,args.environment)
            if parsed['status'] == 'invalid':
                print(json.dumps({'status':'invalid','issues':parsed['issues'],'outputWritten':False},indent=2));return 2
            model = model_output;validate_new_outputs([model],[args.input])
            with model.open('x') as stream:json.dump(parsed,stream,indent=2);stream.write('\n')
        command = ([str(args.node),str(ROOT/'scripts/create_workbook.mjs')] if args.node else
                   [sys.executable,'-B',str(ROOT/'scripts/create_workbook.py')])
        command.extend(['--output',str(output),'--references',str(references),'--environment',args.environment])
        if model:command.extend(['--input',str(model)])
        completed = subprocess.run(command,cwd=repo)
        if completed.returncode:
            raise ValueError('Customer workbook generation failed; the original workbook was preserved.')
        print(json.dumps({'status':'created','environment':args.environment,'output':str(output),
                          'currencies':len(currencies),'references':str(references)}))
        return 0
    except (ValueError,OSError,KeyError,TypeError,UnicodeError,csv.Error) as exc:
        print('Customer workbook: '+str(exc),file=sys.stderr);return 2


if __name__=='__main__':raise SystemExit(main())
