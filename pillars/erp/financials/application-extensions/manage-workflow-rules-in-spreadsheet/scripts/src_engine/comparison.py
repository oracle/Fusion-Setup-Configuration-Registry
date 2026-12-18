"""Exact native export comparison with narrowly pinned serialization exceptions."""
from copy import deepcopy


def semantic(value):
    """Ignore only producer Excel version; preserve every array's order."""
    if not isinstance(value, dict):
        raise ValueError('SRC root must be an object')
    return {k: v for k, v in value.items() if k != 'excelVersion'}


def compare_documents(expected, actual):
    if semantic(actual) != semantic(expected):
        raise ValueError('Native exported rules differ from the reviewed candidate')
    return {'status': 'passed', 'scope': 'exact native document comparison',
            'ignoredFields': ['excelVersion'], 'arrayOrderPreserved': True}


def native_export_projection(candidate, metadata, profile):
    projected = deepcopy(candidate)
    matches = [item for item in profile.get('nativeDatasetSerialization', [])
               if item.get('templateSha256') == metadata['templateSha256']
               and item.get('templateVersion') == metadata['templateVersion']
               and item.get('workflowName') == candidate['workflowName']]
    if len(matches) > 1:
        raise ValueError('Ambiguous native dataset serialization contract')
    if not matches:
        return projected, []
    mappings, uses = matches[0]['recipientKeysByRouting'], {}
    for stage in candidate['stageBlock'][0]['stages']:
        for block in stage['ruleBlock']:
            for rule in block['approvalRules']:
                action = rule['action']
                assignee = action.get('assignee', '')
                if assignee.startswith('$'):
                    uses.setdefault(assignee[1:], set()).add(action['routing'])
    changes = []
    for dataset in projected['datasets']:
        routes = uses.get(dataset['datasetName'], set())
        applicable = [mappings[route] for route in routes if route in mappings]
        if not applicable:
            continue
        if len(routes) != 1:
            raise ValueError('Shared dataset has conflicting native recipient encodings')
        mapping = applicable[0]
        source, target = mapping['importedKey'], mapping['exportedKey']
        if source not in {'userName', 'approvalGroup', 'role', 'levels'} or target not in {'userName', 'approvalGroup', 'role', 'levels'}:
            raise ValueError('Unsupported native dataset recipient encoding')
        for index, row in enumerate(dataset['datasetRows']):
            recipient = row['approver']
            if source in recipient and source != target:
                if set(recipient) != {source}:
                    raise ValueError('Native recipient projection requires one unchanged recipient value')
                row['approver'] = {target: recipient[source]}
                changes.append({'datasetName': dataset['datasetName'], 'rowIndex': index,
                                'importedKey': source, 'exportedKey': target})
    return projected, changes


def coverage(candidate, metadata, profile):
    try:
        native_export_projection(candidate, metadata, profile)
    except ValueError as error:
        return [str(error)]
    return []
