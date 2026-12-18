#!/usr/bin/env python3
"""Inspect fresh FSM CSV headers/relationships without copying configuration rows."""
import sys as _artifact_sys
from pathlib import Path as _ArtifactPath
_artifact_sys.path.insert(0, str(_ArtifactPath(__file__).resolve().parent))
from artifact_publication import publish_json
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

TASK_CODE = 'EXM_MANAGE_EXPENSE_REPORT_TEMPLATES'
META = 'ASM_SETUP_CSV_METADATA.xml'
CHILD_PATHS = {
    'EXM_EXPENSE_TYPE_ITEMIZATION.csv': '/ExpenseTemplateVO/ExpenseTemplateVORow/ExpenseType/ExpenseTypeVORow/ExpenseTypeItemize/ExpenseTypeItemizeVORow',
    'EXM_PROJECT_EXP_TYPE_MAP.csv': '/ExpenseTemplateVO/ExpenseTemplateVORow/ExpenseType/ExpenseTypeVORow/ProjectExpTypeMap/ProjectExpTypeMapVORow',
}
PARENT_HEADERS = ['EXM_EXPENSE_TEMPLATE.BuName', 'EXM_EXPENSE_TEMPLATE.Name',
                  'EXM_EXPENSE_TYPE.BuName', 'EXM_EXPENSE_TYPE.TemplateName', 'EXM_EXPENSE_TYPE.Name']
QUALIFICATION_FIELDS = {
    'EXM_EXPENSE_TEMPLATE.csv': ('EnableCcMappingFlag', 'ExpenseTypeName'),
    'EXM_CARD_EXP_TYPE_MAP.csv': ('CardExpenseTypeCode',),
    'EXM_EXPENSE_TYPE.csv': (
        'EnableProjectsFlag', 'ExpenditureTypeName', 'RcptRequiredProjFlag',
        'TaxClassificationCode', 'TaxProductCategoryCode', 'Segment1', 'LedgerName',
    ),
    'EXM_PROJECT_EXP_TYPE_MAP.csv': ('EffectiveStartDate', 'EffectiveEndDate', 'SysEffectiveDate'),
    'EXM_EXPENSE_TYPE_ITEMIZATION.csv': (),
    'ORA_EXM_POL_EXP_TYPE_MAP.csv': ('EndDate',),
    'ORA_EXM_EXP_TYPE_ENTERT_POL_MAP.csv': ('EndDate',),
}


def inspect_schema(source, *, qualification_environment=None):
    content = source if isinstance(source, bytes) else Path(source).read_bytes()
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or any(Path(n).name != n or '\\' in n for n in names):
            raise ValueError('Duplicate or unsafe archive member names.')
        metadata = z.read(META)
        if b'<!DOCTYPE' in metadata.upper() or b'<!ENTITY' in metadata.upper():
            raise ValueError('XML entity declarations are not accepted.')
        root = ET.fromstring(metadata)
        if root.findtext('.//ObjectShortName') != TASK_CODE:
            raise ValueError('Export metadata does not identify the expense-template task.')
        process = {field: root.findtext(f'.//{field}') for field in
                   ('ProcessId', 'ProcessEnv', 'ProcessType', 'ProcessStatus', 'ProcessStartDate')}
        release = root.findtext('.//ProcessRelease')
        if qualification_environment is not None and (
            not release or not qualification_environment
            or process['ProcessEnv'] != qualification_environment
            or process['ProcessType'] != 'EXPORT' or process['ProcessStatus'] != 'COMPLETED'
        ):
            raise ValueError('Qualification requires a completed export with a release and the selected environment.')
        objects = {}
        for row in root.findall('.//MigrationProcessBusinessObjectCSVMetadataVORow'):
            name = row.findtext('BusinessObjectShortName')
            if name in objects:
                raise ValueError('Duplicate business-object metadata.')
            objects[name] = {'node_path': row.findtext('XmlNodePath'),
                             'attributes': (row.findtext('XmlAttributeList') or '').split(','),
                             'types': (row.findtext('XmlAttributeTypeList') or '').split(',')}
        members = {}
        observations = {}
        row_counts = {}
        for name in names:
            if not name.lower().endswith('.csv'):
                continue
            reader = csv.reader(io.StringIO(z.read(name).decode('utf-8-sig')))
            headers = next(reader, [])
            if not headers or len(headers) != len(set(headers)):
                raise ValueError('Missing or duplicate headers in ' + name)
            obj = objects.get(name[:-4])
            if not obj or len(obj['attributes']) != len(obj['types']):
                raise ValueError('Missing or malformed metadata for ' + name)
            if any(a not in headers for a in obj['attributes']):
                raise ValueError('CSV and metadata disagree for ' + name)
            selected = QUALIFICATION_FIELDS.get(name) if qualification_environment is not None else None
            indexes = {field: headers.index(field) for field in selected or () if field in headers}
            populated = dict.fromkeys(indexes, 0)
            row_count = 0
            for row in reader:
                if len(row) != len(headers):
                    raise ValueError('CSV row width mismatch for ' + name)
                row_count += 1
                for field, index in indexes.items():
                    populated[field] += bool(row[index].strip())
            if selected is not None:
                observations[name] = {
                    'rows': row_count,
                    'populated_rows_by_field': populated,
                    'unobserved_fields': [field for field in selected if field not in indexes],
                }
            if qualification_environment is not None:
                row_counts[name] = row_count
            members[name] = {'headers': headers, **obj}
        for name, node_path in CHILD_PATHS.items():
            if name not in members or members[name]['node_path'] != node_path:
                raise ValueError('Unverified child relationship: ' + name)
            if any(h not in members[name]['headers'] for h in PARENT_HEADERS):
                raise ValueError('Missing child parent-reference headers: ' + name)
    result = {'task_code': TASK_CODE, 'archive_sha256': hashlib.sha256(content).hexdigest(),
            'release': release, 'members': members, 'process': process,
            'limitations': [
                'Itemization Include=No/removal and mapping Effective End Date have no columns in the observed itemization CSV. Do not invent them or assume row omission deletes a mapping.',
                'Project controls, same-BU project-unit additions, and tax fields follow the task contracts. Header availability alone does not qualify a write path.',
                'Created types require an account mapped to Segment1 with the BU primary ledger; the natural-account segment qualifier is not resolved.',
                'Headers and XML paths alone do not establish deletion semantics or reference-code validity.'
            ]}
    if qualification_environment is not None:
        result['qualification'] = {
            'evidence_kind': 'export_only',
            'csv_row_counts': row_counts,
            'header_only': not any(row_counts.values()),
            'observations': observations,
            'unobserved_members': sorted(QUALIFICATION_FIELDS.keys() - observations.keys()),
            'live_import_required': True,
        }
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--export-zip', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--qualification-environment',
                        help='Require a completed export from this environment and include aggregate field counts.')
    args = parser.parse_args()
    result = inspect_schema(args.export_zip, qualification_environment=args.qualification_environment)
    publish_json(args.output, result)
    print(json.dumps({'status': 'schema_inspected', 'csv_members': len(result['members']),
                      'limitations': len(result['limitations'])}))


if __name__ == '__main__':
    main()
