"""Map native informational hierarchies without losing their hierarchy kind."""
from copy import deepcopy
import json

NOT_REQUIRED = 'ResponseType.NOT_REQUIRED'
HIERARCHIES = {'Supervisory Hierarchy', 'Job Level Hierarchy'}


def informational(action):
    return action.get('routing') in HIERARCHIES and action.get('responseType') == NOT_REQUIRED


def display_value(record, action):
    if record['alias'] == 'routing' and informational(action):
        return 'FYI'
    return action.get(record['alias'], '')


def import_payload(text, metadata):
    """Strip the producer-only flag for VBA import; restore FYI through Excel.

    The importer cannot consume responseType. Retain the hierarchy routing while
    it maps levels, then change only the routing cell to FYI before saving. The
    original candidate, including responseType, remains the package authority.
    """
    from .validation import actions_for_sheet, require
    document = json.loads(text)
    projected, updates = deepcopy(document), []
    for stage in projected['stageBlock'][0]['stages']:
        sheet = stage['sheetName']
        records = actions_for_sheet(metadata, sheet)
        row = metadata.get('layoutBySheet', {}).get(sheet, {}).get('firstRuleRow', 7)
        routing_records = [r for r in records if r['alias'] == 'routing']
        for block in stage['ruleBlock']:
            for rule in block['approvalRules']:
                action = rule['action']
                if 'responseType' in action:
                    require(informational(action), 'responseType requires an informational hierarchy')
                    require(len(routing_records) == 1 and 'FYI' in routing_records[0]['values'].split(','),
                            'FYI routing is not exposed on selected sheet')
                    column = int(routing_records[0]['column'])
                    from .workbook import column as column_name
                    updates.append({'sheet': sheet, 'cell': column_name(column) + str(row),
                                    'expected': action['routing'], 'value': 'FYI'})
                    del action['responseType']
                row += 1
    return (json.dumps(projected, ensure_ascii=False) if updates else text), updates
