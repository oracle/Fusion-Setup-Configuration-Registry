"""Pure association intake, capability, serialization and response contracts."""
from copy import deepcopy
from datetime import date
import csv
import io
import re
from community_parent_proposal import require, fingerprint, subtype
import community_parent_operations as O
import catalog_component_contract as component
import community_learning_target as targets

CHILD = 'communityLearningCatalogItems'
ANCESTRY = 'learningCommunities/' + CHILD
TARGETS = frozenset(targets.TARGETS)


def normalize(request):
    require(isinstance(request, dict) and set(request) == {'task', 'parent', 'rows'}, 'Use task, parent and rows only.')
    subtype(request['task'])
    selector(request['parent'])
    result = deepcopy(request)
    result['rows'] = normalize_rows(request['rows'], request['task'])
    return result


def normalize_rows(rows, task, combined_create=False):
    """Validate target intent without fabricating an existing parent selector."""
    subtype(task)
    require(isinstance(rows, list) and 0 < len(rows) <= 100, 'Supply 1–100 association rows.')
    result = deepcopy(rows)
    ids = set()
    pairs = set()
    for row in result:
        require(isinstance(row, dict) and set(row) <= {'row_id','operation','target_task','target','disposition','featured_start','featured_end','add_by'}, 'Unknown association row fields.')
        require(isinstance(row.get('row_id'), str) and re.fullmatch(r'[A-Za-z0-9_-]{1,80}', row['row_id']) and row['row_id'] not in ids, 'Unique stable row_id required.')
        ids.add(row['row_id'])
        require(row.get('operation') in ('add','remove','feature'), 'Only association add/remove/feature supported; no root deletion.')
        if 'add_by' in row:
            require(row['operation'] == 'add' and not combined_create
                    and row['add_by'] in ('id', 'number'),
                    'add_by supports id or number for existing-parent additions only.')
        dates = {k: row[k] for k in ('featured_start', 'featured_end') if k in row}
        if row['operation'] == 'feature' or (combined_create and row['operation'] == 'add'):
            require(row['operation'] != 'feature' or bool(dates), 'Feature requires at least one explicit date.')
            for value in dates.values():
                require(isinstance(value, str) and bool(re.fullmatch(r'\d{4}-\d{2}-\d{2}', value)), 'Featured dates require YYYY-MM-DD; clearing is unsupported.')
                date.fromisoformat(value)
            if combined_create:
                start, end = dates.get('featured_start'), dates.get('featured_end')
                require(not end or bool(start), 'New association featured end requires start.')
                require(not (start and end) or start <= end, 'Featured start must not follow end.')
        else:
            require(not dates, 'Featured dates require a separate feature operation.')
        require(row.get('target_task') in TARGETS, 'Unsupported target owner.')
        targets.compatible(task, row['target_task'])
        selector(row.get('target'))
        row.setdefault('disposition', 'include')
        require(row['disposition'] in ('include','defer','exclude'), 'Invalid disposition.')
        pair = fingerprint({'task':row['target_task'], 'target':row['target']})
        require(pair not in pairs, 'Duplicate or contradictory target rows; consolidate intent.')
        pairs.add(pair)
    return result


def selector(value):
    require(isinstance(value, dict) and len(value) == 1 and set(value) <= {'number','id'}, 'Select exact number or ID; resolve ambiguous titles through the owner first.')
    text = next(iter(value.values()))
    require(isinstance(text, str) and bool(re.fullmatch(r'[A-Za-z0-9_-]{1,80}', text)), 'Invalid identity selector.')
    if 'id' in value:
        require(text.isascii() and text.isdecimal(), 'ID must be decimal text.')


def resource(describe):
    return O.R.resource(describe, 'learningCommunities').get('children', {}).get(CHILD)


def method_supported(child, operation):
    scope, method = ('collection','POST') if operation == 'add' else ('item','PATCH' if operation == 'feature' else 'DELETE')
    return any(x.get('method') == method and not x.get('header') for x in child.get(scope, {}).get('actions', []))


def proof(request, value, provider):
    return (isinstance(value, dict) and O.access.validate_envelope(request, value)
            and value.get('provider') == provider and bool(value.get('source')))



def assess_registered_add_mapping(schema, names):
    """Use the source-reviewed orphan-child mapping, not an owner assertion."""
    rows = schema.attributes.get(CHILD, ())
    attrs = {row.get('AttributeName'): row for row in rows}
    require(len(attrs) == len(rows), 'Duplicate child attribute metadata.', 'catalog mismatch')
    parent_columns = [name for name, row in attrs.items()
                      if row.get('AttributeMapKeyReferenceType') == 'PARENT']
    if parent_columns != ['learningItemNumber']:
        return None
    required = ('learningItemNumber', 'learningItemId', 'RestAction')
    if not all(name in names and name in attrs for name in required):
        return None
    if any(attrs[name].get('AttributeMapKeyReferenceType') not in (None, '')
           for name in ('learningItemId', 'RestAction')):
        return None
    return {'operation':'add', 'child_only':True, 'parent_unchanged':True,
            'parent_key':'learningItemNumber', 'target_key':'learningItemId',
            'columns':{'parent':'learningItemNumber','target':'learningItemId','action':'RestAction'},
            'assessment':'current_registered_parent_key',
            'source':'references/association-loader-mapping.md',
            'runtime_mapping_verified':False}

def assess_registered_shared_mapping(schema, names, operation):
    """Recognize the reviewed ParentCommunityNumber/LOCAL child-key contract.

    Public metadata flattens parent user keys. The maintained registration/source
    contract supplies their semantics; matching fields alone do not prove a load.
    """
    for section in ('learningCommunities', CHILD):
        rows = schema.attributes.get(section, ())
        attrs = {a.get('AttributeName'): a for a in rows}
        require(len(attrs) == len(rows), 'Duplicate key metadata.', 'catalog mismatch')
        template = schema.sections_by_discriminator.get(section)
        needed = {'learningItemNumber', 'ParentCommunityNumber', 'TopicImportKey'}
        if template is None or not needed.issubset(template.attribute_names) or not needed.issubset(attrs):
            return None
        key = attrs['learningItemNumber']
        if (key.get('AttributeMapKeyReferenceType') != 'LOCAL'
                or key.get('AttributeType') != 'ORA_SURROGATE_KEY'
                or str(key.get('UserKeyListCountNew')) != '2'
                or [a.get('AttributeName') for a in rows
                    if a.get('AttributeMapKeyReferenceType') in ('LOCAL', 'PARENT')] != ['learningItemNumber']):
            return None
        if any(attrs[n].get('AttributeType') != 'ORA_USER_KEY'
               or attrs[n].get('AttributeMapKeyReferenceType') not in (None, '')
               for n in ('ParentCommunityNumber', 'TopicImportKey')):
            return None
    columns = {'parent': 'ParentCommunityNumber',
               'target': 'learningItemId' if operation == 'add' else 'learningItemNumber',
               'action': 'RestAction'}
    if operation == 'remove':
        columns['effective'] = 'effectiveOf'
    if not all(n in names and n in attrs for n in columns.values()):
        return None
    if any(attrs[n].get('AttributeMapKeyReferenceType') not in (None, '')
           for n in columns.values() if n != 'learningItemNumber'):
        return None
    return {'operation': operation, 'child_only': True, 'parent_unchanged': True,
            'parent_key': 'learningItemNumber', 'target_key': columns['target'],
            'columns': columns, 'assessment': 'registered_shared_local_parent_user_key',
            'source': 'references/association-loader-mapping.md',
            'runtime_mapping_verified': False,
            **({'effective_mode': 'RangeMode=DELETE_CHANGES', 'effective_header_only': True}
               if operation == 'remove' else {})}


def route(request, describe, loaded, evidence):
    """Prefer proven child loader mapping; never invent parent linkage."""
    require(not (evidence.get('association_loader_mapping') is not None and evidence.get('association_loader_unavailable') is not None), 'Contradictory loader capability evidence.', 'catalog mismatch')
    child = resource(describe)
    operation = request['association_operation']
    require(isinstance(child, dict) and method_supported(child, operation), 'Canonical Describe does not support this association operation.', 'catalog mismatch')
    if operation == 'add':
        attrs = O.R.attributes(child)
        target_attribute = 'learningItemNumber' if request['inputs'].get('add_by') == 'number' else 'learningItemId'
        attr = attrs.get(target_attribute, {})
        require(attr.get('updatable') is not False and attr.get('creatable') is not False and attr.get('allowChanges') != 'never'
                and (attr.get('updatable') is True or attr.get('allowChanges') in ('always','inCreate')), 'Selected target identity is not affirmatively writable on create.', 'catalog mismatch')
        if target_attribute == 'learningItemNumber':
            # Number input is supported by the child create implementation.
            # Require distinct parent transport: the legacy PARENT number column
            # cannot also carry the child's catalog number.
            require(not evidence.get('association_loader_mapping')
                    and not evidence.get('association_loader_unavailable'),
                    'Number addition requires the reviewed shared-key Data Loader mapping.', 'catalog mismatch')
            schema, registration = loaded
            require(registration.get('ObjectType') == 'ADF_REST'
                    and registration.get('BusObjTopDiscriminator') == 'learningCommunities'
                    and str(registration.get('BusinessObjectId')) == str(schema.business_object_id),
                    'Wrong loader registration.', 'catalog mismatch')
            require(component.component_path(schema, CHILD) == ANCESTRY,
                    'Wrong association ancestry.', 'catalog mismatch')
            section = schema.sections_by_discriminator.get(CHILD)
            require(section is not None and schema.components[CHILD].get('SupportedActionsCode') in ('MERGE','MERGE_DELETE'),
                    'Number addition needs a registered MERGE template.', 'catalog mismatch')
            names = list(section.attribute_names)
            require(len(names) == len(set(names)), 'Duplicate association template columns.', 'catalog mismatch')
            mapping = assess_registered_shared_mapping(schema, names, 'add')
            require(mapping is not None, 'Number addition requires separate ParentCommunityNumber and LOCAL learningItemNumber.', 'catalog mismatch')
            mapping['target_key'] = mapping['columns']['target'] = 'learningItemNumber'
            mapping['assessment'] = 'registered_shared_local_number_add'
            return {'route':'data_loader', 'metadata_fingerprint':O.R.loader_fingerprint(*loaded),
                    'mapping':mapping, 'reason':None, 'basis':'registered_keys_and_reviewed_loader_source'}
    schema, registration = loaded
    require(registration.get('ObjectType') == 'ADF_REST' and registration.get('BusObjTopDiscriminator') == 'learningCommunities'
            and str(registration.get('BusinessObjectId')) == str(schema.business_object_id), 'Wrong loader registration.', 'catalog mismatch')
    digest = O.R.loader_fingerprint(*loaded)
    if operation == 'feature':
        require(not evidence.get('association_loader_unavailable') and not evidence.get('association_loader_mapping'),
                'Feature uses only the reviewed registered shared-key mapping; contradictory or supplied alternate mapping is unsupported.', 'catalog mismatch')
        require(component.component_path(schema, CHILD) == ANCESTRY, 'Wrong association ancestry.', 'catalog mismatch')
        section = schema.sections_by_discriminator.get(CHILD)
        require(section is not None and schema.components[CHILD].get('SupportedActionsCode') in ('MERGE','MERGE_DELETE'),
                'Association PATCH needs a registered MERGE template.', 'catalog mismatch')
        names = list(section.attribute_names)
        require(len(names) == len(set(names)), 'Duplicate association template columns.', 'catalog mismatch')
        mapping = assess_registered_shared_mapping(schema, names, 'remove')
        require(mapping is not None, 'Feature needs the reviewed parent user key and LOCAL target-number mapping.', 'catalog mismatch')
        mapping.update(operation='feature', effective_mode='RangeMode=UPDATE')
        fields = {dst: request['inputs'][src] for src,dst in
                  (('featured_start','featuredStartDate'),('featured_end','featuredEndDate')) if src in request['inputs']}
        result = component.assess(request['task'], ANCESTRY, 'update', fields, describe, schema)
        require(not result['errors'], '; '.join(x['message'] for x in result['errors']), 'catalog mismatch')
        attrs = O.R.attributes(child)
        registered = schema.attributes.get(CHILD, ())
        for field,value in fields.items():
            matches = [a for a in registered if a.get('AttributeName') == field]
            require(len(matches) == 1 and attrs[field].get('updatable') is True
                    and attrs[field].get('allowChanges') in (None,'always','inUpdate'),
                    'Featured field must be uniquely registered and updateable.', 'catalog mismatch')
            limit = matches[0].get('DataLength')
            require(not limit or len(value) <= int(limit), 'Featured date exceeds registered length.')
        return {'route':'data_loader','metadata_fingerprint':digest,'mapping':mapping,
                'reason':None,'basis':'registered_keys_and_reviewed_loader_source'}
    candidates = [k for k in schema.components if k == CHILD]
    reason = None
    if not candidates:
        reason = 'association_component_absent'
    else:
        require(component.component_path(schema, CHILD) == ANCESTRY, 'Ambiguous association component ancestry.', 'catalog mismatch')
        section = schema.sections_by_discriminator.get(CHILD)
        flags = schema.components[CHILD].get('SupportedActionsCode')
        require(flags in ('MERGE','DELETE','MERGE_DELETE'), 'Unknown child action registration; obtain authoritative metadata.', 'catalog mismatch')
        if flags not in (('MERGE','MERGE_DELETE') if operation == 'add' else ('DELETE','MERGE_DELETE')):
            reason = 'association_operation_not_registered'
        elif section is None:
            reason = 'association_template_absent'
        else:
            names = list(section.attribute_names)
            require(len(names) == len(set(names)), 'Duplicate association template columns.', 'catalog mismatch')
            mapping = evidence.get('association_loader_mapping')
            if mapping is not None:
                require(proof(request,mapping,'core.data-loader') and mapping.get('metadata_fingerprint') == digest
                        and mapping.get('operation') == operation and mapping.get('child_only') is True
                        and mapping.get('parent_unchanged') is True, 'Invalid child loader mapping evidence.', 'catalog mismatch')
                columns = mapping.get('columns', {})
                expected = {'parent','target','action'} | ({'effective'} if operation == 'remove' else set())
                require(set(columns) == expected and all(isinstance(v,str) for v in columns.values())
                        and len(set(columns.values())) == len(columns) and all(v in names for v in columns.values()), 'Invalid or unmapped child transport columns.', 'catalog mismatch')
                require(columns['action'] == 'RestAction' and mapping.get('parent_key') == 'learningItemNumber'
                        and mapping.get('target_key') == ('learningItemId' if operation == 'add' else 'learningItemNumber'), 'Unsupported child identity mapping.', 'catalog mismatch')
                if operation == 'remove':
                    require(mapping.get('effective_mode') == 'RangeMode=DELETE_CHANGES' and mapping.get('effective_header_only') is True, 'Delete date transport is unverified.', 'catalog mismatch')
                return {'route':'data_loader','metadata_fingerprint':digest,'mapping':deepcopy(mapping),'reason':None}
            if evidence.get('association_loader_unavailable') is None:
                assessed = assess_registered_shared_mapping(schema, names, operation)
                if assessed is None and operation == 'add':
                    assessed = assess_registered_add_mapping(schema, names)
                if assessed is not None:
                    return {'route':'data_loader','metadata_fingerprint':digest,'mapping':assessed,
                            'reason':None,'basis':'registered_keys_and_reviewed_loader_source'}
            reason = 'registered_child_transport_mapping_unverified'
    unavailable = evidence.get('association_loader_unavailable')
    if reason == 'registered_child_transport_mapping_unverified' or unavailable is not None:
        require(proof(request, unavailable, 'core.data-loader') and unavailable.get('metadata_fingerprint') == digest
                and unavailable.get('operation') == operation and unavailable.get('unavailable') is True,
                'Registered child lacks the supported parent/target transport mapping for this operation; inspect current key metadata or obtain exact mapping evidence.', 'catalog mismatch')
        reason = unavailable.get('reason')
        require(isinstance(reason,str) and bool(reason), 'Explain loader unavailability.', 'catalog mismatch')
    return {'route':'direct_rest','metadata_fingerprint':digest,'reason':reason,'rest_method':'POST' if operation=='add' else 'DELETE'}


def loader_values(resolved):
    require(resolved['capability']['route']=='data_loader','Not a loader row.')
    cols=resolved['capability']['mapping']['columns'];operation=resolved['operation']
    target_key = resolved['capability']['mapping']['target_key'] if operation == 'add' else 'learningItemNumber'
    require(target_key in ('learningItemId','learningItemNumber'), 'Unsupported target identity.')
    values={cols['parent']:resolved['parent']['learningItemNumber'],cols['target']:str(resolved['target'][target_key]),cols['action']:'POST' if operation=='add' else 'PATCH' if operation=='feature' else 'DELETE'}
    if operation=='feature':
        values[cols['effective']]='RangeMode=UPDATE'
        values.update(resolved['featured_fields'])
    if operation=='remove':values[cols['effective']]='RangeMode=DELETE_CHANGES'
    require(all(not any(c in str(v) for c in '|\r\n') for v in values.values()),'Unsafe DAT values.')
    return values


def loader_dat(resolved):
    values = loader_values(resolved)
    # Existing core serializer owns directive selection, quoting and encoding.
    loader=O.R.module('association_core_loader','core/data-loader/scripts/upload_and_initiate.py')
    stream=io.StringIO(newline='');writer=csv.writer(stream);writer.writerow(values);writer.writerow(values.values())
    from pathlib import Path
    return loader._csv_to_dat(Path(CHILD+'.csv'),stream.getvalue().encode(),discriminator=CHILD)


def response_summary(status, payload, resolved):
    if not 200 <= status < 300:
        return {'status':'response_rejected','http_status':status,'retry_allowed':False}
    if resolved['operation']=='remove':
        return {'status':'accepted_unverified' if status==204 else 'outcome_unknown','http_status':status,'retry_allowed':False}
    # Supports single-part ADF responses and the canonical child POST response.
    if isinstance(payload,dict) and 'parts' in payload:
        parts=payload['parts']
        if not isinstance(parts,list) or len(parts)!=1:return {'status':'outcome_unknown','http_status':status,'retry_allowed':False}
        part=parts[0]
        if not isinstance(part,dict) or part.get('operation')!='create' or any(k in part for k in ('error','errors','o:errorDetails')):
            return {'status':'response_rejected','http_status':status,'retry_allowed':False}
        if 'status' in part and (type(part['status']) is not int or not 200<=part['status']<300):
            return {'status':'response_rejected','http_status':status,'retry_allowed':False}
        expected='/learningCommunities/'+resolved['parent']['learningItemNumber']+'/child/'+CHILD
        if part.get('path') != expected:
            return {'status':'outcome_unknown','http_status':status,'retry_allowed':False}
        payload=part.get('payload')
    if not isinstance(payload,dict) or any(k in payload for k in ('error','errors','o:errorDetails')):
        return {'status':'outcome_unknown','http_status':status,'retry_allowed':False}
    target=resolved['target']
    if any(str(payload.get(k))!=str(target[k]) for k in ('learningItemId','learningItemNumber')):
        return {'status':'outcome_unknown','http_status':status,'retry_allowed':False}
    return {'status':'accepted_unverified','http_status':status,'association':{k:payload.get(k) for k in ('associationId','associationNumber','learningItemId','learningItemNumber')},'retry_allowed':False}
