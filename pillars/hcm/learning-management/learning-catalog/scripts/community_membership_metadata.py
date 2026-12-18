"""Read-only Community membership registration discovery. Never enables mutation."""
import argparse
from datetime import datetime, timezone
import json
from pathlib import Path

import community_parent_operations as O
import community_association_workflow as W
from community_parent_proposal import require

OPERATIONS = {
    'add_manager': ('userAccess', 'POST', ('userAccessPersonId', 'userAccessType')),
    'add_member': ('membershipCriteria', 'POST', ('membershipCriteriaType', 'membershipCriteriaTypeId', 'membershipType')),
    'change_member_type': ('userAccess', 'PATCH', ('userAccessNumber', 'userAccessType')),
    'remove_manager': ('userAccess', 'PATCH', ('userAccessNumber', 'userAccessStatus', 'userAccessStatusChangeType')),
    'remove_member': ('userAccess', 'PATCH', ('userAccessNumber', 'userAccessStatus', 'userAccessStatusChangeType')),
    'approve_request': ('userAccess', None, ()),
    'reject_request': ('userAccess', None, ()),
}
ATTR_KEYS = ('AttributeName', 'AttributeMapKeyReferenceType', 'UserKeyAttrNames',
             'ParentAttributeName', 'DataLength', 'RequiredFlag', 'MandatoryFlag',
             'MandatoryStatusCode', 'LookupName', 'UserKeyListCountNew', 'AttributeMapUserKey',
             'AttributeMapKeyReference', 'ReferenceIntObjName', 'AttributeType',
             'AttributeDataType', 'AttributeDatatype', 'DataType', 'NumberPrecision',
             'MandatoryStatus', 'IntKeySupported', 'HiddenAttr', 'AttributeMapName', 'AttributeMapValue')


def objects(value, label):
    require(isinstance(value, (list, tuple)) and all(isinstance(v, dict) for v in value),
            label+' must be a collection of objects.', 'catalog mismatch')
    return value


def canonical_component(component):
    """Sort unordered metadata collections; preserve the DAT column order."""
    from copy import deepcopy
    result = deepcopy(component)
    for key, name in (('attributes', 'AttributeName'), ('describe_attributes', 'name')):
        result[key] = sorted(result[key], key=lambda a: a[name])
    for key in ('collection_methods', 'item_methods', 'issues'):
        result[key] = sorted(result[key])
    result['key_candidates'] = {k: sorted(v) for k, v in result['key_candidates'].items()}
    return result


def changed_paths(before, after, path=''):
    """Report field paths only; never include person or metadata values."""
    if isinstance(before, dict) and isinstance(after, dict):
        return [p for key in sorted(set(before) | set(after))
                for p in (changed_paths(before[key], after[key], path+'.'+key)
                          if key in before and key in after else [path+'.'+key])]
    if isinstance(before, list) and isinstance(after, list) and len(before) == len(after):
        return [p for i, (left, right) in enumerate(zip(before, after))
                for p in changed_paths(left, right, path+'['+str(i)+']')]
    return [] if before == after else [path.lstrip('.')]


def assess(schema, registration, describe):
    require(isinstance(registration, dict) and isinstance(describe, dict), 'Malformed metadata response.', 'catalog mismatch')
    require(all(isinstance(getattr(schema, k, None), dict) for k in
                ('components', 'sections_by_discriminator', 'attributes')) and
                getattr(schema, 'business_object_id', None) is not None,
            'Incomplete loader schema.', 'catalog mismatch')
    require(registration.get('ObjectType') == 'ADF_REST' and
            registration.get('BusObjTopDiscriminator') == 'learningCommunities' and
            str(registration.get('BusinessObjectId')) == str(schema.business_object_id),
            'Unexpected Community loader registration.', 'catalog mismatch')
    root = O.R.resource(describe, 'learningCommunities')
    require(isinstance(root, dict), 'Malformed Community Describe root.', 'catalog mismatch')
    children = root.get('children', {})
    require(isinstance(children, dict), 'Malformed Describe children.', 'catalog mismatch')
    components = {}
    for name in ('userAccess', 'membershipCriteria', 'memberGroup', 'personAttachment'):
        owner_children = children
        if name == 'personAttachment':
            owner_children = children.get('membershipCriteria', {}).get('children', {})
            require(isinstance(owner_children, dict), 'Malformed criterion Describe children.', 'catalog mismatch')
        child = owner_children.get(name, {})
        require(isinstance(child, dict), 'Malformed Describe child: '+name, 'catalog mismatch')
        component = schema.components.get(name)
        require(component is None or isinstance(component, dict), 'Malformed registered component.', 'catalog mismatch')
        section = schema.sections_by_discriminator.get(name)
        columns = getattr(section, 'attribute_names', [])
        require(isinstance(columns, (list, tuple)) and all(isinstance(c, str) and c for c in columns),
                'Malformed template columns.', 'catalog mismatch')
        attributes = objects(schema.attributes.get(name, ()), 'Registered attributes')
        described = objects(child.get('attributes', []), 'Describe attributes')
        issues = []
        if name not in owner_children: issues.append('Missing Describe child: '+name)
        if section is None: issues.append('Missing DAT template section: '+name)
        if len(columns) != len(set(columns)): issues.append('Duplicate template columns')
        for label, entries, key in (('registered', attributes, 'AttributeName'), ('Describe', described, 'name')):
            names = [a.get(key) for a in entries]
            require(all(isinstance(n, str) and n for n in names), 'Malformed '+label+' attribute name.', 'catalog mismatch')
            if len(names) != len(set(names)): issues.append('Duplicate '+label+' attributes')
        mandatory_known = bool(attributes) and all(any(a.get(k) is not None for k in ('MandatoryStatusCode', 'RequiredFlag', 'MandatoryFlag')) for a in attributes)
        if not mandatory_known: issues.append('Required-field metadata unavailable or incomplete')
        keys = {kind: [a['AttributeName'] for a in attributes if a.get('AttributeMapKeyReferenceType') == kind]
                for kind in ('PARENT', 'LOCAL')}
        if not keys['PARENT']: issues.append('No explicit PARENT key metadata')
        if not keys['LOCAL']: issues.append('No explicit LOCAL key metadata')
        methods = {}
        for scope in ('collection', 'item'):
            value = child.get(scope, {})
            require(isinstance(value, dict), 'Malformed Describe action scope.', 'catalog mismatch')
            methods[scope] = [a.get('method') for a in objects(value.get('actions', []), 'Describe actions')]
            require(all(isinstance(m, str) for m in methods[scope]), 'Malformed Describe method.', 'catalog mismatch')
        components[name] = {
            'registered': component is not None,
            'identity': {k: (component or {}).get(k) for k in
                         ('BusinessObjectId', 'BusObjFileDiscriminator', 'ParentBusinessObjectId')},
            'parent': (component or {}).get('ParentBusObjFileDiscriminator'),
            'supported_actions': (component or {}).get('SupportedActionsCode'),
            'template_columns': list(columns), 'key_candidates': keys,
            'required_field_metadata_available': mandatory_known, 'issues': issues,
            'attributes': [{k: a.get(k) for k in ATTR_KEYS if k in a} for a in attributes],
            'describe_attributes': [{k: a.get(k) for k in ('name', 'type', 'updatable', 'allowChanges', 'mandatory', 'lov') if k in a}
                                    for a in described],
            'collection_methods': methods['collection'], 'item_methods': methods['item'],
        }
    components = {name: canonical_component(c) for name, c in components.items()}
    parent_keys = [{k: a.get(k) for k in ATTR_KEYS if k in a}
                   for a in objects(schema.attributes.get('learningCommunities', ()), 'Parent attributes')
                   if a.get('AttributeMapKeyReferenceType') or a.get('AttributeName') == 'learningItemNumber']
    parent_keys.sort(key=lambda a: a['AttributeName'])
    contracts = {op: {'version': 1, 'business_object_id': str(schema.business_object_id),
                     'object_type': registration['ObjectType'],
                     'discriminator': registration['BusObjTopDiscriminator'],
                     'operation': op, 'parent_keys': parent_keys, 'component': components[name]}
                 for op, (name, _, _) in OPERATIONS.items()}
    operations = {}
    for operation, (name, method, fields) in OPERATIONS.items():
        c = components[name]; gaps = list(c['issues'])
        if c['supported_actions'] not in ('MERGE', 'MERGE_DELETE'):
            gaps.append('Registered MERGE support is unconfirmed')
        if not c['registered']: gaps.append('Missing loader component: '+name)
        if c['parent'] != 'learningCommunities': gaps.append('Unverified direct parent ancestry')
        missing = sorted(set(fields) - set(c['template_columns']))
        if missing: gaps.append('Missing template fields: '+', '.join(missing))
        attribute_names = [a.get('AttributeName') for a in c['attributes']]
        described = {a['name']: a for a in c['describe_attributes']}
        for field in fields:
            if attribute_names.count(field) != 1: gaps.append('Missing or ambiguous registered field: '+field)
            attr = described.get(field)
            if attr is None: gaps.append('Missing described field: '+field)
            elif field not in ('userAccessNumber',) and (attr.get('updatable') is not True or
                    attr.get('allowChanges') not in (None, 'always', 'inCreate' if method == 'POST' else 'inUpdate')):
                gaps.append('Field writability unconfirmed: '+field)
        if method and method not in c['collection_methods' if method == 'POST' else 'item_methods']:
            gaps.append('Describe does not advertise '+method)
        if not method: gaps.append('Pending-request transition method and payload are unconfirmed')
        if operation in ('remove_member', 'remove_manager'):
            if 'effectiveOf' not in c['template_columns'] or attribute_names.count('effectiveOf') != 1:
                gaps.append('Missing registered userAccess effectiveOf header; enable Is Effective Date, publish and reconcile')
        if operation == 'remove_member':
            if c['key_candidates'] != {'PARENT':['learningItemNumber'], 'LOCAL':['userAccessNumber']}:
                gaps.append('Exact userAccess parent/local key mapping is unresolved')
            if method != 'PATCH' or method not in c['item_methods']:
                gaps.append('userAccess PATCH method is not confirmed')
            gaps.append('Exact active member assignment, identity and community must be freshly confirmed')
            gaps.append('UI withdrawal transition and preservation of other roles require live acceptance')
            gaps.append('Current operator must be an active manager and pass Core/Fusion write-privilege checks')
        elif operation == 'remove_manager':
            if c['key_candidates'] != {'PARENT':['learningItemNumber'], 'LOCAL':['userAccessNumber']}:
                gaps.append('Exact direct parent/local manager key mapping is unresolved')
            if method != 'PATCH' or method not in c['item_methods']:
                gaps.append('Manager userAccess PATCH method is not confirmed')
            gaps.append('Selected manager must be one direct active assignment and another active manager must remain')
            gaps.append('Exact active manager assignment and current operator manager/write access must be confirmed')
            gaps.append('At least one other active manager must remain; verify this after the withdrawal')
        else:
            gaps.append('Exact parent/local key mapping, operation access and state-transition contract require review')
        if operation == 'add_member':
            gaps.append('Person-method deployed mapping and processing completion require confirmation; source identity and enums are documented')
        operations[operation] = {'status': 'blocked', 'component': name, 'gaps': gaps}
    return {'status': 'discovery_complete', 'business_object': 'learningCommunities',
            'components': components, 'operations': operations, 'mutation_ready': False,
            'metadata_contracts': contracts,
            'metadata_fingerprint': O.R.fingerprint(contracts)}


def discover(project, task, factory=O.LiveProvider):
    reads = factory(project, task=task)
    binding = W.binding(Path(project).resolve(), reads)
    schema, registration = reads.loader()
    result = assess(schema, registration, reads.get(O.R.ROOT+'/describe'))
    from community_group_membership_contract import assess as group_capability
    result['group_capabilities'] = {mode: group_capability(result, mode) for mode in ('Once', 'Continuous')}
    from community_selection_contract import matrix as selection_capabilities
    result['selection_capabilities'] = selection_capabilities(result)
    require(W.binding(Path(project).resolve(), reads) == binding, 'Project Run Book changed during discovery.', 'catalog mismatch')
    result.update(task=task, environment=reads.environment, binding=binding,
                  checked_at=datetime.now(timezone.utc).isoformat(), external_mutations=False)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--project-root', type=Path, required=True)
    parser.add_argument('--task', choices=tuple(O.R.TASKS), required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    project = args.project_root.resolve(); output = args.output.resolve()
    try:
        require(project.is_relative_to(O.R.REPO/'project') and output.is_relative_to(project)
                and not args.output.is_symlink() and not output.exists(), 'Use a new project output path.')
        result = discover(project, args.task)
        output.parent.mkdir(parents=True, exist_ok=True)
        W.save(output, result)
        W.record_run(project, 'membership_metadata', result['status'], [str(output)])
        print(json.dumps({'status': result['status'], 'output': str(output), 'mutation_ready': False}))
        return 0
    except (ValueError, OSError) as exc:
        failure = getattr(exc, 'failure_class', 'artifact persistence' if isinstance(exc, OSError) else 'catalog mismatch')
        if project.is_relative_to(O.R.REPO/'project') and (project/'state/project-state.json').is_file():
            W.record_run(project, 'membership_metadata', 'blocked', [], failure,
                         'Membership metadata discovery failed; resume through the owning core workflow.')
        print(json.dumps({'status': 'blocked', 'failure_class': failure,
                          'message': 'Membership discovery failed; no mutation or preview was performed.'}))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
