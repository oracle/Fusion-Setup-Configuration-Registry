"""Flat product actions defined by the selected worksheet's metadata."""
from ..validation import require, actions_for_sheet as sheet_actions, VOTES


def flat_layout(meta, sheet):
    return not any(r['alias'] in {'levels', 'startApprover', 'topApprover'}
                   for r in sheet_actions(meta, sheet))


def validate_stage_limit(stage, meta):
    limit = meta['features'].get('Maximum Number of Rules Allowed', '')
    if limit:
        require(isinstance(limit, str) and limit.isdigit(), 'Invalid template rule limit')
        enabled = sum(r.get('ruleEnable') == 'True' for b in stage['ruleBlock'] for r in b['approvalRules'])
        require(int(limit) == 0 or enabled <= int(limit), 'Selected template active-rule limit exceeded on sheet')


def validate(action, meta, sheet, bindings):
    require(isinstance(action, dict) and bool(action), 'Expected a nonempty product action')
    records = [r for r in sheet_actions(meta, sheet)
               if r['alias'] not in VOTES | {'rulePriority'} and r.get('hidden') != '1']
    routing = action.get('routing')
    active = [r for r in records if not r.get('enable_criteria')
              or routing in [v.strip() for v in r['enable_criteria'].split(',')]]
    by_alias = {}
    for record in active:
        by_alias.setdefault(record['alias'], []).append(record)
    require(action.keys() <= by_alias.keys(), 'Action is not exposed or enabled on selected sheet')
    required = {r['alias'] for r in active if r.get('required') == '1'}
    if routing not in (None, 'Auto Approve', 'Auto Reject', 'Skip Approval'):
        required.add('assignee')
    require(required <= action.keys(), 'Missing required product action')
    for alias, value in action.items():
        require(isinstance(value, str) and bool(value.strip()), 'Product action requires a nonempty string')
        require(not value.startswith(('$', 'Lists.')), 'Dataset/list action reference outside flat adapter coverage')
        matches = by_alias[alias]
        require(len(matches) == 1, 'Ambiguous worksheet action alias')
        record = matches[0]
        options = record.get('values', '').split(',')
        value_type = record.get('valueType', 'List' if record.get('values') else 'Free Text')
        if value_type == 'List':
            require(value in options, 'Product action value not exposed on selected sheet')
        else:
            require(value_type in ('Free Text', 'List or Free Text'), 'Unsupported product action value type')
        if alias == 'assignee' and value.partition('.')[0] in meta['facts']:
            require(value in meta['attributes'] and value in bindings, 'Unbound recipient attribute')
    return action
