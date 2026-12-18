"""Qualify FILE linkage using current source and a recorded deployment statement.

Core owns target/schema reads; the selected registration workflow owns fresh
visible source observations. This pure adapter performs no I/O or approval.
User-confirmed deployment is kept distinct from independent API verification.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from urllib.parse import urlsplit

import person_list_attachment as files
import profile_loader_keys as keys

ROOT = keys.ROOT
CRITERIA = 'learningAssignmentProfileCriteria'
ATTACHMENT = 'personAttachment'
LINK_FIELD = 'assignmentProfileCriteriaId'
COMPONENTS = (ROOT, CRITERIA, ATTACHMENT)


class FileRegistrationError(ValueError):
    def __init__(self, code):
        self.code = code
        super().__init__(code)  # No source values, user identities or payloads.


def _require(condition, code):
    if not condition:
        raise FileRegistrationError(code)


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


def _origin(value):
    _require(isinstance(value, str) and bool(value), 'FILE_SOURCE_ORIGIN_REQUIRED')
    p = urlsplit(value)
    _require(p.scheme == 'https' and p.hostname and not (p.username or p.password
        or p.path or p.query or p.fragment) and not any(c.isspace() for c in value),
        'FILE_SOURCE_ORIGIN_REQUIRED')
    p.port
    return value


def _attribute(schema, component, name, reference):
    found = [a for a in schema.attributes[component] if a.get('AttributeName') == name]
    _require(len(found) == 1 and files._id(found[0].get('AttrMapId'))
        and found[0].get('AttributeMapKeyReferenceType') == reference,
        'FILE_CURRENT_MAPPING_REQUIRED')
    return found[0]


def target_binding(schema, current_root, *, context):
    """Fingerprint current Core identities, template, hierarchy and profile keys."""
    try:
        scoped = {k: context[k] for k in ('origin', 'environment', 'principal')}
        _origin(scoped['origin'])
        _require(all(isinstance(v, str) and v.strip() for v in scoped.values()),
                 'FILE_CURRENT_CONTEXT_REQUIRED')
        _require(schema.discriminator == ROOT and schema.object_type == 'ADF_REST'
            and files._id(schema.business_object_id) and bool(schema.ucm_content_id)
            and str(current_root['BusinessObjectId']) == str(schema.business_object_id)
            and current_root['BusObjFileDiscriminator'] == ROOT
            and current_root['ObjectType'] == schema.object_type
            and current_root['UcmContentId'] == schema.ucm_content_id,
            'FILE_CURRENT_REGISTRATION_REQUIRED')
        updated = datetime.fromisoformat(current_root['LastUpdateDate'].replace('Z', '+00:00'))
        _require(updated.utcoffset() is not None, 'FILE_CURRENT_REGISTRATION_REQUIRED')
        contract = keys.profile_key_contract(schema)
        _require(all(files._id(a.get('AttrMapId')) for a in contract.values()),
                 'FILE_CURRENT_MAPPING_REQUIRED')
        root_attribute = _attribute(schema, ROOT, keys.root_key(schema), 'LOCAL')
        root_payload_flags = {field: root_attribute[field] for field in
            ('INCLUDE_IN_PAYLOAD', 'IncludeInPayload') if field in root_attribute}
        _require(all(value == 'Y' for value in root_payload_flags.values()),
                 'FILE_DEPLOYED_EXCLUSION_CONFLICT')
        links = {}
        for name, reference in ((CRITERIA, 'LOCAL'), (ATTACHMENT, 'PARENT')):
            component = schema.components[name]
            attr = _attribute(schema, name, LINK_FIELD, reference)
            _require(files._id(component.get('VoMappingId')), 'FILE_CURRENT_MAPPING_REQUIRED')
            links[name] = {'VO_MAPPING_ID': str(component['VoMappingId']),
                'VO_ATTRIBUTE_MAPPING_ID': str(attr['AttrMapId']),
                'VO_ATTRIBUTE_NAME': LINK_FIELD, 'REF_TYPE': reference}
            for field in ('INCLUDE_IN_PAYLOAD', 'IncludeInPayload'):
                _require(field not in attr or attr[field] == 'N',
                         'FILE_DEPLOYED_EXCLUSION_CONFLICT')
        _attribute(schema, ATTACHMENT, 'AttachedDocumentId', 'LOCAL')
        _require(schema.components[CRITERIA]['ParentBusObjFileDiscriminator'] == ROOT
            and schema.components[ATTACHMENT]['ParentBusObjFileDiscriminator'] == CRITERIA,
            'FILE_CURRENT_HIERARCHY_REQUIRED')
        tree = {str(c['BusinessObjectId']): (
            str(schema.components[c['ParentBusObjFileDiscriminator']]['BusinessObjectId'])
            if c.get('ParentBusObjFileDiscriminator') else None)
            for c in schema.components.values()}
        _require(len(tree) == len(schema.components)
            and all(files._id(k) and (v is None or files._id(v)) for k, v in tree.items()),
            'FILE_CURRENT_HIERARCHY_REQUIRED')
        return {'context': scoped, 'registration_id': str(schema.business_object_id),
            'template_id': schema.ucm_content_id, 'registration_updated_at': updated.isoformat(),
            'profile_key_contract': contract, 'root_payload_flags': root_payload_flags,
            'tree': tree, 'link_mappings': links}
    except FileRegistrationError:
        raise
    except (KeyError, AttributeError, TypeError, ValueError):
        raise FileRegistrationError('FILE_CURRENT_REGISTRATION_REQUIRED') from None


def source_configuration_digest(observation):
    """Exclude read time so unchanged source can be freshly observed without re-asking."""
    return _digest({k: observation[k] for k in
                    ('source_origin', 'registration_id', 'tree', 'components')})


def target_binding_digest(schema, current_root, *, context):
    return _digest(target_binding(schema, current_root, context=context))


def qualify_confirmed_source(schema, current_root, observation, confirmation, *,
                             context, source_origin, now=None):
    """Normalize observed exclusions onto independently read current mapping IDs.

    The host supplies the user's actual recorded statement and binds it to the
    scoped source configuration and target fingerprint already discussed with
    that user. A generic create/go-ahead or a source checkbox is not deployment
    confirmation. Re-observe through the selected read-only workflow before
    preparation and Core task-rule capture; retain all provenance privately.
    """
    try:
        target = target_binding(schema, current_root, context=context)
        _origin(source_origin)
        _require(isinstance(confirmation, dict) and confirmation.get('confirmed') is True
            and confirmation.get('basis') == 'explicit_user_confirmation'
            and isinstance(confirmation.get('decision_ref'), str)
            and bool(confirmation['decision_ref'].strip()), 'FILE_DEPLOYMENT_STATEMENT_REQUIRED')
        _require(observation['source_origin'] == confirmation['source_origin'] == source_origin
            and observation['context'] == confirmation['context'] == target['context']
            and observation['registration_id'] == confirmation['registration_id'] == target['registration_id'],
            'FILE_DEPLOYMENT_TARGET_MISMATCH')
        instant = datetime.now(timezone.utc) if now is None else now
        observed = datetime.fromisoformat(observation['observed_at'].replace('Z', '+00:00'))
        _require(instant.utcoffset() is not None and observed.utcoffset() is not None
            and 0 <= (instant - observed).total_seconds() <= 300, 'FILE_SOURCE_OBSERVATION_EXPIRED')
        _require(confirmation['target_binding_sha256'] == _digest(target)
            and confirmation['source_configuration_sha256'] == source_configuration_digest(observation),
            'FILE_CONFIRMED_REGISTRATION_CHANGED')
        tree = observation['tree']
        _require(isinstance(tree, list) and len(tree) == len(target['tree'])
            and {r['id']: r['parent_id'] for r in tree} == target['tree']
            and all(type(r['excluded']) is bool for r in tree), 'FILE_SOURCE_HIERARCHY_MISMATCH')
        source = observation['components']
        _require(set(source) == set(COMPONENTS), 'FILE_SOURCE_COMPONENTS_REQUIRED')
        for name, surrogate in ((ROOT, keys.root_key(schema)),
                                (CRITERIA, LINK_FIELD), (ATTACHMENT, 'AttachedDocumentId')):
            row = source[name]
            component_id = str(schema.components[name]['BusinessObjectId'])
            _require(row['source_component_id'] == component_id and row['resource_name'] == name
                and row['top_discriminator'] == ROOT and row['surrogate'] == surrogate
                and next(r['excluded'] for r in tree if r['id'] == component_id) is False,
                'FILE_SOURCE_COMPONENT_MISMATCH')
            _require(row['key_attribute'] == (surrogate if name == ROOT else LINK_FIELD)
                and row['key_excluded_in_payload'] is (name != ROOT),
                'FILE_SOURCE_EXCLUSION_REQUIRED')
        rows = [dict(target['link_mappings'][name], INCLUDE_IN_PAYLOAD='N',
            EVIDENCE_SOURCE='USER_CONFIRMED_CURRENT_SOURCE') for name in (CRITERIA, ATTACHMENT)]
        files.validate_create_key_mappings(schema, rows)
        return {'rows': rows, 'basis': 'user_confirmed_current_source',
            'independent_deployment_verified': False, 'decision_ref': confirmation['decision_ref'],
            'source_configuration_sha256': confirmation['source_configuration_sha256'],
            'target_binding_sha256': confirmation['target_binding_sha256'],
            'observed_at': observation['observed_at'], 'warnings': [{
                'code': 'FILE_DEPLOYMENT_OWNER_CONFIRMED',
                'message': 'FILE linking exclusions use freshly observed source settings and the '
                    "user's recorded deployment confirmation. Deployed child flags are not "
                    'independently exposed by the API. Core approval and full result checks remain required.'}]}
    except FileRegistrationError:
        raise
    except (files.PersonListError, KeyError, AttributeError, TypeError, ValueError, StopIteration):
        raise FileRegistrationError('FILE_SOURCE_OBSERVATION_INVALID') from None
