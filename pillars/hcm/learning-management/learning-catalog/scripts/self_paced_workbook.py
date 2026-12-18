"""SPL source preparation and all-section header checks; Core owns serialization."""
from pathlib import Path
from catalog_access import fingerprint
import self_paced_create_linkage as linkage

from community_create_handoff import shared

ROOT = 'learningSelfPacedItems'
REQUIRED_SECTIONS = {ROOT: None, 'content': ROOT, 'obsPersonDetails': 'content',
                      'assets': 'content', 'assetBinaries': 'assets', 'contentBinaries': 'content',
                      'learnerFeedback': ROOT, 'learningItemDFF': ROOT, 'relatedMaterials': ROOT}
OPTIONAL_EMPTY_SECTIONS = {'relatedMaterialsBinaries': 'relatedMaterials'}
QUALIFIED_SECTIONS = {**REQUIRED_SECTIONS, **OPTIONAL_EMPTY_SECTIONS}


def core_metadata():
    return shared('spl_workbook_metadata', 'core/data-loader/scripts/data_loader_metadata.py')


def section_contract(schema, describe=None):
    """Bind every published section, including those carrying no business rows."""
    core = core_metadata()
    result = {}
    for section in schema.sections:
        name = section.discriminator
        component = schema.components.get(name, {})
        header_only = None
        if not component and name == 'learningItemDFF':
            # The published DAT template includes this dynamic DFF section,
            # but Core has no loader component for it. Qualify only its empty
            # header through current public Describe; no DFF write is enabled.
            child = (describe or {}).get('Resources', {}).get(ROOT, {}).get('children', {}).get(name, {})
            props = child.get('properties', {})
            if props.get('FND_ACFF_Type') == 'DFF' and props.get('FND_ACFF_ApplicationShortName') == 'WLF':
                header_only = fingerprint(child)
                component = {'BusObjFileDiscriminator': name, 'ParentBusObjFileDiscriminator': ROOT,
                             'SupportedActionsCode': 'HEADER_ONLY'}
        headers = tuple(core.normalize_attribute_name(v) for v in section.attribute_names)
        if (name in result or name not in QUALIFIED_SECTIONS or not headers
                or len(set(headers)) != len(headers) or any(not v for v in headers)
                or component.get('BusObjFileDiscriminator') != name
                or (component.get('ParentBusObjFileDiscriminator') or None) != QUALIFIED_SECTIONS[name]
                or component.get('SupportedActionsCode') not in (('HEADER_ONLY',) if header_only else ('MERGE', 'MERGE_DELETE'))):
            raise ValueError(f'SPL-HEADERS: section {name!r}: expected unique headers, '
                             f'qualified parent {QUALIFIED_SECTIONS.get(name)!r} and supported actions; '
                             f'observed parent {component.get("ParentBusObjFileDiscriminator")!r}, '
                             f'actions {component.get("SupportedActionsCode")!r}; '
                             f'known={name in QUALIFIED_SECTIONS}, duplicate={name in result}')
        if name in OPTIONAL_EMPTY_SECTIONS:
            child = (describe or {}).get('Resources', {}).get(ROOT, {}).get('children', {}).get(
                'relatedMaterials', {}).get('children', {}).get(name)
            details = schema.attributes.get(name, ())
            registered = [a.get('AttributeName') for a in details]
            business = set(headers) - {'RestAction'}
            business = {h for h in business if not core.is_source_reference_attribute(h)}
            if (not isinstance(child, dict) or not child
                    or len(registered) != len(set(registered))
                    or not business <= set(registered)):
                raise ValueError(f'SPL-HEADERS: {name}: current relatedMaterials child Describe '
                                 'and unique loader metadata for every business header required')
        supported = [v for v in headers if not core.is_source_reference_attribute(v)]
        if not supported:
            raise ValueError('SPL-HEADERS: section has no supported headers')
        result[name] = {'headers': supported, 'parent': QUALIFIED_SECTIONS[name],
                        'actions': component['SupportedActionsCode']}
        if header_only:
            result[name]['describe_fingerprint'] = header_only
    if ROOT not in result:
        raise ValueError('SPL-HEADERS: registered parent required')
    if any(v['parent'] is not None and v['parent'] not in result for v in result.values()):
        raise ValueError('SPL-HEADERS: missing serialized ancestor')
    return result


def validate_sections(sections, contract):
    """Check captured headers even when the section has zero rows."""
    core, seen = core_metadata(), set()
    if not isinstance(contract, dict) or ROOT not in contract:
        raise ValueError('SPL-HEADERS: all-section registration evidence required')
    for name, headers in sections:
        if (name in seen or name not in contract or name not in QUALIFIED_SECTIONS
                or not isinstance(headers, (tuple, list)) or not headers
                or any(not isinstance(h, str) or not h.strip() for h in headers)):
            raise ValueError('SPL-HEADERS: unknown, repeated or empty section/header')
        seen.add(name)
        normalized = [core.normalize_attribute_name(h) for h in headers]
        qualified = contract[name]
        if (len(set(normalized)) != len(normalized)
                or any(core.is_source_reference_attribute(h) for h in normalized)
                or not set(normalized) <= set(qualified['headers'])
                or qualified.get('parent') != QUALIFIED_SECTIONS[name]
                or qualified.get('actions') not in ('MERGE', 'MERGE_DELETE', 'HEADER_ONLY')
                or qualified.get('actions') == 'HEADER_ONLY' and (name != 'learningItemDFF' or not qualified.get('describe_fingerprint'))):
            raise ValueError('SPL-HEADERS: unsupported helper, attribute or hierarchy')
    if ROOT not in seen:
        raise ValueError('SPL-HEADERS: captured parent section required')


def prepare(schema, values, output, *, describe=None, registration_contract=None):
    """Write a new workbook, retaining registered empty tabs without helper columns.

    values maps a discriminator to its exact, already-qualified business row.
    Do not silently drop user-supplied helpers, unknown fields or child sections.
    """
    contract, core = section_contract(schema, describe), core_metadata()
    generated = linkage.generated_contract(registration_contract)
    sparse = (registration_contract or {}).get('qualification', {}).get('source') == 'self_paced_registration_audit.observe_deployed'
    if registration_contract and registration_contract.get('linkage') == linkage.KEY and not generated:
        raise ValueError('SPL-HEADERS: stale generated-number registration; requalify before capture')
    if generated and registration_contract.get('serialized_sections') != contract:
        raise ValueError('SPL-HEADERS: generated capture requires the complete qualified header contract')
    allowed = {ROOT, 'content', 'learnerFeedback'}
    if generated and registration_contract.get('binaryParentLinkage') == 'SelfPacedContentImportKey':
        allowed.add('contentBinaries')
    if not isinstance(values, dict) or ROOT not in values or set(values) - set(contract):
        raise ValueError('SPL-HEADERS: explicit registered parent/child rows required')
    records = {}
    for name, entry in contract.items():
        if name in values:
            if name not in allowed or entry['actions'] == 'HEADER_ONLY':
                raise ValueError('SPL-HEADERS: unsupported child is qualified only as an empty section')
            row = values[name]
            if not isinstance(row, dict) or not row:
                raise ValueError('SPL-HEADERS: supplied rows must be populated')
            if name == 'learnerFeedback':
                from self_paced_evaluation import FIELDS
                keys = {'learningItemNumber', linkage.KEY} & row.keys()
                if (len(keys) != 1 or set(row) != set(FIELDS) | keys | {'RestAction'}
                        or row.get('RestAction') != 'POST'
                        or any(not isinstance(v, str) or not v.strip() for v in row.values())):
                    raise ValueError('SPL-HEADERS: complete qualified evaluation configuration required')
            headers = tuple(row)
            # Includes helpers supplied with blank/null values: reject, never remove.
            if any(not isinstance(h, str) or not h.strip() for h in headers):
                raise ValueError('SPL-HEADERS: supplied header must be a nonempty string')
            normalized = [core.normalize_attribute_name(h) for h in headers]
            if (len(set(normalized)) != len(normalized) or not set(normalized) <= set(entry['headers'])
                    or any(core.is_source_reference_attribute(h) for h in normalized)):
                raise ValueError('SPL-HEADERS: unsupported supplied attribute')
            columns = tuple(h for h in entry['headers'] if not sparse or h in row)
            records[name] = ((columns, tuple(row.get(h, '') for h in columns))
                             if generated else (headers, tuple(row.values())))
        else:
            records[name] = (tuple(entry['headers']), None)
    validate_sections([(name, record[0]) for name, record in records.items()], contract)
    output = Path(output)
    if output.exists():
        raise ValueError('SPL-HEADERS: preserve the existing workbook; use a new execution directory')
    book = shared('spl_workbook_writer', 'pillars/hcm/learning-management/learning-management-common/scripts/learning_workbook.py')
    book.write_sample_workbook(schema, records, output)
    return contract
