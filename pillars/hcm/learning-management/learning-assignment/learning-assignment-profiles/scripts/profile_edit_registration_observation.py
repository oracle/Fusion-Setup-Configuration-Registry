"""Validate visible registration evidence bound to an explicit deployment confirmation.

This service performs no browser, network, publication, or approval operations.
The selected host must supply a fresh browser observation on every invocation.
Confirmation establishes source-to-target correspondence; it is not independent
publication verification and cannot authorize a load.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import re


class ObservationError(ValueError):
    pass


def require(value, code):
    if not value:
        raise ObservationError(code)


def configuration_digest(observed):
    body = {k: observed[k] for k in ('source_origin', 'registration_id', 'tree', 'components')}
    return hashlib.sha256(json.dumps(body, sort_keys=True, separators=(',', ':')).encode()).hexdigest()


def validate(observed, confirmation, *, origin, environment, schema, components, source_origin=None, now=None):
    try:
        require(isinstance(observed, dict) and isinstance(confirmation, dict), 'REGISTRATION_CONFIRMATION_REQUIRED')
        require(confirmation.get('confirmed') is True
                and confirmation.get('basis') == 'explicit_user_confirmation'
                and isinstance(confirmation.get('decision_ref'), str)
                and confirmation['decision_ref'].strip(), 'REGISTRATION_CONFIRMATION_REQUIRED')
        require(isinstance(source_origin, str) and source_origin.startswith('https://')
                and observed['source_origin'] == confirmation['source_origin'] == source_origin
                and observed['origin'] == confirmation['origin'] == origin
                and observed['environment'] == confirmation['environment'] == environment
                and observed['registration_id'] == confirmation['registration_id'] == str(schema.business_object_id),
                'REGISTRATION_CONFIRMATION_TARGET_MISMATCH')
        at = datetime.fromisoformat(observed['observed_at'].replace('Z', '+00:00'))
        require(at.tzinfo is not None and 0 <= ((now or datetime.now(timezone.utc)) - at).total_seconds() <= 300,
                'REGISTRATION_OBSERVATION_EXPIRED')
        require(set(observed['components']) == set(components), 'REGISTRATION_COMPONENTS_INCOMPLETE')
        expected = {str(s['BusinessObjectId']):
                    (str(schema.components[s['ParentBusObjFileDiscriminator']]['BusinessObjectId'])
                     if s.get('ParentBusObjFileDiscriminator') else None)
                    for s in schema.components.values()}
        tree = observed['tree']
        require(len(tree) == len(expected) and {r['id']: r['parent_id'] for r in tree} == expected,
                'REGISTRATION_HIERARCHY_MISMATCH')
        for name, row in observed['components'].items():
            spec = schema.components[name]
            require(row['source_component_id'] == str(spec['BusinessObjectId'])
                    and row['resource_name'] == name
                    and row['top_discriminator'] == schema.discriminator,
                    'REGISTRATION_COMPONENT_MISMATCH')
            require(not next(r['excluded'] for r in tree if r['id'] == row['source_component_id']),
                    'REGISTRATION_COMPONENT_EXCLUDED')
            for key in ('post_url', 'patch_url', 'table_name', 'surrogate_column', 'group_by', 'order_by'):
                require(isinstance(row[key], str), 'REGISTRATION_FIELD_MISSING')
            require(type(row['effective_dated']) is bool, 'REGISTRATION_FIELD_MISSING')
            for key in ('custom_headers_present', 'excluded_actions_present', 'foreign_key_sets_present',
                        'eff_resource', 'key_flex'):
                require(row[key] is False, 'REGISTRATION_CUSTOM_MAPPING_UNSUPPORTED')
            require(not row['group_by'] and not row['order_by'], 'REGISTRATION_CUSTOM_MAPPING_UNSUPPORTED')
            for key in ('surrogate', 'selected_user_keys', 'queries'):
                require(isinstance(row[key], list) and all(isinstance(v, str) for v in row[key]),
                        'REGISTRATION_FIELD_MISSING')
            require(len(row['surrogate']) == 1 and re.fullmatch(r'[A-Za-z][A-Za-z0-9_]*', row['surrogate'][0]),
                    'REGISTRATION_SURROGATE_REQUIRED')
            for key in ('mandatoryOnCreateFlag', 'excludeInPayloadFlag', 'excludeFlag',
                        'extendedStringFlag', 'arrayAttributeFlag'):
                values = row['flags'][key]
                require(isinstance(values, list) and all(isinstance(v, str) and re.fullmatch(
                    r'[A-Za-z][A-Za-z0-9_]*', v) for v in values) and len(values) == len(set(values)),
                    'REGISTRATION_FIELD_MISSING')
            require(not any(row['flags'][k] for k in ('excludeFlag', 'extendedStringFlag', 'arrayAttributeFlag')),
                    'REGISTRATION_CUSTOM_MAPPING_UNSUPPORTED')
        require(confirmation['configuration_sha256'] == configuration_digest(observed),
                'REGISTRATION_CONFIRMED_VERSION_CHANGED')
    except ObservationError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError, StopIteration):
        raise ObservationError('REGISTRATION_OBSERVATION_INVALID') from None
    return deepcopy(observed['components'])
