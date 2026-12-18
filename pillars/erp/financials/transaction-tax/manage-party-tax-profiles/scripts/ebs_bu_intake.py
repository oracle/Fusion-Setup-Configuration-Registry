#!/usr/bin/env python3
"""Stage EBS BU tax-profile data without losing unsupported business settings.

Offline only. A READY result is input to the task adapter, never upload approval.
"""
import argparse
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

TASK = 'ORA_ZX_MANAGE_PARTY_TAX_PROFILES'
ENTITY = 'ZX_BUSINESS_UNIT_TAX_PROFILE'
MEMBER = ENTITY + '.csv'
EXCLUDED = {
    'PARTY_ID': 'EBS owning-party ID; resolve target BU identity instead',
    'PARTY_TAX_PROFILE_ID': 'EBS profile primary key',
    'OBJECT_VERSION_NUMBER': 'source version; target framework managed',
    'CREATED_BY': 'source audit', 'CREATION_DATE': 'source audit',
    'LAST_UPDATED_BY': 'source audit', 'LAST_UPDATE_DATE': 'source audit',
    'LAST_UPDATE_LOGIN': 'source audit', 'REQUEST_ID': 'source processing ID',
    'PROGRAM_APPLICATION_ID': 'source program ID; target name needs resolution',
    'PROGRAM_ID': 'source program ID; target name needs resolution',
    'PROGRAM_LOGIN_ID': 'source processing ID',
    'MERGED_TO_PTP_ID': 'source merge reference; create-only lifecycle forbids merging',
}



def task_adapter():
    script_dir = str(Path(__file__).resolve().parent)
    if script_dir not in sys.path:
        sys.path.insert(0, script_dir)
    import fsm_task_adapter
    if Path(fsm_task_adapter.__file__).resolve() != Path(script_dir) / 'fsm_task_adapter.py':
        raise ValueError('Task adapter must originate in this skill scripts directory')
    return fsm_task_adapter


def load_contract(path):
    return task_adapter()._load_contract(Path(path))


def normalized(value):
    return re.sub(r'[^a-z0-9]', '', value.casefold())


def target_enterprise(record):
    """Normalize enterprise aliases only within verified target identity mappings."""
    values = set()
    for key, value in record.items():
        if normalized(key) not in {'enterpriseid', 'businessgroupid'} or value is None or value == '':
            continue
        if isinstance(value, bool) or not isinstance(value, (str, int)):
            raise ValueError('Target enterprise alias requires exact text or integer identity')
        if str(value).strip():
            values.add(str(value).strip())
    if len(values) > 1:
        raise ValueError('Conflicting target EnterpriseId/business_group_id aliases')
    return next(iter(values), '')


def source_rows(path, raw=None):
    with io.StringIO((task_adapter()._read_bytes(path) if raw is None else raw).decode('utf-8-sig'), newline='') as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or len(set(reader.fieldnames)) != len(reader.fieldnames):
            raise ValueError('Missing or duplicate source headers')
        rows = list(reader)
        if not rows or any(None in row or None in row.values() for row in rows):
            raise ValueError('Empty source or malformed row width')
        return rows


def template_headers(path):
    adapter = task_adapter()
    with zipfile.ZipFile(io.BytesIO(adapter._read_bytes(path))) as package:
        adapter._safe_zip_infos(package, allow_directories=True)
        metadata = ET.fromstring(package.read('ASM_SETUP_CSV_METADATA.xml'))
        if metadata.findtext('.//ObjectShortName') != TASK:
            raise ValueError('Template belongs to a different FSM task')
        headers = next(csv.reader(io.StringIO(package.read(MEMBER).decode('utf-8-sig'))))
        if len(headers) != len(set(headers)):
            raise ValueError('Duplicate template headers')
        return headers


def validate_value(field, value, entity):
    """Check input codes independently of create support or native acceptance."""
    domain = entity.get('valueContracts', {}).get(field, {})
    allowed = [entry['code'] for entry in domain.get('allowedValues', [])]
    if allowed:
        if domain.get('extensible') is not False:
            return {'status': 'deferred', 'rule': 'task-value-contract'}, None
        rule = 'reviewed-value-domain'
        message = field + ' is outside its reviewed value domain'
    elif field.endswith('Flag'):
        allowed, rule = ['Y', 'N'], 'bu-flag-input-code'
        message = field + ' must be Y or N'
    else:
        return {'status': 'deferred', 'rule': 'task-validation'}, None
    valid = value in allowed
    return {'status': 'valid' if valid else 'invalid', 'rule': rule,
            'allowedValues': allowed}, None if valid else message


def stage(rows, headers, entity, target_map, org_rows=(), enterprise_map=None):
    """Retain business values and classify each cell against the create contract."""
    if not isinstance(target_map, dict) or (enterprise_map is not None and not isinstance(enterprise_map, dict)):
        raise ValueError('Target and enterprise mappings must be JSON objects')
    aliases = {}
    for header in headers:
        aliases.setdefault(normalized(header), []).append(header)
    findings, staged = [], []
    awaiting_names = False
    for number, row in enumerate(rows, 2):
        issues, mappings, values = [], [], {}
        source_id = row.get('PARTY_ID', '').strip()
        if row.get('PARTY_TYPE_CODE', '').strip() != 'OU':
            issues.append('Only EBS operating-unit (OU) rows are accepted')
        organizations = [r for r in org_rows if r.get('ORGANIZATION_ID', '').strip() == source_id]
        groups = {str(value).strip() for record in [row, *organizations]
                  for key, value in record.items()
                  if normalized(key) == 'businessgroupid' and str(value).strip()}
        group_id = next(iter(groups)) if len(groups) == 1 else ''
        if len(groups) > 1:
            issues.append('Conflicting EBS BusinessGroupId values; resolve the source identity')
        enterprise_mapping = None
        names = {r.get('NAME', '').strip() for r in org_rows
                 if r.get('ORGANIZATION_ID', '').strip() == source_id and r.get('NAME', '').strip()}
        name = row.get('NAME', '').strip() or row.get('BU_NAME', '').strip()
        if not name and len(names) == 1:
            name = next(iter(names))
        if not name and len(names) > 1:
            issues.append('Ambiguous EBS organization name; user selection required')
        missing_name = not name
        if missing_name:
            awaiting_names = True
            issues.append('Ask the user for the source BU name or a supplemental named organization extract; a target ID crosswalk does not replace source business identity intake')
        # Target map is explicit reviewed identity evidence, not EBS ID equality.
        targets = target_map.get(source_id, [])
        if not isinstance(targets, list) or len(targets) != 1:
            issues.append('Supply exactly one verified target BU mapping for this EBS PARTY_ID')
        else:
            target = targets[0]
            if not isinstance(target, dict):
                raise ValueError('Target BU mapping entries must be JSON objects')
            target = dict(target)
            try:
                target['EnterpriseId'] = target_enterprise(target)
            except ValueError as exc:
                issues.append(str(exc))
                target['EnterpriseId'] = ''
            crosswalk = enterprise_map.get(group_id, []) if enterprise_map is not None and group_id else []
            if enterprise_map is not None and not group_id:
                issues.append('Enterprise crosswalk requires one source BusinessGroupId')
            elif enterprise_map is not None:
                if not isinstance(crosswalk, list) or len(crosswalk) != 1:
                    issues.append('BusinessGroupId ' + group_id + ' requires exactly one Fusion enterprise match')
                else:
                    match = crosswalk[0]
                    try:
                        enterprise_id = target_enterprise(match) if isinstance(match, dict) else None
                    except ValueError as exc:
                        issues.append(str(exc))
                        enterprise_id = None
                    if not isinstance(enterprise_id, str) or not enterprise_id.strip() or not match.get('evidence'):
                        issues.append('Enterprise mapping requires EnterpriseId and target verification evidence')
                    elif target.get('EnterpriseId') and str(target['EnterpriseId']).strip() != enterprise_id.strip():
                        issues.append('Enterprise mapping conflicts with the verified target BU enterprise')
                    else:
                        target['EnterpriseId'] = enterprise_id.strip()
                        enterprise_mapping = {'sourceBusinessGroupId': group_id,
                                              'targetEnterpriseId': enterprise_id.strip(),
                                              'evidence': match['evidence'], 'method': 'enterprise-crosswalk'}
            elif group_id and isinstance(target.get('EnterpriseId'), str) and target['EnterpriseId'].strip() and target.get('evidence'):
                enterprise_mapping = {'sourceBusinessGroupId': group_id,
                                      'targetEnterpriseId': target['EnterpriseId'].strip(),
                                      'evidence': target['evidence'], 'method': 'verified-target-bu-identity'}
            for field in ('BuName', 'EnterpriseId'):
                if not isinstance(target.get(field), str) or not target[field].strip():
                    issues.append('Target mapping requires ' + field)
                else:
                    values[field] = target[field].strip()
            if not target.get('evidence'):
                issues.append('Target mapping requires current target identity evidence')
        for source, value in row.items():
            if normalized(source) == 'taxgrossnetflag':
                mappings.append({'source': source, 'value': value, 'status': 'excluded-user-policy',
                                 'reason': 'USER-BU-LE-IGNORE-GROSS-20261115; later-added BU/LE flag ignored'})
                continue
            if normalized(source) == 'businessgroupid':
                mappings.append({'source': source, 'value': value, 'target': 'EnterpriseId',
                                 'status': 'enterprise-identity-crosswalk', 'mapping': enterprise_mapping})
                continue
            if source in ('NAME', 'BU_NAME'):
                mappings.append({'source': source, 'value': value, 'status': 'identity-evidence'})
                continue
            if source in EXCLUDED:
                mappings.append({'source': source, 'value': value, 'status': 'excluded-system-reference',
                                 'reason': EXCLUDED[source]})
                # Nonempty program or merge references cannot be silently dropped.
                if value and source in ('PROGRAM_APPLICATION_ID', 'PROGRAM_ID', 'MERGED_TO_PTP_ID'):
                    issues.append(source + ' needs reference/lifecycle review')
                continue
            matches = aliases.get(normalized(source), [])
            if len(matches) != 1:
                mappings.append({'source': source, 'value': value, 'status': 'unmapped' if value else 'blank'})
                if value:
                    issues.append('No unique FSM mapping for ' + source)
                continue
            field = matches[0]
            item = {'source': source, 'target': field, 'value': value}
            if value == '':
                item['status'] = 'omitted-blank'
            elif field == 'PartyTypeCode':
                # Preserve the source discriminator: an empty CSV value suppresses
                # the entity default and fails Fusion import validation.
                values[field] = value
                item['status'] = 'mapped-fixed-party-type' if value == 'OU' else 'invalid'
                item['sourceIds'] = entity.get('createFields', {}).get(field, {}).get('sourceIds', [])
            else:
                # Preserve N and other explicit values. Do not replace EBS settings with defaults.
                values[field] = value
                item['valueValidation'], value_error = validate_value(field, value, entity)
                if value_error:
                    issues.append(value_error)
                evidence = entity.get('createFields', {}).get(field)
                if field in entity.get('readOnlyCreateFields', {}):
                    item['status'] = 'read-only-source-setting'
                    item['createSupport'] = 'read-only'
                    item['sourceIds'] = entity['readOnlyCreateFields'][field]['sourceIds']
                    item['derivedDefault'] = entity['readOnlyCreateFields'][field].get('derivedDefault')
                    item['defaultPersistenceVerified'] = False
                    issues.append(field + ' is read-only in the BU service; source value retained for comparison')
                elif not evidence or not evidence.get('sourceIds'):
                    item['status'] = 'support-review-required'
                    item['createSupport'] = 'unverified'
                    issues.append('Verify create support for ' + field + '; source value retained')
                else:
                    item['status'] = 'mapped'
                    item['createSupport'] = 'supported'
                    item['sourceIds'] = evidence['sourceIds']
                if value_error:
                    item['status'] = 'invalid'
            mappings.append(item)
        staged.append({'row': number, 'status': 'AWAITING_INPUT' if missing_name else 'BLOCKED' if issues else 'READY_FOR_TASK_VALIDATION', 'sourcePartyId': source_id, 'sourceBuName': name,
                       'sourceBusinessGroupId': group_id, 'enterpriseMapping': enterprise_mapping,
                       'targetKey': {'BuName': values.get('BuName', '')}, 'values': values,
                       'issues': issues, 'fieldMappings': mappings})
        findings.extend({'row': number, 'message': issue} for issue in issues)
    keys = [(r['values'].get('BuName'), r['values'].get('EnterpriseId')) for r in staged]
    if len(keys) != len(set(keys)):
        findings.append({'message': 'Multiple source rows resolve to the same target identity; resolve before creation'})
    enterprise_targets = {}
    for record in staged:
        mapping = record['enterpriseMapping']
        if mapping:
            enterprise_targets.setdefault(mapping['sourceBusinessGroupId'], set()).add(mapping['targetEnterpriseId'])
    if any(len(targets) > 1 for targets in enterprise_targets.values()):
        findings.append({'message': 'One EBS BusinessGroupId maps to multiple Fusion enterprises; user resolution required'})
    result = {'status': 'AWAITING_INPUT' if awaiting_names else 'BLOCKED' if findings else 'READY_FOR_TASK_VALIDATION',
              'taskCode': TASK, 'entity': ENTITY, 'rows': staged, 'issues': findings,
              'noImportSubmitted': True}
    if not findings:
        result['design'] = {'operations': [
            {'id': f"CREATE-BU-{i}", 'action': 'create', 'entity': ENTITY,
             'targetKey': r['targetKey'],
             'values': {k: v for k, v in r['values'].items() if k != 'BuName'},
             'preserveOtherValues': True, 'preserveUnspecifiedRows': True}
            for i, r in enumerate(staged, 1)]}
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True)
    parser.add_argument('--template', type=Path, required=True)
    parser.add_argument('--target-map', type=Path, required=True)
    parser.add_argument('--org-map', type=Path)
    parser.add_argument('--enterprise-map', type=Path,
                        help='Reviewed EBS BusinessGroupId -> list of Fusion EnterpriseId/evidence matches')
    parser.add_argument('--contract', type=Path,
                        default=Path(__file__).resolve().parents[1] / 'e2e-adapter.json')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--workspace-root', type=Path, help='Constrain generated files to the selected project workspace.')
    args = parser.parse_args()
    workspace_root = vars(args).pop('workspace_root')
    with task_adapter().output_boundary(workspace_root):
        return execute_command(args)


def execute_command(args):
    try:
        adapter = task_adapter()
        adapter._validate_new_outputs([args.output], [p for p in (args.source, args.template, args.target_map,
                                      args.org_map, args.enterprise_map, args.contract) if p is not None])
        contract = load_contract(args.contract)
        entity = next(e for e in contract['package']['entities'] if e['name'] == ENTITY)
        source_raw = adapter._read_bytes(args.source)
        result = stage(source_rows(args.source, source_raw), template_headers(args.template), entity,
                       adapter._read_json(args.target_map),
                       source_rows(args.org_map) if args.org_map else (),
                       adapter._read_json(args.enterprise_map) if args.enterprise_map else None)
        result['sourceSha256'] = hashlib.sha256(source_raw).hexdigest()
        adapter._write_json(args.output, result)
        print(json.dumps({'status': result['status'], 'rows': len(result['rows']),
                          'issues': len(result['issues']), 'output': str(args.output)}))
        return 2 if result['issues'] else 0
    except (ValueError, TypeError, OSError, KeyError, StopIteration, zipfile.BadZipFile, ET.ParseError) as error:
        print(str(error), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
