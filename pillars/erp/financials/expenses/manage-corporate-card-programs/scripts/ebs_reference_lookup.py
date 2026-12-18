"""EBS reference preflight. Core owns authentication, transport and capture storage.

The CLI previews requests only. collect_administrator is called with the active
workflow's core GET transport after identity, privilege and project checks.
"""
import argparse
from datetime import date, datetime, timezone
import importlib.util
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

WORKERS = '/hcmRestApi/resources/11.13.18.05/workers'
MAPPING_TASK = 'EXM_MANAGE_CORPORATE_CARD_EXPENSE_TYPES_MAPPING'


def require(condition, message):
    if not condition:
        raise ValueError(message)


def nonblank(value):
    return isinstance(value, str) and bool(value.strip()) and not any(ord(c) < 32 for c in value)


def administrator_request(display_name, effective_date):
    require(nonblank(display_name), 'Exact Fusion display name is required')
    date.fromisoformat(effective_date)
    return {'path': WORKERS, 'method': 'GET',
            'headers': {'REST-Framework-Version': '9'},
            'params': {'q': "DisplayName='" + display_name.replace("'", "''") + "'",
                       'effectiveDate': effective_date, 'onlyData': 'true',
                       'fields': 'PersonId,PersonNumber;names:DisplayName,EffectiveStartDate,EffectiveEndDate',
                       'limit': 100, 'offset': 0}}


def collect_administrator(get_json, *, environment, base_url, display_name,
                          person_number, effective_date, scope_evidence):
    """get_json(path, params, headers) must use the selected core session/origin.

    scope_evidence is the workflow's independently reviewed coverage reference,
    proving this principal sees all persons in the importer's current GLOBAL
    name scope. A successful limited worker response cannot establish that.
    """
    origin = urlsplit(base_url)
    require(origin.scheme == 'https' and origin.hostname and not origin.username
            and not origin.password and not origin.query and not origin.fragment
            and origin.path in ('', '/'), 'Selected HTTPS origin required')
    require(all(nonblank(v) for v in (environment, person_number, scope_evidence)),
            'Environment, approved target person number and coverage evidence required')
    request = administrator_request(display_name, effective_date)
    rows, seen, offset = [], set(), 0
    for _ in range(100):
        params = dict(request['params'], offset=offset)
        page = get_json(request['path'], params, request['headers'])
        require(isinstance(page, dict) and isinstance(page.get('items'), list)
                and type(page.get('hasMore')) is bool
                and page.get('offset') == offset, 'Incomplete worker page')
        items = page['items']
        require(page.get('count') == len(items), 'Worker page count mismatch')
        for worker in items:
            require(isinstance(worker, dict), 'Invalid worker row')
            pid = worker.get('PersonId')
            # Framework v9 describes BigInt identities as decimal strings.
            # Keep person numbers literal; normalize only the surrogate ID.
            if isinstance(pid, str) and pid.isascii() and pid.isdecimal() and len(pid) <= 19:
                pid = int(pid)
            require(type(pid) is int and 0 < pid <= 2**63 - 1 and pid not in seen,
                    'Duplicate or invalid worker identity')
            seen.add(pid)
            names = worker.get('names')
            require(isinstance(names, dict) and names.get('hasMore') is False
                    and isinstance(names.get('items'), list), 'Incomplete worker names')
            for name in names['items']:
                require(isinstance(name, dict), 'Invalid worker name row')
                require(name.get('NameType') is not None,
                        'Workers does not expose NameType; qualify GLOBAL-name scope '
                        'through independently reviewed evidence before administrator assignment')
                start = date.fromisoformat(name['EffectiveStartDate'])
                end = date.fromisoformat(name['EffectiveEndDate'])
                if (name.get('NameType') == 'GLOBAL' and name.get('DisplayName') == display_name
                        and start <= date.fromisoformat(effective_date) <= end):
                    rows.append({'PersonId': pid, 'PersonNumber': worker.get('PersonNumber'),
                                 **{key: name[key] for key in ('DisplayName', 'NameType',
                                    'EffectiveStartDate', 'EffectiveEndDate')}})
        if not page['hasMore']:
            break
        require(bool(items), 'Empty nonterminal worker page')
        offset += len(items)
    else:
        raise ValueError('Worker pagination exceeded its bound; capture incomplete')
    evidence = {'environment': environment, 'baseUrl': base_url.rstrip('/'),
                'capturedAt': datetime.now(timezone.utc).isoformat(),
                'effectiveDate': effective_date, 'coverageEvidence': scope_evidence,
                'resource': WORKERS, 'query': request['params']['q'],
                'approvedPersonNumber': person_number,
                'status': 'succeeded', 'complete': True, 'rows': rows}
    validate_administrator(evidence, environment, display_name, person_number,
                           effective_date=effective_date)
    return evidence


def collect_administrator_core(props, access_token, **selection):
    """Use only after fresh core OAuth and workflow preflight; never reads a cache."""
    require(nonblank(access_token), 'Active core session token required')
    require(selection.get('environment') == props.get('environment'), 'Selected profile mismatch')
    base_url = props.get('restBaseUrl')
    require(nonblank(base_url), 'Selected environment origin required')
    frozen = dict(props)
    repo = Path(__file__).resolve().parents[6]
    scripts = repo / 'core/fusion-api/rest-api-client/scripts'
    client_path = scripts / 'rest_client_common.py'
    require(client_path.is_file() and client_path.resolve() == client_path,
            'Install the REST client at its trusted repository path')
    loaded = sys.modules.get('rest_client_common')
    require(loaded is None or Path(getattr(loaded, '__file__', '')).absolute() == client_path,
            'Loaded REST client does not match the selected repository')
    sys.path.insert(0, str(scripts))
    from rest_client_common import build_url, request_bytes
    def get_json(path, params, headers):
        require(props == frozen, 'Selected profile changed during lookup')
        url = build_url(frozen, path, {k: str(v) for k, v in params.items()})
        raw, _, status = request_bytes(frozen, url, method='GET', access_token=access_token,
                                      headers=headers, json_body=None, timeout=30)
        require(200 <= status < 300, 'Reference service request failed')
        require(len(raw) <= 5_000_000, 'Reference service response exceeds capture limit')
        return json.loads(raw)
    return collect_administrator(get_json, base_url=base_url, **selection)


def validate_administrator(evidence, environment, display_name, person_number=None, **context):
    try:
        return _validate_administrator(evidence, environment, display_name, person_number, **context)
    except (KeyError, TypeError) as exc:
        raise ValueError('Malformed administrator capture') from exc


def _validate_administrator(evidence, environment, display_name, person_number=None,
                           *, effective_date=None, base_url=None, now=None):
    now = now or datetime.now(timezone.utc)
    require(isinstance(evidence, dict), 'Administrator capture required')
    require(evidence.get('environment') == environment and evidence.get('resource') == WORKERS
            and evidence.get('status') == 'succeeded' and evidence.get('complete') is True,
            'Administrator capture target/status mismatch')
    require(nonblank(evidence.get('coverageEvidence')), 'Importer name-scope coverage is unqualified')
    require(nonblank(evidence.get('baseUrl')) and
            (base_url is None or evidence['baseUrl'] == base_url.rstrip('/')),
            'Administrator capture origin mismatch')
    captured = datetime.fromisoformat(evidence['capturedAt'])
    require(captured.tzinfo is not None and 0 <= (now-captured).total_seconds() <= 3600,
            'Administrator capture is stale or future-dated')
    evaluated = effective_date or evidence.get('effectiveDate')
    require(evaluated == evidence.get('effectiveDate'), 'Import server evaluation date changed')
    day = date.fromisoformat(evaluated)
    require(evidence.get('query') == administrator_request(display_name, evaluated)['params']['q'],
            'Administrator query/name mismatch')
    rows = evidence.get('rows')
    require(isinstance(rows, list) and len(rows) == 1, 'Administrator must match exactly one GLOBAL name row')
    row = rows[0]
    require(isinstance(row, dict) and row.get('DisplayName') == display_name
            and row.get('NameType') == 'GLOBAL'
            and type(row.get('PersonId')) is int and row['PersonId'] > 0
            and nonblank(row.get('PersonNumber'))
            and date.fromisoformat(row['EffectiveStartDate']) <= day <= date.fromisoformat(row['EffectiveEndDate']),
            'Administrator identity/name is invalid or ineffective')
    require(person_number is None or row['PersonNumber'] == person_number,
            'Display name belongs to a different approved person')
    require(nonblank(evidence.get('approvedPersonNumber'))
            and row['PersonNumber'] == evidence['approvedPersonNumber'],
            'Approved person number differs from resolved identity')
    return {'CardAdminName': display_name, 'verifiedPersonNumber': row['PersonNumber']}


def mapping_adapter():
    path = Path(__file__).resolve().parents[2] / 'manage-corporate-card-expense-types-mapping/scripts/fsm_task_adapter.py'
    require(path.is_file() and path.resolve() == path,
            'Install the owning mapping skill at its trusted repository path')
    spec = importlib.util.spec_from_file_location('ccp_mapping_lookup_adapter', path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def itemization_choices(baseline, selections, environment):
    """Read exact contextual choices from the owning task's approved export.

    No default choice, source-equivalence claim or import-readiness flag is made.
    """
    adapter = mapping_adapter()
    package = adapter._read_package(Path(baseline), adapter._load_contract(adapter._default_contract_path()))
    require(package.metadata.get('ProcessEnv') == environment
            and package.metadata.get('ProcessStatus') == 'COMPLETED', 'Mapping export target/status mismatch')
    require(bool(selections), 'Select at least one BU/template')
    results, seen = [], set()
    for selection in selections:
        bu, template = selection['businessUnitName'], selection['templateName']
        require(nonblank(bu) and nonblank(template) and (bu, template) not in seen,
                'Invalid or duplicate template selection')
        seen.add((bu, template))
        parents = [r for r in package.rows['EXM_EXPENSE_TEMPLATE'] if r['BuName'] == bu and r['Name'] == template]
        require(len(parents) == 1, 'Selected template is missing or ambiguous in its BU')
        def in_template(r):
            return r.get('EXM_EXPENSE_TEMPLATE.BuName') == bu and r.get('EXM_EXPENSE_TEMPLATE.Name') == template
        types = [r for r in package.rows['EXM_EXPENSE_TYPE'] if in_template(r)]
        names = [r['Name'] for r in types]
        require(len(names) == len(set(names)), 'Ambiguous template expense types')
        defaults = {name: [name] for name in names}
        for link in package.rows['EXM_EXPENSE_TYPE_ITEMIZATION']:
            if (in_template(link) and link.get('BuName') == bu
                    and link.get('ExpTemplateName') == template):
                parent, child = link.get('EXM_EXPENSE_TYPE.Name'), link.get('Name')
                require(parent in defaults and child in names, 'Unresolved itemization association')
                if child not in defaults[parent]: defaults[parent].append(child)
        results.append({'businessUnitName': bu, 'templateName': template,
                        'mappingEnabled': parents[0].get('EnableCcMappingFlag') == 'Y',
                        'expenseTypes': names, 'permittedDefaultChoices': defaults,
                        'existingMappings': [r for r in package.rows['EXM_CARD_EXP_TYPE_MAP'] if in_template(r)],
                        'requiredSelection': ['CardExpenseTypeCode', 'Name', 'Name1'],
                        'owningTask': MAPPING_TASK})
    return {'environment': environment, 'baselineSha256': package.archive_sha256,
            'templates': results, 'referenceDiscoveryOnly': True, 'importReady': False}


def verify_itemization(baseline, references, templates, mappings, environment, now=None):
    """Resolve a required source flag only from already-persisted target mappings."""
    result = itemization_choices(baseline, templates, environment)
    now = now or datetime.now(timezone.utc)
    require(isinstance(references, dict) and references.get('environment') == environment
            and references.get('task_code') == MAPPING_TASK
            and references.get('baseline_sha256') == result['baselineSha256']
            and references.get('baseline_complete') is True
            and nonblank(references.get('baseline_source_ref')), 'Unqualified mapping export provenance')
    captured = datetime.fromisoformat(references['captured_at'])
    require(captured.tzinfo is not None and 0 <= (now-captured).total_seconds() <= 3600,
            'Mapping read-back is stale or future-dated')
    codes = references.get('card_codes', {})
    require(isinstance(codes, dict) and codes.get('lookup_type') == 'EXM_CARD_EXPENSE_TYPE'
            and codes.get('status') == 'succeeded' and codes.get('complete') is True
            and nonblank(codes.get('source_ref')) and isinstance(codes.get('rows'), list),
            'Current card expense-type lookup evidence required')
    require(isinstance(mappings, list) and mappings, 'Approved itemization mappings required')
    contexts = {(t['businessUnitName'], t['templateName']): t for t in result['templates']}
    seen, covered = set(), set()
    for mapping in mappings:
        require(isinstance(mapping, dict) and set(mapping) == {
            'businessUnitName', 'templateName', 'CardExpenseTypeCode', 'Name', 'Name1'}
            and all(nonblank(v) for v in mapping.values()), 'Invalid approved itemization mapping')
        context = (mapping['businessUnitName'], mapping['templateName'])
        key = (*context, mapping['CardExpenseTypeCode'])
        require(context in contexts and key not in seen, 'Foreign or duplicate itemization mapping scope')
        seen.add(key); covered.add(context)
        template = contexts[context]
        code_rows = [r for r in codes['rows'] if isinstance(r, dict)
                     and r.get('LookupCode') == mapping['CardExpenseTypeCode']]
        require(len(code_rows) == 1 and code_rows[0].get('EnabledFlag') == 'Y',
                'Card expense-type code is not uniquely enabled')
        require(template['mappingEnabled'], 'Template corporate card mapping is disabled')
        require(mapping['Name1'] in template['permittedDefaultChoices'].get(mapping['Name'], []),
                'Default is not an allowed contextual itemization type')
        matches = [r for r in template['existingMappings']
                   if r.get('CardExpenseTypeCode') == mapping['CardExpenseTypeCode']]
        require(len(matches) == 1 and matches[0].get('AutomaticItemizationFlag') == 'Y'
                and all(matches[0].get(k) == mapping[k] for k in ('Name', 'Name1')),
                'Requested automatic itemization is not persisted exactly')
    require(covered == set(contexts), 'Every selected template needs an approved verified mapping')
    return {'status': 'persisted_settings_verified', 'taskCode': MAPPING_TASK,
            'baselineSha256': result['baselineSha256'], 'mappingCount': len(seen),
            'importAuthorized': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--administrator-name')
    mode.add_argument('--mapping-baseline', type=Path)
    parser.add_argument('--effective-date')
    parser.add_argument('--environment')
    parser.add_argument('--selections', type=Path, help='JSON list of reviewed BU/template selections')
    parser.add_argument('--dry-run', action='store_true', required=True)
    args = parser.parse_args()
    try:
        if args.administrator_name:
            require(nonblank(args.effective_date), 'Fusion server date required')
            result = administrator_request(args.administrator_name, args.effective_date)
        else:
            require(args.selections is not None and nonblank(args.environment), 'Selections and environment required')
            result = itemization_choices(args.mapping_baseline,
                                         json.loads(args.selections.read_text()), args.environment)
        print(json.dumps(result, indent=2))
        return 0
    except (ValueError, KeyError, TypeError, OSError):
        print(json.dumps({'status': 'blocked', 'failureClass': 'input_validation'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
