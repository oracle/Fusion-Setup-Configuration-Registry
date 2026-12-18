"""Published SPL key contract; no APEX edits, key inference or loader transport."""
from catalog_access import fingerprint
from community_registration_contract import resolve_parent_post

ROOT = 'learningSelfPacedItems'
from self_paced_registration_audit import IMPORT_KEYS, inventory, qualify
import self_paced_create_linkage as create_linkage


def import_key_mapping(request, schema, describe, *, audit=None, qualification=None, now=None):
    """Qualify declared routing roles; do not infer publication from absent flags."""
    from community_create_resolver import attributes, resource
    root = resource(describe, ROOT)
    key = request['inputs'][create_linkage.KEY]
    for name, node in ((ROOT, root), ('content', root.get('children', {}).get('content', {}))):
        details = schema.attributes[name]
        registered = [a for a in details if a.get('AttributeName') == create_linkage.KEY]
        number = [a for a in details if a.get('AttributeName') == 'learningItemNumber']
        if (len(registered) != 1 or len(number) != 1
                or number[0].get('UserKeyAttrNames') != create_linkage.KEY
                or schema.sections_by_discriminator[name].attribute_names.count(create_linkage.KEY) != 1
                or registered[0].get('AttributeType') != 'ORA_USER_KEY'
                or registered[0].get('MandatoryStatusCode') != 'ORA_N'
                or str(registered[0].get('DataType', '')).casefold() != 'string'
                or create_linkage.KEY in attributes(node)):
            raise ValueError('SPL-LINKAGE: shared import key must map parent LOCAL and content PARENT numbers')
        entry = registered[0]
        if (str(entry.get('IncludeInPayload')).casefold() in ('true', 'y', 'yes', '1')
                or str(entry.get('ExcludeInPayload')).casefold() in ('false', 'n', 'no', '0')):
            raise ValueError('SPL-LINKAGE: contradictory import-key payload inclusion')
        if entry.get('DataLength') is not None:
            try:
                length = int(entry['DataLength'])
            except (TypeError, ValueError):
                raise ValueError('SPL-LINKAGE: invalid registered key length')
            if length < len(key):
                raise ValueError('SPL-LINKAGE: generated key exceeds current registered length')
        if name == 'content':
            parent_number = number[0]
            if ('learningItemNumber' in attributes(node)
                    or str(parent_number.get('IncludeInPayload')).casefold() in ('true', 'y', 'yes', '1')
                    or str(parent_number.get('ExcludeInPayload')).casefold() in ('false', 'n', 'no', '0')):
                raise ValueError('SPL-LINKAGE: content.learningItemNumber must remain outside the REST payload')
    if create_linkage.generated(request):
        if audit is None:
            raise ValueError('SPL-GENERATED-OMISSION: complete registration audit and current source qualification required')
        qualify(request, audit, qualification, now)
        for section in (ROOT, 'content'):
            number = next(a for a in schema.attributes[section] if a['AttributeName'] == 'learningItemNumber')
            allowed = ('ORA_N', 'ORA_Y') if section == ROOT else ('ORA_N',)
            if number.get('MandatoryStatusCode') not in allowed:
                raise ValueError(f'SPL-GENERATED-NUMBER: {section}.learningItemNumber expected '
                                 f'MandatoryStatusCode in {allowed}; observed {number.get("MandatoryStatusCode")!r}')
        number = attributes(root).get('learningItemNumber', {})
        if not number:
            raise ValueError('SPL-GENERATED-NUMBER: parent number Describe metadata missing')
        if any(flag in number and not isinstance(number[flag], bool) for flag in ('mandatory', 'inputRequired')):
            raise ValueError('SPL-GENERATED-NUMBER: malformed parent REST mandatory/inputRequired flags')
    return {'mode': request['create_linkage'], 'parent_routing_fields': [create_linkage.KEY],
            'content_routing_fields': ([create_linkage.KEY] if create_linkage.generated(request) else ['learningItemNumber', create_linkage.KEY]), 'readback_identity': 'learningItemNumber',
            'matching_identity': create_linkage.matching_identity(request),
            'content_omitted_fields': ['contentId', 'SelfPacedContentImportKey'],
            'payload_exclusion': 'registration_and_attributed_owner_evidence'}


def contract(schema, registration, *, content=False, binaries=False, all_sections=False, describe=None, request=None, qualification=None, now=None):
    content = content or binaries
    all_sections = all_sections or binaries
    import_mode = create_linkage.selected(request) if request is not None else False
    if import_mode and (not content or not all_sections):
        raise ValueError('SPL-LINKAGE: complete parent/content registration required')
    resolve_parent_post(schema, registration, ROOT, 'ORA_HCM_REST')
    sections = tuple(s.discriminator for s in schema.sections) if all_sections else (ROOT, 'content') if content else (ROOT,)
    if all_sections:
        from self_paced_workbook import section_contract
        headers = section_contract(schema, describe)
    keys = [(ROOT, 'learningItemNumber', 'ORA_SURROGATE_KEY', 'LOCAL')]
    if content:
        child = schema.components.get('content', {})
        if (child.get('BusObjFileDiscriminator') != 'content'
                or child.get('ParentBusObjFileDiscriminator') != ROOT
                or child.get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE')):
            raise ValueError('SPL-REGISTRATION: content hierarchy/actions differ from the qualified contract')
        keys += [('content', 'contentId', 'ORA_SURROGATE_KEY', 'LOCAL'),
                 ('content', 'learningItemNumber', 'ORA_PARENT_SURROGATE_KEY', 'PARENT')]
    if binaries:
        component = schema.components.get('contentBinaries', {})
        if (component.get('BusObjFileDiscriminator') != 'contentBinaries'
                or component.get('ParentBusObjFileDiscriminator') != 'content'
                or component.get('SupportedActionsCode') not in ('MERGE', 'MERGE_DELETE')):
            raise ValueError('SPL-REGISTRATION: binary hierarchy/actions differ from the qualified contract')
        keys += [('contentBinaries', 'AttachedDocumentId', 'ORA_SURROGATE_KEY', 'LOCAL'),
                 ('contentBinaries', 'contentId', 'ORA_PARENT_SURROGATE_KEY', 'PARENT')]
    has_import_keys = False
    for section in sections:
        names = set(schema.sections_by_discriminator[section].attribute_names)
        names.update(a.get('AttributeName') for a in schema.attributes.get(section, ()))
        if IMPORT_KEYS & names:
            has_import_keys = True
            for key in IMPORT_KEYS & names:
                found = [a for a in schema.attributes.get(section, ()) if a.get('AttributeName') == key]
                if (all_sections and section == 'learningItemDFF'
                        and headers[section]['actions'] == 'HEADER_ONLY' and not found):
                    continue  # Dynamic DFF has no loader component; no populated row is permitted.
                populated = section == ROOT or content and section == 'content' or binaries and section == 'contentBinaries'
                if (len(found) != 1 or found[0].get('MandatoryStatusCode') not in ('ORA_N', 'ORA_Y')
                        or populated and found[0].get('MandatoryStatusCode') != 'ORA_N'
                        or found[0].get('AttributeType') != 'ORA_USER_KEY'):
                    raise ValueError('SPL-REGISTRATION: required or changed import keys need a new linkage contract')
    qualified = None
    if has_import_keys:
        if not all_sections or not request:
            raise ValueError('SPL-REGISTRATION: published import keys require owner qualification of serialization and linkage')
        audit = inventory(schema, registration, describe or {})
        qualified = qualify(request, audit, qualification, now)
    if import_mode and not has_import_keys:
        raise ValueError('SPL-LINKAGE: import keys are not published')
    routing = import_key_mapping(request, schema, describe, audit=audit if has_import_keys else None,
        qualification=qualification, now=now) if import_mode else None
    if binaries:
        for section in ('content', 'contentBinaries'):
            details = schema.attributes.get(section, ())
            key = [a for a in details if a.get('AttributeName') == 'SelfPacedContentImportKey']
            if (schema.sections_by_discriminator[section].attribute_names.count('SelfPacedContentImportKey') != 1
                    or len(key) != 1 or key[0].get('AttributeType') != 'ORA_USER_KEY'
                    or key[0].get('MandatoryStatusCode') != 'ORA_N'):
                raise ValueError('SPL-REGISTRATION: content/binary user key mapping required')
        for section, surrogate in (('content', 'contentId'), ('contentBinaries', 'contentId')):
            match = [a for a in schema.attributes[section] if a.get('AttributeName') == surrogate]
            if len(match) != 1 or match[0].get('UserKeyAttrNames') != 'SelfPacedContentImportKey':
                raise ValueError('SPL-REGISTRATION: binary parent user key mapping required')
    for section, name, kind, reference in keys:
        attrs = [a for a in schema.attributes[section] if a.get('AttributeName') == name]
        if (schema.sections_by_discriminator[section].attribute_names.count(name) != 1 or len(attrs) != 1
                or attrs[0].get('AttributeType') != kind or attrs[0].get('AttributeMapKeyReferenceType') != reference):
            raise ValueError('SPL-REGISTRATION: unqualified key semantics: ' + section + '.' + name)
    # Retain all semantic attributes, including mandatory flags, derivation and
    # REST exclusion metadata. Strip transport metadata only; tuples normalize to lists.
    def semantic(value):
        if isinstance(value, dict):
            return {k: semantic(v) for k, v in value.items() if k not in ('links', '@context')}
        if isinstance(value, (list, tuple)):
            return [semantic(v) for v in value]
        return value
    shape = {'businessObjectId': str(schema.business_object_id),
             'templateId': getattr(schema, 'ucm_content_id', None),
             'sections': {k: list(schema.sections_by_discriminator[k].attribute_names) for k in sections},
             'attributes': {k: semantic(schema.attributes.get(k, ())) for k in sections},
             'components': {k: semantic(schema.components.get(k)) for k in sections}}
    if all_sections:
        shape['serialized_sections'] = headers
    result = {'version': 2 if all_sections else 1, 'linkage': 'learningItemNumber', 'fingerprint': fingerprint(shape),
            'businessObjectId': shape['businessObjectId'], 'templateId': shape['templateId'],
            'keys': {s + '.' + n: [k, r] for s, n, k, r in keys}}
    if all_sections:
        result['serialized_sections'] = headers
    if qualified:
        result.update(version=3, fingerprint=qualified['fingerprint'], qualification=qualified)
    if routing:
        result.update(version=create_linkage.version(request), linkage=create_linkage.matching_identity(request), create_linkage=routing,
                      fingerprint=fingerprint({'version': create_linkage.version(request),
                                               'semantic_fingerprint': qualified['fingerprint'],
                                               'create_linkage': routing}))
    if binaries:
        result['binaryParentLinkage'] = 'SelfPacedContentImportKey'
    return result


def require_same(expected, current):
    if not expected or expected != current:
        raise ValueError('SPL-REGISTRATION: registration/template changed; prepare and approve a new preview')
