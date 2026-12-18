"""Qualify Core registration evidence for a captured profile edit.

Uses strict current metadata, advertised enclosures and registered child schema.
No registration writer lives here. Current root/parent keys and operation URLs must agree with
the independent profile links before an edit can reach Core approval.
"""
from dataclasses import asdict
from copy import deepcopy
from datetime import datetime, timezone
import json
import re
from urllib.parse import quote, urlsplit

import lifecycle_rules as rules
from lifecycle_rules import require, common
import profile_loader_keys as loader_keys

ROOT = 'learningAssignmentProfiles'
CHILD = rules.CRITERIA
IMPORT_KEY = 'AssignmentProfileImportKey'
PATCH_URL = '/' + ROOT + '/<' + IMPORT_KEY + '>'


def preflight(config, schema, areas, *, context, reader=None, now=None):
    """Read edit-specific mapping evidence before detailed business intake.

    Creation/template access is not evidence that an edit's component mapping
    is readable. This is an availability check, not payload qualification or
    permission to capture/submit. Keep the returned observation in memory.
    An alternate evidence reader must already be explicitly workflow-selected.
    """
    from lifecycle_intake import EDIT_AREAS
    require(isinstance(areas, (list, tuple)) and areas
            and all(area in EDIT_AREAS for area in areas)
            and len(set(areas)) == len(areas), 'EDIT_AREA_SELECTION_REQUIRED')
    bound = common.context(context)
    require(config.get('host', '').rstrip('/') == bound['origin']
            and config.get('environment') == bound['environment'],
            'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
    require(reader is None or callable(reader), 'PROFILE_REGISTRATION_READER_REQUIRED',
            'catalog_mismatch')
    components = (ROOT, CHILD) if 'Audience' in areas else (ROOT,)
    evidence = (read_current if reader is None else reader)(config, schema, components)
    require(isinstance(evidence, dict)
            and evidence.get('origin') == bound['origin']
            and evidence.get('environment') == bound['environment']
            and evidence.get('schema_sha256') == common.digest(schema_contract(schema))
            and set(evidence.get('overrides', {})) == set(components),
            'PROFILE_REGISTRATION_EVIDENCE_REQUIRED', 'catalog_mismatch')
    for name in components:
        mapping = evidence['overrides'][name]
        if name == CHILD and isinstance(mapping, dict) and mapping.get('EvidenceSource') == 'CORE_SCHEMA':
            require(mapping == schema_child_mapping(schema),
                    'PROFILE_CHILD_SCHEMA_MAPPING_MISMATCH', 'catalog_mismatch', [name])
            continue
        fields = ('SurrogateId', 'PostUrl', 'PatchUrl', 'ExcludeInPayload', 'EffectiveDated')
        if name == CHILD:
            fields += ('ParentId',)
        for field in fields:
            require(isinstance(mapping, dict) and field in mapping,
                    'PROFILE_EDIT_MAPPING_FIELD_REQUIRED', 'catalog_mismatch', [name, field])
    return {'owner': 'profile_edit_registration.preflight', 'context': bound,
            'areas': list(areas), 'components': list(components),
            'observed_at': common.timestamp(now).isoformat(), 'evidence': deepcopy(evidence)}


def require_preflight(observed, areas, *, context, now=None):
    """Prevent detailed questions from running ahead of the selected edit check.

    This never replaces fresh registration qualification at capture/dispatch.
    Failed, stale, cross-user or changed-scope observations cannot release intake.
    """
    require(isinstance(observed, dict)
            and observed.get('owner') == 'profile_edit_registration.preflight'
            and observed.get('context') == common.context(context)
            and observed.get('areas') == list(areas)
            and observed.get('components') == ([ROOT, CHILD] if 'Audience' in areas else [ROOT]),
            'EDIT_REGISTRATION_PREFLIGHT_REQUIRED', 'catalog_mismatch')
    try:
        common.fresh(observed.get('observed_at'), now)
    except common.ProfileError:
        raise rules.LifecycleError('EDIT_REGISTRATION_PREFLIGHT_EXPIRED', 'catalog_mismatch') from None
    evidence = observed.get('evidence')
    require(isinstance(evidence, dict)
            and evidence.get('origin') == observed['context']['origin']
            and evidence.get('environment') == observed['context']['environment']
            and set(evidence.get('overrides', {})) == set(observed['components']),
            'EDIT_REGISTRATION_PREFLIGHT_REQUIRED', 'catalog_mismatch')


def reader_for_edit(*, observe=None, deployment_confirmation=None):
    """Select the supported evidence owner before preparation, never on failure.

    A source-editor observation is supplementary, never deployed evidence.
    Keep its callable rather than a saved observation so capture and
    pre-dispatch checks each reread both source and deployed configuration.
    """
    require(observe is None or callable(observe),
            'PROFILE_SOURCE_OBSERVER_REQUIRED', 'catalog_mismatch')
    require(deployment_confirmation is None or callable(observe),
            'PROFILE_SOURCE_OBSERVER_REQUIRED', 'catalog_mismatch')
    if observe is None:
        return read_current

    if deployment_confirmation is not None:
        confirmation = deepcopy(deployment_confirmation)
        def read_confirmed(config, schema, components):
            return read_confirmed_source(config, schema, components, observe=observe,
                                         confirmation=confirmation)
        return read_confirmed

    def read(config, schema, components):
        return read_from_source(config, schema, components, observe=observe)
    return read


def read_confirmed_source(config, schema, components, *, observe, confirmation):
    """Explicitly selected user-confirmed deployment route, never a fallback.

    Core verifies the live schema and readable root attachment independently.
    The user's version-bound confirmation supplies deployment correspondence
    for the freshly read source fields omitted by the target API projection.
    """
    import profile_edit_registration_observation as observations
    require(tuple(components) in ((ROOT,), (ROOT, CHILD)), 'EDIT_ONLY_LOADER_ROUTE')
    observed = observe()
    current = deepcopy(read_current(config, schema, (ROOT,)))
    try:
        source = observations.validate(observed, confirmation, origin=current['origin'],
            environment=current['environment'], schema=schema, components=components,
            source_origin=config.get('registrationSourceOrigin'))
    except observations.ObservationError as error:
        raise rules.LifecycleError(str(error), 'catalog_mismatch') from None
    for name in components:
        row = source[name]
        projected = {'SurrogateId': row['surrogate'][0],
            'PostUrl': row['post_url'], 'PatchUrl': row['patch_url'],
            'EffectiveDated': 'Y' if row['effective_dated'] else 'N',
            'TableName': row['table_name'], 'SurrogateIdColumnName': row['surrogate_column'],
            'ExcludeInPayload': ','.join(row['flags']['excludeInPayloadFlag']),
            'MandatoryOnCreate': ','.join(row['flags']['mandatoryOnCreateFlag'])}
        if name == ROOT:
            projected['ObjectUserKeys'] = source_user_keys(row, schema)
            # Match all overlapping facts. Only explicit source values can fill
            # fields absent from this reduced attachment; contradictions block.
            for key, value in projected.items():
                if key not in current['overrides'][ROOT]:
                    continue
                actual = current['overrides'][ROOT][key]
                if key in ('MandatoryOnCreate', 'ExcludeInPayload'):
                    equal = set((actual or '').split(',')) == set(value.split(','))
                elif key == 'ObjectUserKeys':
                    equal = [(x.get('UserKeyAttributes'), x.get('UserKeyQuery')) for x in actual] == [
                        (x['UserKeyAttributes'], x['UserKeyQuery']) for x in value]
                else:
                    equal = (actual if actual is not None else '') == value
                require(equal, 'PROFILE_SOURCE_PUBLICATION_MISMATCH', 'catalog_mismatch')
            current['overrides'][ROOT].update(projected)
        else:
            require(not row['selected_user_keys'] and row['queries'] == [''],
                    'PROFILE_SOURCE_CHILD_USER_KEYS_UNSUPPORTED', 'catalog_mismatch')
            projected['ParentId'] = loader_keys.parent_key(schema)['AttributeName']
            current['overrides'][name] = projected
    current['source_configuration_sha256'] = observations.configuration_digest(observed)
    current['deployment_basis'] = 'explicit_user_confirmation'
    current['deployment_decision_ref'] = confirmation['decision_ref']
    return current


def source_user_keys(row, schema):
    """Number-key registrations need no synthetic import user key.

    Retain the earlier explicit import-key registration, including its query,
    when present. An empty user-key set is supported only for the number-key
    default hierarchy, never to waive a custom URL's placeholder mapping.
    """
    if row['selected_user_keys'] == [IMPORT_KEY] and len(row['queries']) == 1:
        return [{'UserKeyAttributes': IMPORT_KEY, 'UserKeyQuery': row['queries'][0]}]
    require(loader_keys.root_key(schema) == 'assignmentProfileNumber'
            and row['selected_user_keys'] == [] and row['queries'] == ['']
            and not row['post_url'] and not row['patch_url'],
            'PROFILE_SOURCE_ROOT_MISMATCH', 'catalog_mismatch')
    return []


def schema_contract(schema):
    """Ignore presentation IDs of unused SourceRef helpers, not real mappings.

    Fusion assigns these helper rows transient ordinal IDs between reads. Their
    names, types and all other metadata remain part of the comparison; edit
    rows never supply them. Real mapping IDs and ordered template stay pinned.
    """
    result = asdict(schema)
    for attributes in result['attributes'].values():
        for attr in attributes:
            if re.fullmatch(r'SourceRef(?:TableName|\d{3})', attr.get('AttributeName', '')):
                attr.pop('AttrMapId', None)
                attr.pop('@context', None)
    return result


def item_key(preview):
    """Retain the encoded item segment from the verified server-returned link."""
    path = preview.get('profile_path', '')
    require(re.fullmatch(re.escape(rules.ROOT) + '/' + common.KEY, path),
            'PROFILE_LOADER_ITEM_LINK_REQUIRED', 'catalog_mismatch')
    return path[len(rules.ROOT) + 1:]


def published_override(value):
    """Interpret URL defaults only in a complete published override enclosure.

    MdmVo.getRestUrlOverrides/getRestValue treat an absent, null or blank URL
    as no override. DataLoaderAMImpl then uses the registered LOCAL/PARENT
    hierarchy. This is not a default for missing detail fields, missing
    enclosures, a source-editor projection or caller-provided evidence.
    Keep qualify() strict about its canonical, explicitly resolved fields.
    """
    require(isinstance(value, dict) and all(isinstance(key, str) for key in value),
            'PROFILE_REGISTRATION_OVERRIDE_INVALID', 'catalog_mismatch')
    result = deepcopy(value)
    for field in ('PostUrl', 'PatchUrl'):
        keys = [key for key in value if key.casefold() == field.casefold()]
        require(len(keys) <= 1, 'PROFILE_REGISTRATION_OVERRIDE_AMBIGUOUS', 'catalog_mismatch')
        raw = value[keys[0]] if keys else None
        require(raw is None or isinstance(raw, str),
                'PROFILE_REGISTRATION_OVERRIDE_INVALID', 'catalog_mismatch')
        if keys and keys[0] != field:
            del result[keys[0]]
        # The loader uses Java String.trim(), not Unicode whitespace folding.
        result[field] = (raw.strip(''.join(map(chr, range(33)))) or None) if isinstance(raw, str) else None
    return result


def _unique_json_members(pairs):
    result = {}
    for key, value in pairs:
        require(key not in result, 'PROFILE_REGISTRATION_OVERRIDE_AMBIGUOUS', 'catalog_mismatch')
        result[key] = value
    return result


def schema_child_mapping(schema):
    """Qualify Core's registered child hierarchy without inventing overrides.

    The child endpoint exposes a hierarchy projection, not an override document.
    Core owns its execution mapping. Keep the schema evidence distinct from a
    published override and disclose that live routing remains to be verified.
    """
    spec = schema.components[CHILD]
    parent = loader_keys.parent_key(schema)
    local = [a for a in schema.attributes[CHILD]
             if a.get('AttributeMapKeyReferenceType') == 'LOCAL']
    require(len(local) == 1
            and local[0].get('AttributeName') == 'assignmentProfileCriteriaId'
            and local[0].get('AttributeType') == 'ORA_SURROGATE_KEY'
            and spec.get('SupportedActionsCode') in ('MERGE', 'MERGE_DELETE'),
            'PROFILE_CHILD_SCHEMA_MAPPING_REQUIRED', 'catalog_mismatch', [CHILD])
    columns = schema.sections_by_discriminator[CHILD].attribute_names
    require({'RestAction', parent['AttributeName'], 'assignmentProfileCriteriaId'} <= set(columns),
            'PROFILE_CHILD_SCHEMA_MAPPING_REQUIRED', 'catalog_mismatch', [CHILD])
    return {'EvidenceSource': 'CORE_SCHEMA',
            'BusinessObjectId': str(spec['BusinessObjectId']),
            'VoMappingId': spec.get('VoMappingId'),
            'SurrogateId': local[0]['AttributeName'],
            'ParentId': parent['AttributeName'],
            'SupportedActionsCode': spec['SupportedActionsCode'],
            'EffectiveOfSupported': 'effectiveOf' in columns}


def warnings(evidence):
    child = evidence.get('overrides', {}).get(CHILD, {})
    return (["Audience routing is qualified against the current Core schema and REST "
             "contract. The API does not expose the child override document; internal "
             "routing and payload flags remain unverified until the live load and readback."]
            if child.get('EvidenceSource') == 'CORE_SCHEMA' else [])


def read_current(config, schema, components):
    # Import lazily after the adapter has selected Core's canonical modules.
    import data_loader_metadata as metadata
    current = metadata.load_business_object_schema(ROOT, config,
        allow_aliases=False, allow_attribute_schema_fallback=False,
        sample_attribute_lookup=False, fscr_business_object_lookup=False)
    require(schema_contract(current) == schema_contract(schema), 'EDIT_SCHEMA_CHANGED_RECAPTURE', 'catalog_mismatch')
    origin = config['host'].rstrip('/')
    base = origin + metadata.BUSINESS_OBJECTS_PATH
    overrides = {}
    require(tuple(components) in ((ROOT,), (ROOT, CHILD)), 'EDIT_ONLY_LOADER_ROUTE')
    root_links = []
    for name in components:
        require(name in (ROOT, CHILD), 'EDIT_ONLY_LOADER_ROUTE')
        spec = current.components[name]
        key = str(spec.get('BusinessObjectId', ''))
        require(key.isdigit(), 'PROFILE_REGISTRATION_ID_REQUIRED', 'catalog_mismatch')
        if name == ROOT:
            url = base + '/' + key
            owner_suffix = key
        else:
            collections = [x.get('href') for x in root_links if x.get('rel') == 'child'
                           and x.get('name') == 'childBusinessObjects']
            require(len(collections) == 1 and isinstance(collections[0], str),
                    'PROFILE_REGISTRATION_CHILD_LINK_REQUIRED', 'catalog_mismatch')
            collection = urlsplit(collections[0])
            root_target = urlsplit(origin)
            require(collection.scheme == 'https'
                    and (collection.hostname, collection.port or 443) == (root_target.hostname, root_target.port or 443)
                    and not collection.query and not collection.fragment
                    and not collection.username and not collection.password
                    and re.fullmatch(r'/hcmRestApi/resources/(?:latest|\d+(?:\.\d+){3})/dataLoaderBusinessObjects/'
                                     + str(schema.business_object_id) + r'/child/childBusinessObjects', collection.path),
                    'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
            url = collections[0] + '/' + key
            owner_suffix = str(schema.business_object_id) + '/child/childBusinessObjects/' + key
        detail = metadata.get_json(url, config['auth'], stage='business-object-validation')
        require(str(detail.get('BusinessObjectId')) == key
                and detail.get('BusObjFileDiscriminator') == name,
                'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
        if name == ROOT:
            require(detail.get('BusObjTopDiscriminator') == ROOT
                and detail.get('ObjectType') == 'ADF_REST'
                and detail.get('RestContext') == 'ORA_HCM_REST'
                and detail.get('RestTopResource') == ROOT
                and detail.get('RestChildResource') == name,
                'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
        else:
            require(detail.get('ParentBusObjFileDiscriminator') == ROOT
                    and detail.get('VoMappingId') == spec.get('VoMappingId'),
                    'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
        context = detail.get('@context') or {}
        require(isinstance(context, dict) and isinstance(detail.get('links', []), list)
                and isinstance(context.get('links', []), list),
                'PROFILE_REGISTRATION_LINKS_INVALID', 'catalog_mismatch', [name])
        links = detail.get('links', []) + context.get('links', [])
        require(all(isinstance(item, dict) for item in links),
                'PROFILE_REGISTRATION_LINKS_INVALID', 'catalog_mismatch', [name])
        if name == ROOT:
            root_links = links
        enclosure = [x.get('href') for x in links if x.get('rel') == 'enclosure'
                     and x.get('name') == 'MetadataOverride']
        if not enclosure and name == CHILD:
            expected = urlsplit(url)
            owner_paths = {urlsplit(x['href']).path for x in links
                if x.get('rel') in ('self', 'canonical') and isinstance(x.get('href'), str)
                and urlsplit(x['href']).scheme == 'https'
                and (urlsplit(x['href']).hostname, urlsplit(x['href']).port or 443)
                    == (expected.hostname, expected.port or 443)
                and not urlsplit(x['href']).query and not urlsplit(x['href']).fragment
                and not urlsplit(x['href']).username and not urlsplit(x['href']).password
                and re.fullmatch(r'/hcmRestApi/resources/(?:latest|\d+(?:\.\d+){3})/'
                    r'dataLoaderBusinessObjects/' + owner_suffix, urlsplit(x['href']).path)}
            require(len(owner_paths) == 1,
                    'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch', [name])
            require(detail.get('SupportedActionsCode') == spec.get('SupportedActionsCode'),
                    'PROFILE_CHILD_SCHEMA_MAPPING_MISMATCH', 'catalog_mismatch', [name])
            overrides[name] = schema_child_mapping(current)
            continue
        require(enclosure and all(isinstance(href, str) for href in enclosure),
                'PROFILE_REGISTRATION_OVERRIDE_REQUIRED', 'catalog_mismatch',
                [name, 'MetadataOverride'])
        require(len(set(enclosure)) == 1, 'PROFILE_REGISTRATION_OVERRIDE_AMBIGUOUS',
                'catalog_mismatch', [name, 'MetadataOverride'])
        target = urlsplit(enclosure[0])
        expected = urlsplit(url)
        # Core requests "latest"; Fusion returns the concrete resource version.
        # Follow only the enclosure of the same exact, returned object identity.
        owner_paths = {urlsplit(x['href']).path for x in links
                       if x.get('rel') in ('self', 'canonical') and isinstance(x.get('href'), str)
                       and urlsplit(x['href']).scheme == 'https'
                       and (urlsplit(x['href']).hostname, urlsplit(x['href']).port or 443)
                           == (expected.hostname, expected.port or 443)
                       and not urlsplit(x['href']).query and not urlsplit(x['href']).fragment
                       and re.fullmatch(r'/hcmRestApi/resources/(?:latest|\d+(?:\.\d+){3})/dataLoaderBusinessObjects/' + owner_suffix,
                                        urlsplit(x['href']).path)}
        require(target.scheme == 'https'
                and (target.hostname, target.port or 443) == (expected.hostname, expected.port or 443)
                and len(owner_paths) == 1
                and target.path in {p + '/enclosure/MetadataOverride' for p in owner_paths} and not target.query
                and not target.fragment and not target.username and not target.password
                and not any(x in target.path for x in ('..', '\\', '%')),
                'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
        try:
            value = json.loads(metadata.get_bytes(enclosure[0], config['auth'],
                               stage='business-object-validation'), object_pairs_hook=_unique_json_members)
        except rules.LifecycleError:
            raise
        except (ValueError, UnicodeError):
            raise rules.LifecycleError('PROFILE_REGISTRATION_OVERRIDE_INVALID', 'catalog_mismatch') from None
        overrides[name] = published_override(value)
    return {'origin': origin, 'environment': config.get('environment'),
            'schema_sha256': common.digest(schema_contract(current)), 'overrides': overrides}


def read_from_source(config, schema, components, *, observe):
    """Join current visible source settings to independently read Core metadata.

    Selected only when the workflow owns a fresh read-only source observation;
    this does not export, generate or save source. The host's observer is called
    on every invocation, including pre-dispatch revalidation. Never infer blank
    child URLs from an API projection that omits them.
    """
    require(callable(observe), 'PROFILE_SOURCE_OBSERVER_REQUIRED', 'catalog_mismatch')
    observed = deepcopy(observe())
    # Matching a root, IDs or a template cannot prove that the child's source
    # settings were published. Require the deployed mapping independently;
    # the editor must never fill gaps in a reduced API projection.
    current = deepcopy(read_current(config, schema, components))
    require(isinstance(observed, dict)
            and isinstance(config.get('registrationSourceOrigin'), str)
            and config['registrationSourceOrigin'].startswith('https://')
            and observed.get('source_origin') == config['registrationSourceOrigin']
            and observed.get('origin') == current['origin']
            and observed.get('environment') == current['environment'],
            'PROFILE_REGISTRATION_TARGET_MISMATCH', 'catalog_mismatch')
    try:
        timestamp = observed['observed_at']
        if timestamp.endswith('Z'):
            timestamp = timestamp[:-1] + '+00:00'
        age = (datetime.now(timezone.utc) - datetime.fromisoformat(timestamp)).total_seconds()
        require(0 <= age <= 300, 'PROFILE_SOURCE_OBSERVATION_EXPIRED', 'approval_blocker')
        source = observed['components']
        require(set(source) == set(schema.components),
                'PROFILE_SOURCE_HIERARCHY_MISMATCH', 'catalog_mismatch')
        for name, row in source.items():
            require(str(row['source_component_id']) == str(schema.components[name]['BusinessObjectId'])
                    and row['resource_name'] == name and row['top_discriminator'] == ROOT
                    and (row.get('parent_component') or None) ==
                        (schema.components[name].get('ParentBusObjFileDiscriminator') or None)
                    and row['custom_headers_present'] is False
                    and row['excluded_actions_present'] is False
                    and row['foreign_key_sets_present'] is False,
                    'PROFILE_SOURCE_COMPONENT_MISMATCH', 'catalog_mismatch')
        root = current['overrides'][ROOT]
        ui_root = source[ROOT]
        require(all(field in root for field in ('PostUrl', 'PatchUrl')),
                'PROFILE_DEPLOYED_URL_MAPPING_REQUIRED', 'catalog_mismatch')
        require(ui_root['surrogate'] == [root['SurrogateId']]
                and ui_root['table_name'] == root.get('TableName', '')
                and ui_root['surrogate_column'] == root.get('SurrogateIdColumnName', '')
                and ui_root['post_url'] == (root.get('PostUrl') or '')
                and ui_root['patch_url'] == (root.get('PatchUrl') or '')
                and ui_root['effective_dated'] is (root.get('EffectiveDated') == 'Y'),
                'PROFILE_SOURCE_ROOT_MISMATCH', 'catalog_mismatch')
        user_keys = root.get('ObjectUserKeys', [])
        require([{'UserKeyAttributes': key.get('UserKeyAttributes'),
                  'UserKeyQuery': key.get('UserKeyQuery')} for key in user_keys]
                == source_user_keys(ui_root, schema),
                'PROFILE_SOURCE_ROOT_MISMATCH', 'catalog_mismatch')
        for flag, field in (('mandatoryOnCreateFlag', 'MandatoryOnCreate'),
                            ('excludeInPayloadFlag', 'ExcludeInPayload')):
            require(set(ui_root['flags'].get(flag, [])) ==
                    {v.strip() for v in root.get(field, '').split(',') if v.strip()},
                    'PROFILE_SOURCE_ROOT_MISMATCH', 'catalog_mismatch')
        require(tuple(components) in ((ROOT,), (ROOT, CHILD)), 'EDIT_ONLY_LOADER_ROUTE')
        if CHILD in components:
            child = source[CHILD]
            require(child['surrogate'] == ['assignmentProfileCriteriaId']
                    and type(child['effective_dated']) is bool,
                    'PROFILE_LOADER_CHILD_URL_MAPPING_REQUIRED', 'catalog_mismatch')
            projected = {
                'SurrogateId': child['surrogate'][0],
                'ParentId': loader_keys.parent_key(schema)['AttributeName'],
                'PostUrl': child['post_url'], 'PatchUrl': child['patch_url'],
                'EffectiveDated': 'Y' if child['effective_dated'] else 'N',
                'ExcludeInPayload': ','.join(child['flags'].get('excludeInPayloadFlag', []))}
            deployed = current['overrides'][CHILD]
            require(all(field in deployed for field in projected),
                    'PROFILE_DEPLOYED_CHILD_MAPPING_REQUIRED', 'catalog_mismatch')
            require(all((deployed[field] if deployed[field] is not None else '') == value
                        for field, value in projected.items()),
                    'PROFILE_SOURCE_PUBLICATION_MISMATCH', 'catalog_mismatch')
    except rules.LifecycleError:
        raise
    except (KeyError, TypeError, ValueError, AttributeError):
        raise rules.LifecycleError('PROFILE_SOURCE_OBSERVATION_INVALID', 'catalog_mismatch') from None
    # Freshness is checked above, but timestamps are not configuration drift.
    current['source_configuration_sha256'] = common.digest(source)
    return current


def removal_is_effective_dated(evidence):
    """Require a child mapping capable of carrying the deletion date control.

    Live acceptance established that this criteria endpoint requires Effective-Of
    on DELETE even when its loader registration incorrectly says N. Registration
    is loader configuration, not proof of the service's date-effectivity contract.
    """
    mapping = evidence.get('overrides', {}).get(CHILD, {}) if isinstance(evidence, dict) else {}
    if isinstance(mapping, dict) and mapping.get('EvidenceSource') == 'CORE_SCHEMA':
        require(mapping.get('SupportedActionsCode') == 'MERGE_DELETE'
                and mapping.get('EffectiveOfSupported') is True,
                'PROFILE_CHILD_DATE_SCHEMA_MISMATCH', 'catalog_mismatch')
        return True
    value = mapping.get('EffectiveDated') if isinstance(mapping, dict) else None
    require(value in ('Y', 'N'), 'PROFILE_CHILD_DATE_MAPPING_REQUIRED', 'catalog_mismatch')
    require(value == 'Y', 'PROFILE_CHILD_DATE_REGISTRATION_REPAIR_REQUIRED', 'catalog_mismatch')
    return True


def qualify_root_update_payload(mapping, rows, metadata):
    """Check changed business fields, preserving the qualified loader identity.

    Synthetic action, effectivity and import-key controls do not enter the ADF
    body. Like Course updates, an unchanged LOCAL identity is not a requested
    business-field change. qualify() independently verifies its schema role,
    value and resolved item address before this check; this does not permit
    changing the identity or require a shared create/update exclusion.
    """
    contract = metadata.get('root_attribute_contract') if isinstance(metadata, dict) else None
    require(isinstance(contract, dict) and contract,
            'PROFILE_LOADER_PAYLOAD_CONTRACT_REQUIRED', 'catalog_mismatch')
    excluded = {value.strip().casefold() for value in mapping['ExcludeInPayload'].split(',')}
    controls = {'RestAction', 'effectiveOf', IMPORT_KEY}
    identity = mapping.get('SurrogateId')
    require(identity in ('assignmentProfileId', 'assignmentProfileNumber'),
            'PROFILE_LOADER_KEY_MAPPING_REQUIRED', 'catalog_mismatch')
    for row in rows:
        for field in sorted(set(row) - controls - {identity}):
            if field.casefold() in excluded:
                continue
            attr = contract.get(field)
            require(isinstance(attr, dict) and attr.get('updatable') is True
                    and attr.get('allowChanges') == 'always',
                    'PROFILE_LOADER_PAYLOAD_FIELD_NOT_UPDATABLE', 'catalog_mismatch', [ROOT, field])


def qualify(evidence, schema, rows, preview):
    """Resolve loader paths and compare them to the independent lifecycle plan.

    Number-key registrations use their literal root/parent profile number.
    The earlier explicit URL-only import-key contract remains supported.
    Numeric business IDs are never replaced by opaque URL keys.
    """
    require(isinstance(evidence, dict)
            and evidence.get('origin') == preview['context']['origin']
            and evidence.get('environment') == preview['context']['environment']
            and evidence.get('schema_sha256') == common.digest(schema_contract(schema))
            and set(evidence.get('overrides', {})) == set(rows),
            'PROFILE_REGISTRATION_EVIDENCE_REQUIRED', 'catalog_mismatch')
    root = evidence['overrides'][ROOT]
    for name in rows:
        mapping = evidence['overrides'][name]
        if name == CHILD and isinstance(mapping, dict) and mapping.get('EvidenceSource') == 'CORE_SCHEMA':
            require(mapping == schema_child_mapping(schema),
                    'PROFILE_CHILD_SCHEMA_MAPPING_MISMATCH', 'catalog_mismatch', [name])
            continue
        require(isinstance(mapping, dict)
                and all(field in mapping for field in ('PostUrl', 'PatchUrl')),
                'PROFILE_DEPLOYED_URL_MAPPING_REQUIRED', 'catalog_mismatch')
        require('ExcludeInPayload' in mapping
                and mapping['ExcludeInPayload'] is not None
                and isinstance(mapping['ExcludeInPayload'], str),
                'PROFILE_DEPLOYED_PAYLOAD_MAPPING_REQUIRED', 'catalog_mismatch')
        excluded = {value.strip().casefold() for value in mapping['ExcludeInPayload'].split(',') if value.strip()}
        controls = {'RestAction', 'effectiveOf', IMPORT_KEY, 'assignmentProfileId',
                    'assignmentProfileNumber', 'assignmentProfileCriteriaId'}
        payload_fields = set().union(*(set(row) - controls for row in rows[name]))
        require(not excluded.intersection(field.casefold() for field in payload_fields),
                'PROFILE_REQUESTED_FIELD_EXCLUDED', 'catalog_mismatch')
    field = loader_keys.root_key(schema)
    require(root.get('SurrogateId') == field
            and root.get('EffectiveDated') == 'Y',
            'PROFILE_LOADER_KEY_MAPPING_REQUIRED', 'catalog_mismatch')
    require(root.get('PostUrl') in (None, ''),
            'PROFILE_LOADER_CREATE_MAPPING_REVIEW_REQUIRED', 'catalog_mismatch')
    override = root.get('PatchUrl')
    row = rows[ROOT][0]
    if override in (None, ''):
        path = '/' + ROOT + '/' + quote(str(row[field]), safe='')
    else:
        require(override == PATCH_URL, 'PROFILE_LOADER_URL_MAPPING_REQUIRED', 'catalog_mismatch')
        excluded = {v.strip() for v in str(root.get('ExcludeInPayload', '')).split(',')}
        require(IMPORT_KEY in excluded, 'PROFILE_LOADER_URL_KEY_MUST_BE_EXCLUDED', 'catalog_mismatch')
        attrs = [a for a in schema.attributes[ROOT] if a.get('AttributeName') == IMPORT_KEY]
        require(len(attrs) == 1 and attrs[0].get('AttributeDatatype') == 'ORA_VARCHAR'
                and attrs[0].get('AttributeType') == 'ORA_USER_KEY',
                'PROFILE_LOADER_URL_KEY_MAPPING_REQUIRED', 'catalog_mismatch')
        require(row[IMPORT_KEY] == item_key(preview), 'PROFILE_LOADER_ITEM_ADDRESS_MISMATCH', 'catalog_mismatch')
        path = override.replace('<' + IMPORT_KEY + '>', row[IMPORT_KEY])
    require(rules.BASE + path == preview['profile_path'],
            'PROFILE_LOADER_ITEM_ADDRESS_MISMATCH', 'catalog_mismatch')
    require(str(row[field]) == str(preview['profile_number'] if field == 'assignmentProfileNumber' else preview['profile_id']),
            'PROFILE_LOADER_IDENTITY_MISMATCH', 'catalog_mismatch')
    resolved = [path]
    if CHILD in rows:
        child = evidence['overrides'][CHILD]
        parent_field = loader_keys.parent_key(schema)['AttributeName']
        require(parent_field == field
                and child.get('ParentId') == parent_field
                and child.get('SurrogateId') == 'assignmentProfileCriteriaId'
                and (child.get('EvidenceSource') == 'CORE_SCHEMA'
                     or child.get('PostUrl') in (None, '') and child.get('PatchUrl') in (None, '')),
                'PROFILE_LOADER_CHILD_URL_MAPPING_REQUIRED', 'catalog_mismatch')
        removals = iter(part['path'] for part in preview['payload']['parts'][1:])
        for value in rows[CHILD]:
            require(value[parent_field] == row[field]
                    and value[IMPORT_KEY] == row[IMPORT_KEY],
                    'PROFILE_LOADER_PARENT_LINK_REQUIRED', 'catalog_mismatch')
            child_path = path + '/child/' + CHILD
            if value['RestAction'] == 'DELETE':
                dated = removal_is_effective_dated(evidence)
                require(('effectiveOf' in schema.sections_by_discriminator[CHILD].attribute_names) == dated,
                        'PROFILE_CHILD_DATE_SCHEMA_MISMATCH', 'catalog_mismatch')
                require((value.get('effectiveOf') == 'RangeMode=DELETE_CHANGES') if dated
                        else 'effectiveOf' not in value,
                        'PROFILE_CHILD_DATE_CONTROL_MISMATCH', 'catalog_mismatch')
                child_path += '/' + quote(str(value['assignmentProfileCriteriaId']), safe='')
                require(child_path == next(removals, None),
                        'PROFILE_LOADER_CHILD_ADDRESS_MISMATCH', 'catalog_mismatch')
            resolved.append(child_path)
    qualify_root_update_payload(root, rows[ROOT], preview.get('metadata'))
    return resolved
