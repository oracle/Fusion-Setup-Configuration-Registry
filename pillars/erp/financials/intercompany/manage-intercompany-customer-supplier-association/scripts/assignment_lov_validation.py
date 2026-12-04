"""Compare Core-captured native CSV with confirmed, fully paged assignment reads.

This module performs no source-file reads, network requests, persistence, imports
or approval handling. Its result covers assignment identity/values only.
"""
from __future__ import annotations

import argparse
import csv
import io
import json
import re
import sys


HEADERS = (
    'SupplierNumber', 'LegalEntityIdentifier', 'AccountNumber', 'AccountName',
    'AttributeCategory', *(f'Attribute{i}' for i in range(1, 21)), 'CreatedBy',
    'CreationDate', 'LastUpdatedBy', 'LastUpdateDate', 'LastUpdateLogin',
    'PartyName', 'SupplierName', 'IntercoOrgName',
)
ID_FIELDS = frozenset(('CustomerSupplierMapId', 'LegalEntityId', 'IntercompanyOrgId',
                       'CustomerAccountId', 'SupplierId'))
FIELDS = (
    'CustomerSupplierMapId', 'LegalEntityId', 'LegalEntityName',
    'IntercompanyOrgId', 'IntercompanyOrgName', 'CustomerAccountId',
    'CustomerAccountNumber', 'CustomerName', 'CustomerPartyName',
    'SupplierId', 'SupplierNumber', 'SupplierName',
)
TEXT_COMPARISONS = (
    ('AccountNumber', 'CustomerAccountNumber'), ('AccountName', 'CustomerName'),
    ('PartyName', 'CustomerPartyName'), ('SupplierNumber', 'SupplierNumber'),
    ('SupplierName', 'SupplierName'), ('IntercoOrgName', 'IntercompanyOrgName'),
)
MAX_INPUT = 16 * 1024 * 1024
MAX_JSON_LINE = 4 * 1024 * 1024


def _identifier(value, *, nullable=False):
    if nullable and value in (None, '') and type(value) is not bool:
        return ''
    if type(value) is int and value > 0:
        return str(value)
    if type(value) is str and re.fullmatch(r'[1-9][0-9]*', value):
        return value
    raise ValueError('INVALID_EXACT_ID')


def _text(value):
    if value is None:
        return ''
    if type(value) is str:
        return value
    raise ValueError('INVALID_TEXT_TYPE')


def validate_assignments(csv_text, describe, assignment_pages,
                         legal_entities, organizations):
    """Return sanitized findings for supplied in-memory evidence only.

    ``describe`` is Core's specific-resource Describe JSON. Reference lists
    contain exact records or ``{'status': 'resolved', 'record': {...}}`` receipts.
    The caller remains responsible for target/date/provenance binding and all
    master/site eligibility and native import validation.
    """
    findings = []
    counts = {'source_rows': 0, 'target_rows_observed': 0, 'matched_rows': 0,
              'customer_rows': 0, 'supplier_rows': 0, 'organization_scoped_rows': 0}

    def issue(code, row=None, field=None):
        finding = {'code': code}
        if row is not None:
            finding['source_row'] = row
        if field is not None:
            finding['field'] = field
        if finding not in findings:
            findings.append(finding)

    def finish():
        return {'comparison_status': 'blocked' if findings else 'passed',
                'validation_scope': 'assignment_identity_and_values', **counts,
                'findings': findings, 'import_status': 'not_evaluated',
                'master_site_eligibility': 'not_evaluated',
                'exclusions': ['master_and_site_eligibility', 'legal_entity_effective_dates',
                               'DFF_and_audit_values', 'native_import_execution']}

    if type(csv_text) is not str or len(csv_text) > MAX_INPUT:
        issue('SOURCE_TEXT_INVALID')
        return finish()
    try:
        reader = csv.reader(io.StringIO(csv_text, newline=''), strict=True)
        if tuple(next(reader)) != HEADERS:
            issue('SOURCE_HEADERS_MISMATCH')
            return finish()
        source = []
        for number, values in enumerate(reader, 1):
            if not values:
                continue
            counts['source_rows'] += 1
            if len(values) != len(HEADERS):
                issue('SOURCE_ROW_WIDTH', number)
                continue
            source.append((number, dict(zip(HEADERS, values))))
        if not source:
            issue('SOURCE_ROWS_MISSING')
    except (csv.Error, StopIteration):
        issue('SOURCE_CSV_INVALID')
    if findings:
        return finish()

    try:
        resource = describe['Resources']['intercompanyCustomerSuppliersLOV']
        attributes = resource['attributes']
        if type(attributes) is not list:
            raise ValueError()
        for field in FIELDS:
            matches = [a for a in attributes if type(a) is dict and a.get('name') == field]
            allowed = {'string', 'integer'} if field in ID_FIELDS else {'string'}
            if len(matches) != 1 or matches[0].get('type') not in allowed or \
                    matches[0].get('queryable') is not True:
                issue('METADATA_ATTRIBUTE_MISMATCH', field=field)
        for kind in ('collection', 'item'):
            actions = resource[kind]['actions']
            if type(actions) is not list or not actions or any(
                    type(a) is not dict or a.get('method') != 'GET' for a in actions):
                issue('METADATA_GET_CONTRACT_MISMATCH')
    except (KeyError, TypeError, ValueError):
        issue('METADATA_RESOURCE_INVALID')
    if findings:
        return finish()

    target, offset, complete = [], 0, False
    if type(assignment_pages) is not list or not assignment_pages:
        issue('ASSIGNMENT_PAGES_MISSING')
        return finish()
    for page in assignment_pages:
        if complete:
            issue('ASSIGNMENT_PAGES_AFTER_COMPLETE')
            break
        if type(page) is not dict or type(page.get('items')) is not list or \
                type(page.get('count')) is not int or type(page.get('offset')) is not int or \
                type(page.get('hasMore')) is not bool:
            issue('ASSIGNMENT_PAGING_INVALID')
            break
        if page['offset'] != offset or page['count'] != len(page['items']) or page['count'] < 0:
            issue('ASSIGNMENT_PAGING_INVALID')
            break
        if 'limit' in page and (type(page['limit']) is not int or page['limit'] <= 0 or
                                page['count'] > page['limit']):
            issue('ASSIGNMENT_PAGING_INVALID')
            break
        target.extend(page['items'])
        offset += page['count']
        complete = not page['hasMore']
        if not complete and page['count'] == 0:
            issue('ASSIGNMENT_PAGING_NONADVANCING')
            break
    counts['target_rows_observed'] = len(target)
    if not complete:
        issue('ASSIGNMENT_PAGES_INCOMPLETE')
    if findings:
        return finish()

    def reference_map(receipts, kind):
        result, seen_ids = {}, set()
        if type(receipts) is not list:
            issue(kind + '_RECEIPTS_INVALID')
            return result
        for receipt in receipts:
            if type(receipt) is not dict:
                issue(kind + '_RECEIPT_INVALID')
                continue
            if 'record' in receipt:
                if receipt.get('status') != 'resolved':
                    issue(kind + '_RECEIPT_UNRESOLVED')
                    continue
                record = receipt['record']
            else:
                record = receipt
            try:
                if kind == 'LEGAL_ENTITY':
                    key = _text(record['LegalEntityIdentifier'])
                    identity = _identifier(record['LegalEntityId'])
                    name = _text(record['Name'])
                else:
                    key = _text(record['IntercoOrgName'])
                    identity = _identifier(record['IntercoOrgId'])
                    name = _text(record['Name'])
                    if not _text(record['LegalEntityIdentifier']) or record['EnabledFlag'] is not True:
                        raise ValueError()
                if not key or not name:
                    raise ValueError()
                if key in result or identity in seen_ids:
                    issue(kind + '_RECEIPT_DUPLICATE')
                result[key] = record
                seen_ids.add(identity)
            except (KeyError, TypeError, ValueError):
                issue(kind + '_RECEIPT_INVALID')
        return result

    legal = reference_map(legal_entities, 'LEGAL_ENTITY')
    orgs = reference_map(organizations, 'ORGANIZATION')
    targets, map_ids = {}, set()
    for record in target:
        if type(record) is not dict:
            issue('TARGET_RECORD_INVALID')
            continue
        missing = [field for field in FIELDS if field not in record]
        for field in missing:
            issue('TARGET_FIELD_MISSING', field=field)
        if missing:
            continue
        normalized = {}
        for field in FIELDS:
            try:
                normalized[field] = _identifier(record[field], nullable=field not in (
                    'CustomerSupplierMapId', 'LegalEntityId')) if field in ID_FIELDS else _text(record[field])
            except ValueError:
                issue('TARGET_ID_INVALID' if field in ID_FIELDS else 'TARGET_TEXT_INVALID', field=field)
        if len(normalized) != len(FIELDS):
            continue
        map_id = normalized['CustomerSupplierMapId']
        key = (normalized['LegalEntityId'], normalized['IntercompanyOrgId'])
        if map_id in map_ids:
            issue('TARGET_MAP_ID_DUPLICATE')
        if key in targets:
            issue('TARGET_SCOPE_AMBIGUOUS')
        map_ids.add(map_id)
        targets[key] = normalized
    if findings:
        return finish()

    seen_scopes = set()
    for number, row in source:
        before = len(findings)
        if not row['SupplierNumber'] and not row['AccountNumber']:
            issue('SOURCE_PARTY_REQUIRED', number)
        if not row['AccountNumber'] and (row['AccountName'] or row['PartyName']):
            issue('SOURCE_CUSTOMER_NUMBER_REQUIRED', number, 'AccountNumber')
        if not row['SupplierNumber'] and row['SupplierName']:
            issue('SOURCE_SUPPLIER_NUMBER_REQUIRED', number, 'SupplierNumber')
        counts['customer_rows'] += bool(row['AccountNumber'])
        counts['supplier_rows'] += bool(row['SupplierNumber'])
        le = legal.get(row['LegalEntityIdentifier'])
        if le is None:
            issue('LEGAL_ENTITY_UNRESOLVED', number, 'LegalEntityIdentifier')
            continue
        org_id = ''
        if row['IntercoOrgName']:
            counts['organization_scoped_rows'] += 1
            org = orgs.get(row['IntercoOrgName'])
            if org is None:
                issue('ORGANIZATION_UNRESOLVED', number, 'IntercoOrgName')
                continue
            if org['LegalEntityIdentifier'] != row['LegalEntityIdentifier'] or org['Name'] != le['Name']:
                issue('ORGANIZATION_LE_LINK_MISMATCH', number, 'IntercoOrgName')
            org_id = _identifier(org['IntercoOrgId'])
        key = (_identifier(le['LegalEntityId']), org_id)
        if key in seen_scopes:
            issue('SOURCE_SCOPE_DUPLICATE', number)
        seen_scopes.add(key)
        record = targets.get(key)
        if record is None:
            issue('ASSIGNMENT_NOT_VISIBLE', number)
            continue
        if record['LegalEntityName'] != le['Name']:
            issue('ASSIGNMENT_VALUE_MISMATCH', number, 'LegalEntityName')
        for source_field, target_field in TEXT_COMPARISONS:
            if row[source_field] != record[target_field]:
                issue('ASSIGNMENT_VALUE_MISMATCH', number, source_field)
        for source_field, target_field in (('AccountNumber', 'CustomerAccountId'),
                                            ('SupplierNumber', 'SupplierId')):
            if bool(row[source_field]) != bool(record[target_field]):
                issue('ASSIGNMENT_PARTY_ID_PRESENCE_MISMATCH', number, target_field)
        if len(findings) == before:
            counts['matched_rows'] += 1
    return finish()


def main(argv=None):
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog=f'Read one newline-terminated JSON object from stdin (maximum {MAX_JSON_LINE:,} decoded characters, including the newline). '
               'Pretty-printed multiline JSON and source-file arguments are not supported.',
    )
    parser.parse_args(argv)
    try:
        raw = sys.stdin.readline(MAX_JSON_LINE + 1)
        if len(raw) > MAX_JSON_LINE or not raw.endswith('\n'):
            raise ValueError()
        payload = json.loads(raw)
        result = validate_assignments(**payload)
    except (TypeError, ValueError, KeyError, RecursionError):
        result = {'comparison_status': 'blocked', 'validation_scope': 'assignment_identity_and_values',
                  'findings': [{'code': 'STDIN_CONTRACT_INVALID'}],
                  'import_status': 'not_evaluated', 'master_site_eligibility': 'not_evaluated'}
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result['comparison_status'] == 'passed' else 2


if __name__ == '__main__':
    raise SystemExit(main())
