"""Verify one exact Currency through the governed REST client; never retry."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import sys
from urllib.parse import quote

from prepare_customer_workbook import check_profile, repository
from workbook_io import read_input_bytes, validate_new_outputs

TASK = 'EXM_MANAGE_EXPENSE_AUDIT_LIST_RULES'
RESOURCE = '/fscmRestApi/resources/11.13.18.05/preferredCurrenciesLOV/'


def currency_path(code):
    if (not isinstance(code, str) or not code or code != code.strip()
            or len(code) > 15 or code in ('.', '..')
            or any(ord(c) < 32 or ord(c) == 127 or c in '/\\' for c in code)):
        raise ValueError('Enter one literal Currency code, up to 15 characters.')
    return RESOURCE + quote(code, safe='')


def validate_response(data, code):
    if (not isinstance(data, dict) or data.get('CurrencyCode') != code
            or type(data.get('CurrencyFlag')) is not bool
            or type(data.get('EnabledFlag')) is not bool):
        raise ValueError('Currency preflight unavailable: unexpected exact-item response.')
    if not data['CurrencyFlag'] or not data['EnabledFlag']:
        raise ValueError('Currency is not an enabled monetary choice in this environment.')


def verify(code, environment, properties, project, output):
    endpoint = currency_path(code)
    project = project.absolute(); output = output.absolute()
    if (not (project/'state/project-state.json').is_file()
            or not output.is_relative_to(project/'artifacts')):
        raise ValueError('Choose an initialized project and a new receipt under its artifacts.')
    check_profile(properties, environment)
    folder = project/'exports/financials/expenses/manage-expense-audit-list-rules'/(
        'currency-check-' + datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ'))
    validate_new_outputs([output, folder], [properties])
    folder.mkdir(mode=0o700, parents=True)
    response = folder/'response.json'
    command = [sys.executable, '-B', str(repository()/'core/fusion-api/rest-api-client/scripts/fusion_rest_client.py'),
               endpoint, '--properties', str(properties), '--token-cache', 'auto',
               '--header', 'REST-Framework-Version=9', '--query', 'onlyData=true',
               '--query', 'fields=CurrencyCode,CurrencyFlag,EnabledFlag', '--output', str(response)]
    result = subprocess.run(command, capture_output=True, text=True)
    if result.returncode:
        status = re.search(r'HTTP (\d{3})', result.stdout + '\n' + result.stderr)
        detail = 'HTTP ' + status.group(1) if status else 'client failure'
        if status and status.group(1) == '404':
            raise ValueError('Currency was not found in this environment (HTTP 404).')
        raise ValueError('Currency preflight unavailable (' + detail + '); no receipt or retry.')
    validate_response(json.loads(read_input_bytes(response)), code)
    receipt = {'task_code': TASK, 'environment': environment,
               'captured_at': datetime.now(timezone.utc).isoformat(),
               'items': [{'entity': 'EXM_AUDIT_LIST_RULE', 'field': 'MonthlyTotalCurrencyCode',
                          'resolver': 'RES-CURRENCY', 'value': code, 'status': 'verified',
                          'evidence': str(response) + '#CurrencyCode=' + code}]}
    output.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    validate_new_outputs([output], [properties, response])
    with output.open('x') as stream:
        json.dump(receipt, stream, indent=2); stream.write('\n')
    return {'status': 'verified', 'currency': code, 'receipt': str(output)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--currency', required=True)
    parser.add_argument('--environment', required=True)
    parser.add_argument('--properties', required=True, type=Path)
    parser.add_argument('--project-root', required=True, type=Path)
    parser.add_argument('--output', required=True, type=Path)
    args = parser.parse_args()
    try:
        print(json.dumps(verify(args.currency, args.environment, args.properties,
                                args.project_root, args.output)))
        return 0
    except (ValueError, OSError, TypeError, KeyError) as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
