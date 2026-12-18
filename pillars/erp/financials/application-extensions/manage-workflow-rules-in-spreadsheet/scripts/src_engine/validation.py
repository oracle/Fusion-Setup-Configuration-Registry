"""Checks shared by authoring, native preparation and capability assessment."""
import re
from decimal import Decimal, InvalidOperation

VOTES = {'voteOutcome', 'votePercentage', 'defaultOutcome', 'outcomeTriggerPolicy'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def actions_for_sheet(meta, sheet):
    if 'actionsBySheet' in meta:
        require(sheet in meta['actionsBySheet'], 'Sheet action metadata is missing')
        return meta['actionsBySheet'][sheet]
    return [dict(value, displayName=name) for name, value in meta['actions'].items()]


def rule_description(value):
    require(isinstance(value, str) and re.fullmatch(r'[A-Za-z][A-Za-z0-9 ]*', value) is not None,
            'ruleDescription must start with a letter and contain only letters, numbers or spaces (A-Z, a-z, 0-9, space)')


def priority(rule, meta, sheet):
    records = [a for a in actions_for_sheet(meta, sheet) if a['alias'] == 'rulePriority']
    if not records:
        require('rulePriority' not in rule, 'Rule priority is not exposed on selected sheet')
        return
    require(len(records) == 1, 'Ambiguous rule priority metadata')
    value = rule.get('rulePriority')
    options = {x.strip().lower() for x in records[0].get('values', '').split(',') if x.strip()}
    # Legacy synthetic metadata has no priority enum; real compiled metadata must declare it.
    if not options and 'compilerVersion' not in meta:
        options = {'highest', 'higher', 'high', 'medium', 'low', 'lower', 'lowest'}
    require(isinstance(value, str) and value in options, 'Rule priority not exposed on selected sheet')


def sheet_references(rule, meta, sheet, *, allow_unresolved_types=False):
    from .bindings import used_attributes
    allowed = meta.get('factsAllowedBySheet', {}).get(sheet)
    labels = used_attributes(rule)
    conflicts = []
    for label in sorted(labels):
        if label in meta.get('facts', {}) and allowed is not None:
            require(label in allowed, 'Aggregate fact is not allowed on selected sheet: ' + label)
        if label not in meta['attributes']:
            continue
        attribute = meta['attributes'][label]
        if attribute.get('typeStatus', 'known') != 'known':
            if not allow_unresolved_types:
                require(False, 'Attribute type is unresolved: ' + label)
            conflicts.append({'code': 'ATTRIBUTE_TYPE_UNRESOLVED', 'sheetName': sheet, 'label': label,
                              'sources': [attribute.get('typeSource', attribute.get('source', 'selected template'))],
                              'message': 'Attribute type is unresolved: ' + label})
        if allowed is not None:
            require(label.partition('.')[0] in allowed, 'Attribute fact is not allowed on selected sheet: ' + label)
    return conflicts


def action_constraints(action, meta, sheet):
    """Return source contradictions separately from invalid document values."""
    if 'compilerVersion' not in meta:
        return []
    records, conflicts = actions_for_sheet(meta, sheet), []
    routing = action.get('routing')
    for alias, value in action.items():
        # Supplementary job-level fields use wire enums distinct from display enums.
        if alias not in {'routing', 'assignee', 'levels', 'startApprover', 'topApprover'}:
            continue
        declared = [r for r in records if r['alias'] == alias]
        require(bool(declared), 'Action is not exposed on selected sheet: ' + alias)
        active = [r for r in declared if not r.get('enable_criteria')
                  or routing in r['enable_criteria'].split(',')]
        if len(active) != 1:
            conflicts.append({'code': 'ACTION_ENABLEMENT_CONFLICT', 'sheetName': sheet, 'alias': alias,
                              'routing': routing, 'sources': [r['source'] for r in declared],
                              'message': sheet + ': ' + alias + ' has no unique enabled metadata mapping for ' + str(routing)})
            continue
        record = active[0]
        require(isinstance(value, str) and bool(value.strip()), 'Action value must be a nonempty string')
        if record['valueType'] == 'List':
            require(value in record['values'].split(','), 'Action value not exposed on selected sheet: ' + alias)
    return conflicts


def decimal_condition(value):
    if value in ('null', 'not null'):
        return
    require(isinstance(value, str) and bool(re.fullmatch(r'(?:(?:>=|<=|>|<)|not )?-?\d+(?:\.\d+)?', value)), 'Unsupported decimal condition')
    operand = value.removeprefix('not ').lstrip('<>=')
    try:
        require(Decimal(operand).is_finite(), 'Non-finite decimal condition')
    except InvalidOperation as exc:
        raise ValueError('Invalid decimal condition') from exc


def validate_base_document(src, meta, product):
    required = {'workflowName', 'templateVersion', 'excelVersion', 'workflowType', 'stageBlock', 'datasets', 'lists'}
    require(isinstance(src, dict) and set(src) == required, 'Unexpected/missing top-level fields')
    for key in ('workflowName', 'templateVersion', 'workflowType'):
        require(src[key] == meta[key], 'Template mismatch: ' + key)
    for key in ('workflowName', 'templateVersion', 'templateSha256'):
        require(product[key] == meta[key], 'Product context mismatch: ' + key)
    require(src['excelVersion'] == '16', 'Reviewed contract requires Excel major version 16')
    for key in ('datasets', 'lists', 'stageBlock'):
        require(isinstance(src[key], list), key + ': expected array')
    require(len(src['stageBlock']) == 1 and isinstance(src['stageBlock'][0], dict)
            and set(src['stageBlock'][0]) == {'stages'}, 'Invalid stageBlock')
    stages = src['stageBlock'][0]['stages']
    require(isinstance(stages, list) and len(stages) == len(meta['stages']), 'Missing/duplicate stages')
    seen = set()
    blocks_enabled = meta['features'].get('Add Blocks Feature Enabled') == 'true'
    for stage in stages:
        fields = {'stageKey', 'sheetName', 'ruleBlock'} | ({'blockParticipant'} if blocks_enabled else set())
        require(isinstance(stage, dict) and set(stage) == fields, 'Invalid stage fields')
        sheet = stage['sheetName']
        require(isinstance(sheet, str) and sheet not in seen and meta['stages'].get(sheet) == stage['stageKey'], 'Stage identity mismatch')
        seen.add(sheet)
        require(isinstance(stage['ruleBlock'], list), 'ruleBlock: expected array')
        for block in stage['ruleBlock']:
            fields = {'approvalRules'} | ({'blockName'} if blocks_enabled else set())
            require(isinstance(block, dict) and set(block) == fields, 'Invalid block fields')
            require(isinstance(block['approvalRules'], list) and bool(block['approvalRules']), 'Empty or invalid block rules')
            descriptions = set()
            for rule in block['approvalRules']:
                fields = {'ruleDescription', 'ruleEnable', 'conditions', 'action'}
                if any(a['alias'] == 'rulePriority' for a in actions_for_sheet(meta, sheet)):
                    fields.add('rulePriority')
                optional = {'aggregateFunctionBlock'} | (VOTES if meta['workflowType'] == 'Approval' else set())
                require(isinstance(rule, dict) and fields <= rule.keys() and rule.keys() <= fields | optional,
                        'Invalid rule fields')
                rule_description(rule['ruleDescription'])
                require(rule['ruleDescription'] not in descriptions, 'Duplicate rule description in block')
                descriptions.add(rule['ruleDescription'])
                priority(rule, meta, sheet)
                require(rule['ruleEnable'] in ('True', 'False'), 'ruleEnable must be string True/False')
                require(isinstance(rule['conditions'], list), 'conditions: expected array')
                require(isinstance(rule['action'], dict) and bool(rule['action']), 'Expected a nonempty product action')
                if sheet == 'Settings':
                    require(len(block['approvalRules']) == 1 and rule['ruleDescription'] == 'Default Rule'
                            and rule['conditions'] == [], 'Settings requires one unconditional Default Rule')
    if meta['workflowType'] == 'Approval':
        require(any(stage['ruleBlock'] for stage in stages), 'Approval workflow requires at least one rule')


def validate_native(draft, meta, product):
    # Both public validators use the same document/metadata rules. The checks
    # below only narrow representations to the implemented native adapter.
    from .authoring import validate as validate_authoring
    authored = validate_authoring(draft, meta, product)
    require(not authored['bindingGaps'], 'Unbound/empty condition or recipient: ' + ', '.join(authored['bindingGaps']))
    if authored['metadataConflicts']:
        from .models import ContractError
        conflict = authored['metadataConflicts'][0]
        raise ContractError(conflict['code'], conflict['message'], ', '.join(conflict['sources']))
    from .bindings import restrictions_for
    restrictions = restrictions_for(draft, product, 'nativePreparation')
    require(not restrictions, 'Product runtime restriction: ' + '; '.join(r['label'] + ': ' + r['reason'] for r in restrictions))
    for layout in meta.get('layoutBySheet', {}).values():
        require(layout['status'] == 'known', 'Native workbook layout is outside adapter coverage')
        require(layout.get('blockConfiguration', {}).get('status', 'known') == 'known',
                'Block configuration layout is outside adapter coverage')
    if draft['datasets']:
        require(meta.get('datasetLayout', {}).get('status', 'known') == 'known', 'Dataset workbook layout is outside adapter coverage')
    bindings = product['attributes']
    require(draft['lists'] == [], 'List import verification is outside native adapter coverage')
    blocks_enabled = meta['features'].get('Add Blocks Feature Enabled') == 'true'
    approval = meta['workflowType'] == 'Approval'
    datasets = {}
    for ds in draft['datasets']:
        require(set(ds) <= {'datasetName', 'datasetRows', 'attributeOperatorMap'}, 'Unsupported dataset fields')
        name = ds['datasetName']
        require(all(op in {'=', 'Between'} for op in ds.get('attributeOperatorMap', {}).values()),
                'Dataset operator outside native coverage')
        shape = None
        for row in ds['datasetRows']:
            fields = set(row) - {'approver'}
            require(fields and fields <= bindings.keys(), 'Unbound dataset attribute')
            require(shape is None or fields == shape, 'Nonhomogeneous dataset')
            shape = fields
            approver_keys = set(row['approver'])
            require(approver_keys in ({'approvalGroup'}, {'userName'}, {'levels'}),
                    'Dataset recipient must be exactly approvalGroup, userName or levels')
        datasets[name] = ds
    stages = draft['stageBlock'][0]['stages']
    references = set()
    count = 0
    action_fields = {'routing', 'assignee', 'levels', 'startApprover', 'topApprover', 'responseType'}
    for stage in stages:
        sheet = stage['sheetName']
        from .features.actions import flat_layout
        flat = flat_layout(meta, sheet)
        names = [b.get('blockName', '') for b in stage['ruleBlock']]
        # JsonToExcel.getSerialAndParallelParticipantsDic stops after ten
        # levels and displays an error; reject before launching native Excel.
        require((0 if (approval or flat) and sheet != 'Settings' else 1) <= len(names) <= 10,
                'Invalid serial stage block count')
        if blocks_enabled:
            require(stage['blockParticipant'] == '-'.join(names), 'Native preparation requires explicit serial block order')
        actions = actions_for_sheet(meta, sheet)
        routing_record = next((r for r in actions if r['alias'] == 'routing'), {})
        routings = set(routing_record.get('values', '').split(','))
        for block in stage['ruleBlock']:
            for idx, rule in enumerate(block['approvalRules']):
                require('aggregateFunctionBlock' not in rule, 'Aggregate native readback outside coverage')
                for cond in rule['conditions']:
                    require(set(cond) == {'label', 'value'}, 'Unsupported condition fields')
                    label, value = cond['label'], cond['value']
                    require(label in bindings and isinstance(value, str) and value, 'Unbound/empty condition')
                    if bindings[label]['type'] == 'BigDecimal':
                        decimal_condition(value)
                    else:
                        require(not re.match(r'[<>=]', value), 'Invalid string comparison')
                action = rule['action']
                if not approval or flat:
                    count += 1
                    continue
                require(set(action) <= action_fields and action.get('routing') in routings, 'Unsupported action')
                routing = action['routing']
                if routing == 'Supervisory Hierarchy' or (routing == 'Job Level Hierarchy' and 'responseType' in action):
                    expected = {'routing', 'levels', 'startApprover', 'topApprover'}
                    require(set(action) == expected | ({'responseType'} if 'responseType' in action else set()), 'Incomplete hierarchy')
                    if routing == 'Supervisory Hierarchy':
                        levels = action['levels']
                        if levels.startswith('$'):
                            require(levels[1:] in datasets, 'Unresolved levels dataset')
                            rows = datasets[levels[1:]]['datasetRows']
                            require(all(set(row['approver']) == {'levels'} for row in rows), 'Hierarchy requires a levels dataset')
                            references.add(levels[1:])
                            values = [row['approver']['levels'] for row in rows]
                        else:
                            values = [levels]
                        require(all(value.isdigit() and 1 <= int(value) <= 99 for value in values), 'Invalid hierarchy levels')
                    else:
                        match = re.fullmatch(r'(\d+)(?: to (\d+))?', action['levels'])
                        require(match is not None and 0 <= int(match[1]) <= int(match[2] or match[1]), 'Invalid job level range')
                    starting = next(r for r in actions if r['alias'] == 'startApprover')
                    require(action['startApprover'] in starting['values'].split(','), 'Unsupported start approver')
                    require(bool(action['topApprover']), 'Missing top approver')
                elif routing in ['Auto Approve', 'Auto Reject', 'Skip Approval']:
                    require(set(action) == {'routing'}, 'Unexpected automatic/skip parameters')
                elif routing in ['Group First Responder', 'Group in Parallel', 'FYI', 'User']:
                    require(set(action) == {'routing', 'assignee'}, 'Incomplete group action')
                    requester = routing == 'User' and action['assignee'] == 'Invoice Header.Requester Name'
                    if requester:
                        require(action['assignee'] in bindings and
                                bindings[action['assignee']]['type'] == 'String',
                                'Unbound requester recipient')
                    elif (routing == 'User' and (draft['workflowName'], action['assignee']) in {
                            ('PrjPjeChangeRequestApproval', 'Project.Primary Project Manager'),
                            ('PrjPjfScheduleOfValuesApproval', 'Project.Primary Project Manager User')}):
                        recipient = bindings.get(action['assignee'], {})
                        require(recipient.get('code') == 'Project.primaryProjectManager'
                                and recipient.get('type') == 'String',
                                'Unbound project manager recipient')
                    elif not action['assignee'].startswith('$'):
                        recipient = action['assignee']
                        require(recipient.partition('.')[0] not in meta.get('facts', {}),
                                'Attribute recipient is outside native adapter coverage')
                        enabled = [r for r in actions if r['alias'] == 'assignee'
                                   and (not r.get('enable_criteria')
                                        or routing in r['enable_criteria'].split(','))]
                        require(len(enabled) == 1 and enabled[0]['valueType'] in {'Free Text', 'List or Free Text'},
                                'Literal recipient is not exposed by action metadata')
                    else:
                        require(action['assignee'].startswith('$') and action['assignee'][1:] in datasets, 'Unresolved dataset')
                        dataset = datasets[action['assignee'][1:]]
                        recipient_keys = {next(iter(row['approver'])) for row in dataset['datasetRows']}
                        require(len(recipient_keys) == 1, 'Dataset recipient type must be consistent')
                        recipient_key = next(iter(recipient_keys))
                        if routing in ['Group First Responder', 'Group in Parallel']:
                            require(recipient_key == 'approvalGroup', 'Group routing requires approvalGroup dataset')
                        elif routing == 'User':
                            require(recipient_key == 'userName', 'User routing requires userName dataset')
                        references.add(action['assignee'][1:])
                else:
                    raise ValueError('Routing outside native adapter coverage: ' + routing)
                votes = set(rule) & VOTES
                if votes:
                    require(idx == 0 and votes == VOTES and routing == 'Group in Parallel', 'Voting belongs on first rule of its own parallel block')
                    require(all(rule[k] == v for k, v in {'voteOutcome': 'APPROVE', 'votePercentage': '100',
                            'defaultOutcome': 'REJECT', 'outcomeTriggerPolicy': 'All Responders'}.items()), 'Unsupported voting configuration')
                count += 1
    require(references == datasets.keys(), 'Unreferenced dataset')
    return {'rules': count, 'blocks': sum(len(s['ruleBlock']) for s in stages), 'datasets': len(datasets)}
