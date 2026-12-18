"""Native SRC authoring integrity checks, independent of bounded desktop coverage.

Checks representation and references, not natural-language meaning or runtime
expression evaluation. Called by policy_workflow.py; this is not a second CLI.
The wire shapes are documented in the selected product's template contract.
"""
import re

from .validation import (VOTES, require, rule_description as validate_rule_description,
                         actions_for_sheet as sheet_actions, sheet_references, validate_base_document, action_constraints)

NAME = re.compile(r'[A-Za-z][A-Za-z0-9_]*')
CONVERSION = {'currency', 'conversionDate', 'conversionType'}
AGGREGATES = {'sum': 'Sum', 'avg': 'Average', 'min': 'Minimum', 'max': 'Maximum', 'count': 'Count'}
METHODS = {'Absolute', 'Negate', 'Index Of Character', 'Replace All', 'Sub String',
           'Transform To Lower Case', 'Transform To Upper Case', 'Trim White Space'}
PARAMETER_METHODS = {'Index Of Character', 'Replace All', 'Sub String'}
RECIPIENTS = {'approvalGroup', 'userName', 'role', 'levels'}


def fields(value, required, optional, location):
    require(isinstance(value, dict) and required <= value.keys() and value.keys() <= required | optional,
            location + ': missing or unsupported fields')


def string(value, location, empty=False):
    require(isinstance(value, str) and (empty or bool(value.strip())), location + ': expected string')


def array(value, location, empty=True):
    require(isinstance(value, list) and (empty or bool(value)), location + ': expected array')


def participant_order(expression, names):
    """Check the native serial/parallel grammar without inventing precedence."""
    string(expression, 'blockParticipant', empty=True)
    if expression == '':
        require(len(names) == 1, 'Empty participant expression requires a single block')
        return
    levels = expression.split('-')
    require(len(levels) <= 10, 'Participant expression exceeds ten levels')
    referenced = []
    for level in levels:
        if level.startswith('(') and level.endswith(')'):
            members = level[1:-1].split(',')
            require(len(members) >= 2, 'Parallel level requires multiple blocks')
        else:
            members = [level]
        require(all(NAME.fullmatch(n) for n in members), 'Malformed participant expression')
        referenced.extend(members)
    require(len(referenced) == len(set(referenced)) and set(referenced) == set(names),
            'Participant expression must reference every block exactly once')


def validate(src, meta, product):
    """Return shape evidence and explicit semantic/binding review requirements."""
    validate_base_document(src, meta, product)
    bindings, used_labels, list_refs, dataset_refs = product['attributes'], set(), set(), set()
    lists, datasets = {}, {}
    features, metadata_conflicts = set(), []

    def feature(name):
        require(meta['features'].get(name) == 'true', 'Selected template disables ' + name)

    def label(value, location, fact=False):
        string(value, location)
        if fact:
            require(value in meta['facts'], location + ': unknown fact')
        else:
            require(value in meta['attributes'], location + ': attribute not exposed by template')
            require(value not in meta.get('ambiguous_labels', []), location + ': ambiguous template label')
            used_labels.add(value)

    def list_reference(value):
        # The observed importer accepts Lists.Name as a whole cell value.
        if value.startswith('Lists.'):
            name = value[len('Lists.'):]
            require(name in lists, 'Unresolved list reference')
            list_refs.add(name)

    def conversion(value, location, attribute=None):
        for key in CONVERSION & value.keys():
            string(value[key], location + '.' + key)
        if CONVERSION & value.keys():
            require('currency' in value, location + ': conversion requires currency')
            if attribute:
                require(meta['attributes'][attribute].get('currency_conversion_allowed'),
                        location + ': currency conversion not exposed for this attribute')
            features.add('currency_conversion')

    def condition(value, location, aggregate_filter=False, count=False, aggregate_main=False):
        optional = CONVERSION | {'booleanAttribute', 'attributeType'}
        if aggregate_filter:
            optional |= {'connectiveOperator'}
        elif not count and not aggregate_main:
            optional |= {'complexExpression', 'additionalOperator'}
        fields(value, {'label', 'value'}, optional, location)
        label(value['label'], location + '.label', fact=count)
        string(value['value'], location + '.value', empty=True)
        list_reference(value['value'])
        conversion(value, location, None if count else value['label'])
        if 'booleanAttribute' in value:
            require(value['booleanAttribute'] == 'true', location + ': booleanAttribute must be string true')
        if 'attributeType' in value:
            require(value['attributeType'] == 'KFF', location + ': unsupported attributeType')
        if aggregate_filter:
            require(value.get('connectiveOperator') in {'AND', 'OR'}, location + ': missing/invalid connectiveOperator')
        if 'additionalOperator' in value:
            require(value['additionalOperator'] == 'there is no case where', location + ': unsupported additionalOperator')
            features.add('absence_conditions')
        if 'complexExpression' in value:
            exp = value['complexExpression']
            fields(exp, {'method'}, {'params'}, location + '.complexExpression')
            method = exp['method']
            require(isinstance(method, str) and method in METHODS, location + ': unsupported method')
            require('Advanced Configuration.' + method in meta['attributes'], location + ': method not exposed')
            if method in PARAMETER_METHODS:
                string(exp.get('params'), location + '.params')
                require(':' in exp['params'], location + ': method requires colon-separated parameters')
            else:
                require('params' not in exp, location + ': method does not take parameters')
            features.add('functions')

    array(src['lists'], 'lists')
    for item in src['lists']:
        feature('Lists Feature Enabled')
        fields(item, {'name', 'value'}, set(), 'list')
        string(item['name'], 'list name')
        require(NAME.fullmatch(item['name']) and item['name'] not in lists, 'Invalid/duplicate list name')
        array(item['value'], 'list values', empty=False)
        for value in item['value']:
            string(value, 'list item', empty=True)
        lists[item['name']] = item
    if lists:
        features.add('lists')

    array(src['datasets'], 'datasets')
    for ds in src['datasets']:
        feature('Data Sets Feature Enabled')
        fields(ds, {'datasetName', 'datasetRows'}, {'attributeOperatorMap'}, 'dataset')
        name = ds['datasetName']
        string(name, 'datasetName')
        require(NAME.fullmatch(name) and name not in datasets, 'Invalid/duplicate dataset name')
        array(ds['datasetRows'], 'datasetRows', empty=False)
        operators = ds.get('attributeOperatorMap', {})
        require(isinstance(operators, dict), 'attributeOperatorMap must be an object')
        for key, op in operators.items():
            label(key, 'dataset operator attribute')
            string(op, 'dataset operator')
        kinds, row_keys = set(), set()
        all_columns = set()
        for row in ds['datasetRows']:
            require(isinstance(row, dict) and 'approver' in row, 'Dataset row needs approver')
            columns = row.keys() - {'approver'} - CONVERSION
            all_columns.update(columns)
            for key in columns:
                label(key, 'dataset attribute')
                string(row[key], 'dataset value', empty=True)
                list_reference(row[key])
            conversion(row, 'dataset row')
            approver = row['approver']
            require(isinstance(approver, dict) and approver.keys() <= RECIPIENTS | {'startUser', 'startsWithManager'},
                    'Unsupported dataset approver fields')
            kind = approver.keys() & RECIPIENTS
            require(len(kind) == 1, 'Dataset row requires exactly one recipient type')
            kinds.update(kind)
            for key, value in approver.items():
                string(value, 'dataset approver.' + key)
            if 'startUser' in approver:
                require(kind == {'levels'}, 'Dataset startUser requires hierarchy levels')
            if 'startsWithManager' in approver:
                require('startUser' in approver and approver['startsWithManager'] == 'true', 'Invalid dataset manager start')
            identity = tuple(sorted((key, row[key]) for key in columns | (row.keys() & CONVERSION)))
            require(identity not in row_keys, 'Duplicate dataset mapping')
            row_keys.add(identity)
        require(len(kinds) == 1, 'Inconsistent dataset recipient types')
        require(not operators or set(operators) == all_columns, 'Dataset operator columns do not match row attributes')
        datasets[name] = (ds, next(iter(kinds)))
    if datasets:
        features.add('datasets')

    stages = src['stageBlock'][0]['stages']
    seen_blocks, rules_count, aggregate_count = set(), 0, 0
    blocks_enabled = meta['features'].get('Add Blocks Feature Enabled') == 'true'
    approval = meta['workflowType'] == 'Approval'
    for stage in stages:
        sheet = stage['sheetName']
        from .features.actions import flat_layout, validate_stage_limit
        flat = flat_layout(meta, sheet)
        action_records = sheet_actions(meta, sheet)
        array(stage['ruleBlock'], 'ruleBlock', empty=(approval or flat) and sheet != 'Settings')
        names = []
        for block in stage['ruleBlock']:
            name = block.get('blockName', sheet + '#block1')
            string(name, 'blockName')
            require((not blocks_enabled or NAME.fullmatch(name)) and name not in seen_blocks, 'Invalid/duplicate block name')
            seen_blocks.add(name)
            names.append(name)
            block_votes = None
            for rule in block['approvalRules']:
                rules_count += 1
                if not rule['conditions']:
                    features.add('unconditional_rules')
                for cond in rule['conditions']:
                    condition(cond, 'condition')
                aggregates = rule.get('aggregateFunctionBlock', [])
                array(aggregates, 'aggregateFunctionBlock')
                aliases = set()
                for agg in aggregates:
                    fields(agg, {'aggregateFunction', 'mainCondition', 'conditions'}, {'alias'}, 'aggregate')
                    function = agg['aggregateFunction']
                    require(isinstance(function, str) and function in AGGREGATES, 'Unknown aggregate function')
                    require('Advanced Configuration.' + AGGREGATES[function] in meta['attributes'], 'Aggregate not exposed')
                    condition(agg['mainCondition'], 'aggregate main condition', count=function == 'count', aggregate_main=True)
                    fact = agg['mainCondition']['label'].split('.')[0]
                    array(agg['conditions'], 'aggregate filters', empty=False)
                    for cond in agg['conditions']:
                        condition(cond, 'aggregate filter', aggregate_filter=True)
                        require(cond['label'].split('.')[0] == fact, 'Aggregate filter must use the aggregated fact')
                    require(agg['conditions'][0]['connectiveOperator'] == 'AND', 'First aggregate filter must use AND')
                    if 'alias' in agg:
                        string(agg['alias'], 'aggregate alias')
                        require(agg['alias'] not in aliases, 'Duplicate aggregate alias')
                        aliases.add(agg['alias'])
                    aggregate_count += 1
                    features.add('aggregates')
                metadata_conflicts.extend(sheet_references(rule, meta, sheet, allow_unresolved_types=True))
                action = rule['action']
                metadata_conflicts.extend(dict(item, ruleDescription=rule['ruleDescription'])
                                          for item in action_constraints(action, meta, sheet))
                if not approval or flat:
                    from .features.actions import validate as validate_flat_action
                    validate_flat_action(action, meta, sheet, bindings)
                    require(not (set(rule) & VOTES), 'Voting outside flat adapter coverage')
                    continue
                exposed = {a['alias'] for a in action_records} - VOTES - {'rulePriority'}
                fields(action, {'routing'}, exposed | {'responseType'}, 'action')
                for key, value in action.items():
                    string(value, 'action.' + key)
                routing = action['routing']
                routing_record = next(a for a in action_records if a['alias'] == 'routing')
                require(routing in routing_record['values'].split(','), 'Routing not exposed')
                if routing in {'Auto Approve', 'Auto Reject', 'Skip Approval'}:
                    require(set(action) == {'routing'}, 'Automatic action has recipient parameters')
                elif routing in {'Supervisory Hierarchy', 'Job Level Hierarchy'}:
                    require({'levels', 'startApprover', 'topApprover'} <= action.keys() and 'assignee' not in action, 'Incomplete hierarchy action')
                    features.add('hierarchies')
                else:
                    require(not (routing == 'FYI' and {'levels', 'startApprover', 'topApprover'} & action.keys()),
                            'FYI hierarchy requires its hierarchy routing and responseType ResponseType.NOT_REQUIRED')
                    require(set(action) == {'routing', 'assignee'}, 'Recipient action requires assignee only')
                for key, value in action.items():
                    if value.startswith('$'):
                        require(key in {'assignee', 'levels'} and value[1:] in datasets, 'Unresolved dataset reference or misplaced dataset use')
                        ds, kind = datasets[value[1:]]
                        metadata_conflicts.extend(sheet_references(ds, meta, sheet, allow_unresolved_types=True))
                        expected = 'levels' if key == 'levels' else 'approvalGroup' if routing.startswith('Group') else 'userName' if routing == 'User' else 'role' if routing == 'Role' else None
                        require(kind == expected if expected else kind in {'approvalGroup', 'userName'}, 'Dataset recipient does not match action')
                        if action.get('startApprover') == 'Use Dataset':
                            require(all('startUser' in row['approver'] for row in ds['datasetRows']), 'Use Dataset requires each starting approver')
                        dataset_refs.add(value[1:])
                if action.get('startApprover') == 'Use Dataset':
                    require(action.get('levels', '').startswith('$'), 'Use Dataset requires a levels dataset')
                if 'responseType' in action:
                    require(routing in {'Supervisory Hierarchy', 'Job Level Hierarchy'}
                            and action['responseType'] == 'ResponseType.NOT_REQUIRED', 'Unsupported response type')
                    require('FYI' in routing_record['values'].split(','), 'FYI routing is not exposed')
                job_options = {'atLeastRelative': {'RelativeType.STARTING_POINT', 'RelativeType.CREATOR', 'RelativeType.ABSOLUTE'},
                               'atMostRelative': {'RelativeType.STARTING_POINT', 'RelativeType.CREATOR', 'RelativeType.ABSOLUTE'},
                               'utilizedParticipants': {'IncludeApproversType.EVERYONE', 'IncludeApproversType.FIRST_AND_LAST', 'IncludeApproversType.LAST'},
                               'incAllMgrAtLastLevel': {'Y', 'N'}}
                for key in job_options.keys() & action.keys():
                    require(routing == 'Job Level Hierarchy' and action[key] in job_options[key], 'Invalid supplementary job-level option')
                if 'assignee' in action and action['assignee'].split('.')[0] in meta['facts']:
                    label(action['assignee'], 'assignee attribute')
                votes = {key: rule[key] for key in VOTES if key in rule}
                if votes:
                    from .features.voting import validate as validate_votes
                    block_votes = validate_votes(rule, meta, sheet, block_votes, rule is block['approvalRules'][0])
                    features.add('voting')
        validate_stage_limit(stage, meta)
        if len(names) > 1:
            feature('Add Blocks Feature Enabled')
        if blocks_enabled:
            if names:
                participant_order(stage['blockParticipant'], names)
            else:
                require(stage['blockParticipant'] == '', 'Empty stage requires an empty participant expression')
        else:
            require(len(names) <= 1, 'Selected template disables multiple blocks')
        if '(' in stage.get('blockParticipant', ''):
            features.add('parallel_blocks')
    gaps = sorted(used_labels - bindings.keys())
    for used in used_labels & bindings.keys():
        binding = bindings[used]
        require(binding['type'] == meta['attributes'][used]['type'], 'Product binding type mismatch')
        if used in meta.get('template_code_bindings', {}):
            require(binding['code'] == meta['template_code_bindings'][used], 'Product binding code mismatch')
    return {'counts': {'rules': rules_count, 'blocks': len(seen_blocks), 'stages': len(stages),
                       'datasets': len(datasets), 'lists': len(lists), 'aggregates': aggregate_count},
            'features': sorted(features), 'bindingGaps': gaps, 'metadataConflicts': metadata_conflicts,
            'unusedDatasets': sorted(datasets.keys() - dataset_refs),
            'unusedLists': sorted(lists.keys() - list_refs),
            'reviewRequired': ['Policy coverage and business values', 'Expression syntax, types and null semantics',
                               'Child correlation and aggregate multiplicity/empty sets',
                               'Dataset operators, boundaries, overlap and no-match behavior',
                               'Recipient resolution, voting and hierarchy stopping behavior',
                               'Native Excel import, readback and export'],
            'semanticValidationComplete': False, 'nativeSpreadsheetImportVerified': False}
