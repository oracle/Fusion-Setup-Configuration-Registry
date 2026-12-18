"""Exact CSV/table intake for rule definitions; all cells are untrusted data."""
import csv
import io
from definition_semantics import DefinitionError, SET_FIELDS, RULE_FIELDS, text, positive

ALIASES = {'rule_sets': {'Business Unit': 'BuName'}, 'rules': {
    'Rule Set Name': 'ExpRuleSetName', 'Business Unit': 'BuName', 'Expense Template': 'ExpTemplateName',
    'Expense Type': 'ExpTypeName', 'Currency': 'CurrencyCode', 'Cumulative Amount': 'CumulativeAmount',
    'ORA_EXM_EXPENSE_TYPE_RULE_SET.Name': 'ExpRuleSetName',
    'ORA_EXM_EXPENSE_TYPE_RULE_SET.BuName': 'BuName'}}
LABELS = {'Name': 'Name', 'BuName': 'Business Unit', 'ExpRuleSetName': 'Rule Set Name',
          'ExpTemplateName': 'Expense Template', 'CurrencyCode': 'Currency', 'Amount': 'Amount',
          'Operation': 'Operation', 'Period': 'Period'}


def map_table(headers, rows, *, table, operation=None, column_mapping=None, _allow_empty_row=False):
    if table not in ALIASES or operation not in (None, 'Create', 'Edit'):
        raise DefinitionError('Select rule_sets or rules and an explicit Create/Edit operation.')
    if not isinstance(headers, list) or len(headers) != len(set(headers)) or not all(isinstance(h, str) and h for h in headers):
        raise DefinitionError('CSV headers must be distinct nonblank text.')
    if set(headers) & {'RuleSetType', 'EffectiveStartDate', 'EffectiveEndDate', 'RuleName', 'RuleAssignmentId'}:
        raise DefinitionError('Assignment records are unsupported in a definition import; use the assignment skill separately.')
    allowed = SET_FIELDS if table == 'rule_sets' else RULE_FIELDS
    mapping = dict(ALIASES[table]); custom = column_mapping or {}
    if not isinstance(custom, dict) or any(k not in headers or v not in allowed for k, v in custom.items()):
        raise DefinitionError('Map actual supplied headers only to supported fields for this table.')
    if any(k in mapping and mapping[k] != v or k in allowed and k != v for k, v in custom.items()):
        raise DefinitionError('Explicit mappings cannot repurpose supported field meanings.')
    mapping.update(custom)
    parsed, questions, evidence = [], [], []
    for index, values in enumerate(rows, 2):
        if len(values) != len(headers):
            raise DefinitionError(f'Row {index} has a different field count.')
        if all(v in (None, '') for v in values) and not _allow_empty_row:
            continue
        row = {}; extra = {}
        for header, value in zip(headers, values):
            key = mapping.get(header, header)
            if key not in allowed:
                extra[header] = value; continue
            if key in row and row[key] not in (None, '') and value not in (None, '') and row[key] != value:
                raise DefinitionError(f'Row {index}: conflicting values map to {key}.')
            if value not in (None, '') or key not in row:
                row[key] = value
        if operation and row.get('Operation') not in (None, '', operation):
            raise DefinitionError(f'Row {index}: Operation conflicts with the current request.')
        if operation:
            row['Operation'] = operation
        if row.get('Operation') not in (None, '', 'Create', 'Edit'):
            raise DefinitionError(f'Row {index}: Operation must be Create or Edit.')
        for key, value in row.items():
            if key in ('Amount', 'CumulativeAmount'):
                positive(value, key)
            else:
                text(value, key, limit=60 if key in ('Name', 'ExpRuleSetName') else 240 if key == 'Description' else None)
        required = ['Operation', 'Name', 'BuName'] if table == 'rule_sets' else ['Operation', 'ExpRuleSetName', 'BuName', 'ExpTemplateName']
        if table == 'rules' and row.get('Operation') == 'Create':
            required += ['CurrencyCode', 'Amount']
        if table == 'rules' and row.get('CumulativeAmount') not in (None, ''):
            required += ['Period']
        for field in required:
            if row.get(field) in (None, ''):
                questions.append({'row': index, 'field': field, 'question':
                    f'Row {index}: What {LABELS[field]} applies to this '+('rule set' if table == 'rule_sets' else 'criterion')+
                    '? It is needed to '+('identify the saved criterion or prevent a duplicate.' if field in ('ExpRuleSetName','BuName','ExpTemplateName','Period') else 'complete this supported Create/Edit operation.')})
        parsed.append(row); evidence.append({'row': index, 'source_only': extra, 'values': dict(zip(headers, values))})
    if not parsed or len(parsed) > 500:
        raise DefinitionError('Supply between 1 and 500 nonblank rows per table.')
    return {table: parsed, 'questions': questions, 'source_evidence': evidence, 'import_ready': False}


def read_csv(raw, **kwargs):
    if not isinstance(raw, bytes) or not 0 < len(raw) <= 20_000_000:
        raise DefinitionError('CSV must be nonempty UTF-8 data of at most 20 MB.')
    try:
        rows = list(csv.reader(io.StringIO(raw.decode('utf-8-sig'), newline=''), strict=True))
    except (UnicodeError, csv.Error) as exc:
        raise DefinitionError('Unreadable UTF-8 CSV.') from exc
    if not rows:
        raise DefinitionError('CSV requires headers.')
    return map_table(rows[0], rows[1:], **kwargs)
