"""Desktop correction for the pinned employee-bank template's alias collision."""

TEMPLATE_SHA256 = 'c8634d8a734a1e26fb7d872945387b7d03bace760e9fcd3a2de3c16757f510ba'


def supported(meta):
    return (meta.get('workflowName') == 'FinPmtExtBankAccountApproval'
            and meta.get('templateVersion') == '11.13.25.04.0'
            and meta.get('templateSha256') == TEMPLATE_SHA256)


def updates(document, meta):
    """Bind only Role recipient moves; leave the candidate and vendor VBA intact.

    The native importer maps assignee to D regardless of routing; worksheet
    handling can then clear that inactive column. After import returns, Excel
    restores the literal from the hash-bound candidate into E.
    Independent readback still verifies the entire saved workbook afterwards.
    """
    if not supported(meta):
        return []
    from .validation import actions_for_sheet, require
    from .workbook import column
    result = []
    for stage in document['stageBlock'][0]['stages']:
        sheet = stage['sheetName']
        records = actions_for_sheet(meta, sheet)
        roles = [r for r in records if r['alias'] == 'assignee' and r.get('enable_criteria') == 'Role']
        users = [r for r in records if r['alias'] == 'assignee' and r.get('enable_criteria') == 'Users in Parallel']
        routes = [r for r in records if r['alias'] == 'routing']
        require(len(roles) == len(users) == len(routes) == 1, 'Recipient column metadata changed')
        require([int(r['column']) for r in (routes[0], users[0], roles[0])] == [3, 4, 5],
                'Recipient column layout changed')
        row = meta['layoutBySheet'][sheet]['firstRuleRow']
        for block in stage['ruleBlock']:
            for rule in block['approvalRules']:
                if rule['action'].get('routing') == 'Role':
                    value = rule['action']['assignee']
                    require(isinstance(value, str) and bool(value) and value[0] not in '=+-@'
                            and not any(c in value for c in '\t\r\n'), 'Unsafe Role recipient literal')
                    result.append({'sheet': sheet, 'routingCell': column(3) + str(row),
                                   'routing': 'Role', 'sourceCell': column(4) + str(row),
                                   'targetCell': column(5) + str(row), 'value': value,
                                   'descriptionCell': 'B' + str(row), 'description': rule['ruleDescription']})
                row += 1
    return result
