"""Offline inspection of an APEX VILT export; no SQL execution or publication."""
import json
import re
from instructor_vilt_contract import RESOURCE, CHILD, DERIVED_REFERENCES, require, identifier

def inspect_override(payload):
    """Inspect authoring evidence only; an export never authorizes a live load."""
    require(isinstance(payload, dict) and isinstance(payload.get('jsonPayload'), dict),
            'Use the generated APEX JSON containing jsonPayload')
    nodes, overrides = {}, {}
    for name in (RESOURCE, CHILD):
        rows = payload['jsonPayload'].get(name)
        require(isinstance(rows, list) and len(rows) == 1 and isinstance(rows[0], dict),
                'APEX export must contain one ' + name + ' component')
        node = rows[0].get('hrc_dl_business_objects')
        require(isinstance(node, dict) and node.get('bus_obj_file_discriminator') == name
                and node.get('bus_obj_top_discriminator') == RESOURCE
                and node.get('object_type') == 'ADF_REST'
                and node.get('rest_context') == 'ORA_HCM_REST'
                and node.get('rest_top_resource') == RESOURCE
                and node.get('rest_child_resource') == name,
                'APEX component identity or resource differs: ' + name)
        identifier(node.get('business_object_id'))
        try:
            override = json.loads(node.get('metadata_override', ''))
        except (TypeError, ValueError) as error:
            raise ValueError('Malformed APEX metadata_override: ' + name) from error
        require(isinstance(override, dict), 'APEX metadata_override must be an object')
        nodes[name], overrides[name] = node, override
    root, child = overrides[RESOURCE], overrides[CHILD]
    require(nodes[RESOURCE].get('parent_business_object_id') is None
            and nodes[CHILD].get('parent_business_object_id') == nodes[RESOURCE]['business_object_id']
            and nodes[CHILD].get('parent_bus_obj_file_discriminator') == RESOURCE
            and nodes[CHILD]['business_object_id'] != nodes[RESOURCE]['business_object_id'],
            'APEX child must belong to the exported instructor root')
    require(root.get('SurrogateId') == 'instructorNumber'
            and child.get('ParentId') == 'instructorNumber'
            and child.get('SurrogateId') == 'instructorProviderAccountNumber',
            'APEX instructor parent or association-number routing differs')
    foreign = child.get('foreignKeys')
    require(isinstance(foreign, list) and len(foreign) == 2
            and all(isinstance(item, dict) for item in foreign),
            'Expected exactly the instructor and provider-account foreign keys')
    expected = {'instructorId': {'instructorNumber'},
                'providerAccountId': {'providerAccountNumber', 'providerType'}}
    mappings = {}
    for item in foreign:
        name = item.get('AttributeName')
        require(name in expected and name not in mappings, 'Unexpected or duplicate VILT foreign key')
        key_sets = item.get('UserKeySets')
        require(isinstance(key_sets, list) and len(key_sets) == 1 and isinstance(key_sets[0], dict),
                'Expected one unambiguous user-key set per VILT reference')
        key_set = key_sets[0]
        raw = key_set.get('UserKeyAttributes')
        require(isinstance(raw, str), 'Foreign-key user attributes must be a comma-separated string')
        attrs = [value.strip() for value in raw.split(',')]
        require(type(key_set.get('UserKeySet')) is int and key_set['UserKeySet'] == 0
                and len(attrs) == len(set(attrs)) and set(attrs) == expected[name],
                'VILT reference user-key attributes differ: ' + name)
        query = key_set.get('UserKeyQuery')
        require(isinstance(query, str) and query.strip(), 'Missing derivation query: ' + name)
        binds = set(re.findall(r':([A-Za-z][A-Za-z0-9_]*)', query))
        require(binds == expected[name], 'Derivation bind names differ from user-key attributes: ' + name)
        mappings[name] = {'userKeyAttributes': attrs, 'queryPresent': True,
                          'queryExecutionVerified': False}
    return {'status': 'override_structure_verified',
            'businessObjectIds': {name: nodes[name]['business_object_id'] for name in nodes},
            'mappings': mappings, 'requiredSourceFields': sorted(set().union(*expected.values())),
            'targetPublicationVerified': False, 'executionAuthorized': False,
            'remainingChecks': ['Verify deployed loader derivation and payload-exclusion behavior',
                                'Include providerType in the loader-derived source contract',
                                'Validate lookup results in the target and complete approved live acceptance']}
