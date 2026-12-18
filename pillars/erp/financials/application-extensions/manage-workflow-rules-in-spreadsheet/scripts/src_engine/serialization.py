"""Preserve native values while emitting controls before their dependent payload."""
from copy import deepcopy


def native_document(document):
    """Vendor ImportJson mutates its row cursor while traversing approvalRules.

    Emit the block label first so it is applied before that traversal. JSON
    object membership/values and every array's order remain unchanged.
    """
    result = deepcopy(document)
    for stage in result['stageBlock'][0]['stages']:
        stage['ruleBlock'] = [({'blockName': block['blockName'],
                               **{key: value for key, value in block.items() if key != 'blockName'}}
                              if 'blockName' in block else block) for block in stage['ruleBlock']]
    return result
