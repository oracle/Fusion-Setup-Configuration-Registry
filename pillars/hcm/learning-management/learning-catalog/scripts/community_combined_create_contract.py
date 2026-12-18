"""One new community and existing targets; no I/O or execution authority."""
from copy import deepcopy
import csv
import io
import re
import uuid
from pathlib import Path

import community_parent_proposal as P
import community_association_contract as A
import community_create_handoff as H
import community_learning_target as targets

ROOT = 'learningCommunities'
CHILD = A.CHILD
IMPORT_KEY = 'TopicImportKey'
GENERATED = 'fusion_generated'


def generated(request):
    return request.get('parent', {}).get('number_mode') == GENERATED


def initialize(value, *, defer_target_resolution=False):
    """Generate routing identity once; caller persists before external reads."""
    value = deepcopy(value)
    P.require(isinstance(value, dict) and isinstance(value.get('parent'), dict), 'Supply a parent object.')
    P.require(generated(value), 'Initialize only fusion_generated requests.')
    if 'import_key' not in value['parent']:
        value['parent']['import_key'] = 'COM_' + uuid.uuid4().hex
    if defer_target_resolution:
        # Workbook intake validates business selectors. Its resolver must turn
        # titles/discovery into exact owner numbers before normalize can run.
        _parent(value)
        return value
    return normalize(value)


def _parent(value):
    P.require(isinstance(value, dict) and set(value) == {'task', 'parent', 'rows'},
              'Supply task, parent and association rows only.')
    task = value['task']; P.subtype(task)
    parent = value['parent']
    P.require(isinstance(parent, dict), 'Supply a parent object.')
    if generated(value):
        P.require(set(parent) == {'row_id', 'number_mode', 'import_key', 'inputs'},
                  'Generated mode requires row_id, number_mode, persisted import_key and inputs; omit parent numbers and IDs.')
        P.require(isinstance(parent['import_key'], str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', parent['import_key']),
                  'Initialize a stable import key of 1–80 ASCII letters, digits, underscores or hyphens.')
    else:
        P.require(set(parent) == {'row_id', 'number', 'inputs'}, 'Explicit mode requires row_id, number and inputs.')
        P.require(isinstance(parent['number'], str) and re.fullmatch(r'[A-Za-z0-9_-]{1,30}', parent['number']),
                  'New community number must be 1–30 ASCII letters, digits, underscores or hyphens.')
    P.require(isinstance(parent['inputs'], dict), 'Parent inputs must be an object.')
    row = P.normalize({'rows': [{'row_id': parent['row_id'], 'operation': 'create',
                                'inputs': parent['inputs']}]}, task)['rows'][0]
    P.validate_row(row, task)
    return task, parent


def normalize(value):
    task, parent = _parent(value)
    request = {'rows': A.normalize_rows(value['rows'], task, combined_create=True)}
    P.require(all(r['operation'] == 'add' for r in request['rows']), 'Combined creation permits additions only.')
    P.require(all(r['target_task'] not in targets.STAGED_TARGETS for r in request['rows']),
              'Single-DAT creation with Self-paced Learning or an Official Community child is not qualified; use the disclosed staged workbook flow.')
    P.require(all(r['row_id'] != parent['row_id'] for r in request['rows']), 'Parent and child row IDs must be distinct.')
    P.require(any(r['disposition'] == 'include' for r in request['rows']), 'Include at least one association.')
    return {'task': task, 'parent': deepcopy(parent), 'rows': request['rows']}


def shared_import_mapping(loaded):
    """Recognize the reviewed two-key shared LOCAL registration, without fallback."""
    schema, _ = loaded
    section = schema.sections_by_discriminator.get(CHILD)
    if section is None or A.assess_registered_shared_mapping(schema, list(section.attribute_names), 'add') is None:
        return False
    return all(next(a for a in schema.attributes[name] if a.get('AttributeName') == 'learningItemNumber')
               .get('UserKeyAttrNames') == IMPORT_KEY for name in (ROOT, CHILD))


def import_key_roles(shared=False):
    return ((ROOT, 'LOCAL', 'ORA_SURROGATE_KEY'),
            (CHILD, 'LOCAL', 'ORA_SURROGATE_KEY') if shared else
            (CHILD, 'PARENT', 'ORA_PARENT_SURROGATE_KEY'))


def complete_api_mapping(loaded):
    """Prefer API evidence when both user-key mappings are declared."""
    schema, _ = loaded
    for name, role, kind in import_key_roles(shared_import_mapping(loaded)):
        attrs = {a.get('AttributeName'): a for a in schema.attributes[name]}
        key, number = attrs.get(IMPORT_KEY, {}), attrs.get('learningItemNumber', {})
        if not (key.get('AttributeType') == 'ORA_USER_KEY'
                and number.get('AttributeType') == kind and number.get('AttributeMapKeyReferenceType') == role
                and number.get('UserKeyAttrNames') == IMPORT_KEY):
            return False
    return True


def deployment_evidence(loaded, binding, records=None):
    """Match reviewed project evidence without changing raw API metadata."""
    schema, _ = loaded
    matches = [r for r in (records or []) if isinstance(r, dict)
               and binding == {k: r.get(k) for k in ('environment', 'host')}
               and r.get('key') == IMPORT_KEY and r.get('root_id') == str(schema.business_object_id)
               and r.get('child_id') == str(schema.components.get(CHILD, {}).get('BusinessObjectId'))]
    P.require(len(matches) <= 1, 'Ambiguous project deployment evidence.', 'catalog mismatch')
    if not matches:
        return None
    record = matches[0]
    P.require(all(isinstance(record.get(k), str) and record[k].strip() for k in ('source', 'date', 'basis')),
              'Project evidence requires source, date and review basis.', 'catalog mismatch')
    columns = schema.sections_by_discriminator[CHILD].attribute_names
    P.require(all(x in columns for x in ('associationId', 'learningItemNumber', 'learningItemId', 'RestAction')),
              'Deployment evidence does not cover this child template.', 'catalog mismatch')
    for attr in schema.attributes[CHILD]:
        name = attr.get('AttributeName'); role = attr.get('AttributeMapKeyReferenceType')
        expected = {'associationId': 'LOCAL', 'learningItemNumber': 'PARENT', 'learningItemId': None, 'RestAction': None}
        if name in expected:
            P.require(role in (None, '', expected[name]), 'Contradictory child mapping.', 'catalog mismatch')
    return {**deepcopy(record), 'reference': 'decisions/community-import-key-evidence.json',
            'evidence_fingerprint': P.fingerprint(record),
            'current_metadata_fingerprint': A.O.R.loader_fingerprint(*loaded),
            'runtime_acceptance': 'not_asserted_by_mapping_evidence'}


def assess_mapping(loaded, describe, request=None, binding=None, evidence_records=None):
    schema, registration = loaded
    evidence = deployment_evidence(loaded, binding, evidence_records) if request and generated(request) and not complete_api_mapping(loaded) else None
    P.require(registration.get('ObjectType') == 'ADF_REST' and registration.get('BusObjTopDiscriminator') == ROOT
              and str(registration.get('BusinessObjectId')) == str(schema.business_object_id), 'Wrong combined loader registration.', 'catalog mismatch')
    P.require(A.component.component_path(schema, CHILD) == A.ANCESTRY, 'Wrong child ancestry.', 'catalog mismatch')
    for name in (ROOT, CHILD):
        P.require(schema.components[name].get('SupportedActionsCode') in ('MERGE','MERGE_DELETE'),
                  'Both components must support creation.', 'catalog mismatch')
    attrs = schema.attributes[ROOT]
    P.require(len({a['AttributeName'] for a in attrs}) == len(attrs), 'Duplicate parent attribute metadata.', 'catalog mismatch')
    local = [a['AttributeName'] for a in attrs if a.get('AttributeMapKeyReferenceType') == 'LOCAL']
    P.require(local == ['learningItemNumber'], 'Combined staging requires parent LOCAL learningItemNumber.', 'catalog mismatch')
    P.require('learningItemNumber' in schema.sections_by_discriminator[ROOT].attribute_names,
              'Parent create number is absent from template.', 'catalog mismatch')
    mapping = A.assess_registered_add_mapping(schema, list(schema.sections_by_discriminator[CHILD].attribute_names))
    shared = bool(request and generated(request) and shared_import_mapping(loaded))
    P.require(mapping is not None or evidence is not None or shared,
              'Combined staging requires the registered PARENT mapping or the reviewed generated shared LOCAL user-key mapping.', 'catalog mismatch')
    root = A.O.R.resource(describe, ROOT)
    is_generated = request is not None and generated(request)
    if not is_generated:
        key = A.O.R.attributes(root).get('learningItemNumber', {})
        P.require(key.get('allowChanges') in ('inCreate', 'always') and key.get('updatable') is not False,
                  'Parent number is not affirmatively writable on create.', 'catalog mismatch')
    child = A.resource(describe)
    P.require(isinstance(child, dict) and A.method_supported(child, 'add'), 'Nested child POST is not advertised.', 'catalog mismatch')
    target = A.O.R.attributes(child).get('learningItemId', {})
    P.require(target.get('updatable') is True and target.get('allowChanges') != 'never', 'Target ID is not writable.', 'catalog mismatch')
    if request:
        parent_dates = {P.FIELDS[k]: v for k, v in request['parent']['inputs'].items() if k in ('featured_start', 'featured_end')}
        assess_date_fields(parent_dates, ROOT, loaded, describe)
    extra = assess_import_key(loaded, describe, request, evidence) if is_generated else {}
    return {'mode': 'nested_parent_post', 'parent_key': 'learningItemNumber', 'child_parent_key': 'learningItemNumber',
            'target_key': 'learningItemId', 'metadata_fingerprint': A.O.R.loader_fingerprint(*loaded),
            'source': 'references/combined-community-create-contract.md', 'deployed_nested_create_verified': False, **extra}


def assess_import_key(loaded, describe, request, evidence=None):
    schema, _ = loaded
    normalize(request)
    root = A.O.R.resource(describe, ROOT)
    P.require(A.method_supported(root, 'add'), 'Parent POST is not advertised.', 'catalog mismatch')
    limits = {}
    shared = shared_import_mapping(loaded)
    for name, role, kind in import_key_roles(shared):
        attrs = schema.attributes[name]
        by_name = {a.get('AttributeName'): a for a in attrs}
        columns = list(schema.sections_by_discriminator[name].attribute_names)
        P.require(len(by_name) == len(attrs) and len(columns) == len(set(columns)), 'Duplicate registered columns.', 'catalog mismatch')
        key = by_name.get(IMPORT_KEY, {})
        number = by_name.get('learningItemNumber', {})
        P.require(columns.count(IMPORT_KEY) == 1, 'TopicImportKey must occur once in each template.', 'catalog mismatch')
        complete = (key.get('AttributeType') == 'ORA_USER_KEY'
                    and number.get('AttributeType') == kind
                    and number.get('AttributeMapKeyReferenceType') == role
                    and number.get('UserKeyAttrNames') == IMPORT_KEY)
        P.require(complete or evidence is not None, 'User-key mapping requires complete API metadata or scoped deployment evidence.', 'catalog mismatch')
        for field, expected in (('AttributeType', kind), ('AttributeMapKeyReferenceType', role), ('UserKeyAttrNames', IMPORT_KEY)):
            P.require(number.get(field) in (None, '', expected), 'Contradictory parent user-key mapping.', 'catalog mismatch')
        P.require(key.get('AttributeType') in (None, 'ORA_USER_KEY') and key.get('AttributeMapKeyReferenceType') in (None, ''),
                  'Contradictory import-key role.', 'catalog mismatch')
        P.require(key.get('IncludeInPayload') not in (True, 'Y', 'true') and key.get('ExcludeInPayload') not in (False, 'N', 'false'),
                  'Import key must be excluded from the REST payload.', 'catalog mismatch')
        resource = root if name == ROOT else A.resource(describe)
        P.require(IMPORT_KEY not in A.O.R.attributes(resource), 'Import key must be loader-only.', 'catalog mismatch')
        limit = key.get('DataLength')
        if limit is not None:
            P.require(str(limit).isascii() and str(limit).isdecimal() and int(limit) > 0,
                      'Invalid registered import-key length.', 'catalog mismatch')
            P.require(len(request['parent']['import_key']) <= int(limit), 'Import key exceeds registered length.', 'catalog mismatch')
            limits[name] = int(limit)
        else:
            # An omitted length is not an omitted relationship mapping.
            limits[name] = None
    local = [a['AttributeName'] for a in schema.attributes[CHILD] if a.get('AttributeMapKeyReferenceType') == 'LOCAL']
    P.require(local == (['learningItemNumber'] if shared else ['associationId'])
              or not schema.attributes[CHILD] and evidence is not None,
              'Preserve the assessed child LOCAL mapping.', 'catalog mismatch')
    return {'number_mode': GENERATED, 'import_key_column': IMPORT_KEY, 'import_key_limits': limits,
            'user_key_mappings': {ROOT: IMPORT_KEY, CHILD: IMPORT_KEY}, 'deployment_evidence': evidence,
            'registration_shape': 'shared_local_parent_user_keys' if shared else 'separate_parent_key',
            'payload_exclusion_verification': 'Registered user-key roles; deployed serialization acceptance pending'}


def child_feature_fields(row):
    return {dst: row[src] for src, dst in (('featured_start', 'featuredStartDate'),
            ('featured_end', 'featuredEndDate')) if src in row}


def assess_child_features(row, task, loaded, describe):
    fields = child_feature_fields(row)
    if not fields:
        return fields
    schema, _ = loaded
    result = A.component.assess(task, A.ANCESTRY, 'create', fields, describe, schema)
    P.require(not result['errors'], '; '.join(x['message'] for x in result['errors']), 'catalog mismatch')
    assess_date_fields(fields, CHILD, loaded, describe)
    return fields


def assess_date_fields(fields, discriminator, loaded, describe):
    schema, _ = loaded
    resource = A.resource(describe) if discriminator == CHILD else A.O.R.resource(describe, ROOT)
    attrs = A.O.R.attributes(resource)
    for name, value in fields.items():
        matches = [a for a in schema.attributes[discriminator] if a.get('AttributeName') == name]
        P.require(len(matches) == 1 and attrs.get(name, {}).get('allowChanges') in (None, 'always', 'inCreate'),
                  'Featuring field needs unique registration and create-time write support.', 'catalog mismatch')
        attr = matches[0]
        P.require(attr.get('IncludeInPayload') not in (False, 'N', 'false')
                  and attr.get('ExcludeInPayload') not in (True, 'Y', 'true'),
                  'Featuring field is excluded from payload.', 'catalog mismatch')
        limit = attr.get('DataLength')
        if limit is not None:
            P.require(str(limit).isascii() and str(limit).isdecimal() and int(limit) > 0
                      and len(value) <= int(limit), 'Invalid or exceeded featuring field length.', 'catalog mismatch')
    return fields


def serialize(parent_fields, targets, child_features=None):
    route = IMPORT_KEY if IMPORT_KEY in parent_fields else 'learningItemNumber'
    P.require(parent_fields.get('RestAction') == 'POST' and parent_fields.get(route), 'New-parent POST routing key required.')
    if route == IMPORT_KEY:
        P.require(not {'learningItemNumber', 'learningItemId', 'associationId'} & parent_fields.keys(), 'Generated parent must omit business identities.')
    P.require(targets and len({str(t['learningItemId']) for t in targets}) == len(targets), 'Unique existing targets required.')
    loader = H.shared('combined_loader_serializer', 'core/data-loader/scripts/upload_and_initiate.py')
    def section(name, rows):
        stream = io.StringIO(newline=''); writer = csv.writer(stream)
        columns = list(dict.fromkeys(k for r in rows for k in r))
        writer.writerow(columns); writer.writerows([r.get(k, '') for k in columns] for r in rows)
        return loader._csv_to_dat(Path(name+'.csv'), stream.getvalue().encode(), discriminator=name)
    child_features = [{} for _ in targets] if child_features is None else child_features
    P.require(len(child_features) == len(targets) and all(set(f) <= {'featuredStartDate', 'featuredEndDate'} for f in child_features), 'Child dates must match the resolved targets.')
    children = [{route: parent_fields[route],
                 'learningItemId': str(t['learningItemId']), 'RestAction': 'POST', **f} for t, f in zip(targets, child_features)]
    return section(ROOT, [parent_fields]).rstrip(b'\r\n') + b'\n' + section(CHILD, children)


def validate_dat(content, parent_fields, targets, child_features=None):
    """Bind every column, row and value to the resolved graph and real converter."""
    P.require(isinstance(content, bytes) and content == serialize(parent_fields, targets, child_features),
              'Combined DAT differs from the resolved parent and ordered targets.', 'input_validation')
