"""Read-only SPL registration inventory and request-bound semantic qualification.

An audit inventories discrepancies; it never supplies owner findings or enables
writes by itself. Core owns metadata collection, capture and serialization.
"""
from collections import Counter
from catalog_access import fingerprint, validate_envelope
from self_paced_workbook import ROOT, REQUIRED_SECTIONS, QUALIFIED_SECTIONS, core_metadata, section_contract

IMPORT_KEYS = frozenset({'SelfPacedImportKey', 'SelfPacedContentImportKey', 'SelfPacedAssetImportKey'})
DATE_CONTROLS = frozenset({'effectiveOf', 'EffectiveStartDate', 'EffectiveEndDate'})
PROVIDER = 'learning-catalog.manage-self-paced-learning'
OMISSION_CHECKS = frozenset({'application_number_generation', 'loader_number_omission',
    'same_file_import_key_only_linkage', 'generated_number_payload_omission'})
DEPLOYED_SOURCE = 'self_paced_registration_audit.observe_deployed'
ORDINARY_SOURCE = 'self_paced_registration_audit.observe_ordinary'
PATCH_CONTRACT = 'https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningselfpaceditems-learningselfpaceditemsuniqid-patch.html'


def unused_template_attributes(request, audit):
    """Stale template-only root columns are harmless when they are not inputs."""
    return sorted(row['attribute'] for row in audit['rows']
                  if row['section'] == ROOT and row['in_template'] and not row['loader']
                  and 'missing_loader_metadata' in row['findings']
                  and row['attribute'] not in request.get('inputs', {})
                  and row['attribute'] not in IMPORT_KEYS | DATE_CONTROLS | {'learningItemNumber', 'RestAction'})


def observe_deployed(request, envelope, schema, registration, describe, now=None):
    """Bind current metadata, without inventing source or deployment findings.

    Fusion assigns an omitted business number. The registration contract still
    validates the published user keys, parent links, actions and payload shape.
    """
    from copy import deepcopy
    from self_paced_create_linkage import generated, qualification_version, matching_identity
    if not generated(request) or not validate_envelope(request, envelope, now):
        raise ValueError('SPL-REGISTRATION: fresh generated-create request required')
    audit = inventory(schema, registration, describe)
    result = {k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')}
    result.update(version=qualification_version(request), provider=PROVIDER,
                  source=DEPLOYED_SOURCE, report_reference='current:deployed-registration-and-describe',
                  semantic_fingerprint=audit['fingerprint'], linkage=matching_identity(request),
                  omitted_unregistered_template_attributes=unused_template_attributes(request, audit))
    qualify(request, audit, result, now)
    return result


def ordinary_review(request, audit, date_transport=None, now=None):
    """Compute operation/key/header findings from current deployed metadata.

    Current public registration and override qualify the standard transport
    contract. Optional owner evidence verifies private persisted mappings.
    Neither a public lookup label nor a template column proves batch execution.
    """
    from self_paced_create_linkage import generated, selected, matching_identity
    from self_paced_fields import metadata
    from self_paced_state import proposed
    if generated(request) or request.get('operation') not in ('create', 'update', 'activate', 'deactivate'):
        raise ValueError('SPL-REGISTRATION: ordinary explicit create or existing-item operation required')
    payload = proposed(request, verify_content=False)
    operation = payload['RestAction']
    omitted = unused_template_attributes(request, audit)
    tolerated = {ROOT + '.' + name + ': missing_loader_metadata' for name in omitted}
    if set(audit['issues']) - tolerated:
        raise ValueError('SPL-REGISTRATION: unresolved current attribute inventory')
    if {'name': 'create' if operation == 'POST' else 'update', 'method': operation} not in audit['rest_actions'].get('collection' if operation == 'POST' else 'item', []):
        raise ValueError('SPL-REGISTRATION: current Describe does not advertise the requested operation')
    rows = {(r['section'], r['attribute']): r for r in audit['rows']}
    def entry(section, name):
        row = rows.get((section, name), {})
        if not row.get('in_template') or len(row.get('loader', [])) != 1:
            raise ValueError('SPL-REGISTRATION: missing or ambiguous mapping: ' + section + '.' + name)
        return row, row['loader'][0]
    for section, kind, reference in ((ROOT, 'ORA_SURROGATE_KEY', 'LOCAL'), ('content', 'ORA_PARENT_SURROGATE_KEY', 'PARENT')):
        row, key = entry(section, 'learningItemNumber')
        if key.get('AttributeType') != kind or key.get('AttributeMapKeyReferenceType') != reference:
            raise ValueError('SPL-REGISTRATION: changed number linkage')
        if section == 'content' and row.get('rest'):
            raise ValueError('SPL-REGISTRATION: routing number must be outside the content body')
    for (section, name), row in rows.items():
        if name in IMPORT_KEYS and row['loader']:
            detail = row['loader'][0]
            if len(row['loader']) != 1 or detail.get('MandatoryStatusCode') != 'ORA_N' or detail.get('AttributeType') != 'ORA_USER_KEY' or row.get('rest'):
                raise ValueError('SPL-REGISTRATION: optional, body-excluded import keys required')
    for name, value in payload.items():
        if name in ('RestAction', 'effectiveOf', 'learningItemNumber'):
            continue
        row, detail = entry(ROOT, name)
        attr = row.get('rest') or {}
        metadata(name, value, attr, operation)
    date = None
    if operation == 'PATCH':
        row, detail = entry(ROOT, 'effectiveOf')
        if row.get('rest') or str(detail.get('IncludeInPayload', '')).lower() in ('true', 'y', '1'):
            raise ValueError('SPL-REGISTRATION: effectiveOf is a header control, never a REST business attribute')
        from self_paced_date_transport import validate as validate_date
        date = validate_date(request, audit, date_transport, now)
        from self_paced_state import checker
        checker.parse_effective_of(payload['effectiveOf'])
        date.update(mode=payload['effectiveOf'], public_header_contract=PATCH_CONTRACT)
    return {'operation': operation, 'linkage': matching_identity(request),
            'import_key_mode': request.get('create_linkage'), 'date_transport': date,
            'omitted_unregistered_template_attributes': omitted,
            'runtime_mapping_verified': False}


def observe_ordinary(request, envelope, schema, registration, describe, now=None):
    from copy import deepcopy
    from self_paced_create_linkage import selected, qualification_version, matching_identity
    if not validate_envelope(request, envelope, now):
        raise ValueError('SPL-REGISTRATION: fresh request-bound metadata required')
    audit = inventory(schema, registration, describe)
    date_transport = envelope.get('foundations', {}).get('date_transport')
    review = ordinary_review(request, audit, date_transport, now)
    fact = {k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')}
    fact.update(source=ORDINARY_SOURCE, provider=PROVIDER,
                version=qualification_version(request) if selected(request) else 1,
                linkage=matching_identity(request), semantic_fingerprint=audit['fingerprint'],
                report_reference=ORDINARY_SOURCE + ':' + audit['fingerprint'], review=review,
                omitted_unregistered_template_attributes=review['omitted_unregistered_template_attributes'])
    if review['date_transport'] is not None:
        fact['date_transport'] = deepcopy(date_transport)
        fact['expires_at'] = date_transport['expires_at']
    qualify(request, audit, fact, now)
    return fact


def semantic(value):
    if isinstance(value, dict):
        return {k: semantic(v) for k, v in value.items() if k not in ('links', '@context')}
    if isinstance(value, (list, tuple)):
        return [semantic(v) for v in value]
    return value


def inventory(schema, registration, describe):
    """Every serialized header AND advertised attribute, including unused children."""
    shape = {'businessObjectId': str(schema.business_object_id),
             'templateId': schema.ucm_content_id, 'registration': semantic(registration),
             'sections': [(s.discriminator, list(s.attribute_names)) for s in schema.sections],
             'attributes': semantic(schema.attributes), 'components': semantic(schema.components),
             'describe': semantic(describe)}
    legacy_fingerprint = fingerprint(shape)
    # Core regenerates mapping-row IDs for SourceRef helpers during validation.
    # They are excluded from SPL business rows; preserve their definitions and
    # every business/date-control mapping ID, but ignore this volatile row ID.
    core = core_metadata()
    for details in shape['attributes'].values():
        for detail in details:
            if core.is_source_reference_attribute(core.normalize_attribute_name(str(detail.get('AttributeName', '')))):
                detail.pop('AttrMapId', None)
    ordered_fingerprint = fingerprint(shape)
    # Loader attribute collections are keyed definitions, not wire order.
    # Fusion can return identical rows in a different order after regeneration.
    # Keep every definition (including duplicates); template/header order is
    # separately retained in shape['sections'] and remains approval-bound.
    for details in shape['attributes'].values():
        details.sort(key=lambda detail: (str(detail.get('AttributeName', '')), fingerprint(detail)))
    issues, rows = [], []
    try:
        section_contract(schema, describe)
    except ValueError as exc:
        issues.append(str(exc))
    root = describe.get('Resources', {}).get(ROOT, {})
    resources = {}
    def visit(node, name):
        resources[name] = node
        for child, value in node.get('children', {}).items():
            # Binary children retain their distinct registered ancestry.
            key = 'assetBinaries' if name == 'assets' and child == 'binaries' else 'contentBinaries' if name == 'content' and child == 'binaries' else child
            visit(value, key)
    visit(root, ROOT)
    core = core_metadata()
    for section in schema.sections:
        name = section.discriminator
        headers = [core.normalize_attribute_name(v) for v in section.attribute_names]
        attrs = schema.attributes.get(name, ())
        counts = Counter(a.get('AttributeName') for a in attrs)
        rest = {a['name']: a for a in resources.get(name, {}).get('attributes', [])}
        for attribute in sorted(set(headers) | set(counts) | set(rest)):
            details = [semantic(a) for a in attrs if a.get('AttributeName') == attribute]
            kind = ('excluded_helper' if core.is_source_reference_attribute(attribute) else
                    'loader_control' if attribute in DATE_CONTROLS | {'RestAction'} else
                    'import_key' if attribute in IMPORT_KEYS else
                    'linkage' if any('KEY' in (a.get('AttributeType') or '') for a in details) else
                    'rest_business' if attribute in rest else 'dynamic_dff' if name == 'learningItemDFF' else 'unexplained')
            findings = []
            if headers.count(attribute) > 1 or counts[attribute] > 1:
                findings.append('duplicate')
            if (attribute in headers and not details and name != 'learningItemDFF'
                    and kind not in ('loader_control', 'excluded_helper', 'dynamic_dff')):
                findings.append('missing_loader_metadata')
            if kind == 'unexplained':
                findings.append('requires_owner_classification')
            for finding in findings:
                if finding in ('duplicate', 'missing_loader_metadata'):
                    issues.append(name + '.' + attribute + ': ' + finding)
            rows.append({'section': name, 'attribute': attribute, 'classification': kind,
                         'in_template': attribute in headers, 'loader': details,
                         'rest': semantic(rest.get(attribute)), 'populated_child_supported': name in (ROOT, 'content'),
                         'findings': findings})
    component = schema.components.get(ROOT, {})
    return {'version': 1, 'fingerprint': fingerprint(shape), 'legacy_fingerprint': legacy_fingerprint,
            'ordered_fingerprint': ordered_fingerprint,
            'template_id': schema.ucm_content_id,
            'date_registration': {'business_object_id': str(schema.business_object_id),
                'object_type': registration.get('ObjectType'), 'resource': registration.get('RestTopResource'),
                'child_resource': registration.get('RestChildResource'),
                'vo_mapping_id': str(component['VoMappingId']) if component.get('VoMappingId') else None},
            'rest_actions': {k: [{'name': a.get('name'), 'method': a.get('method')} for a in root.get(k, {}).get('actions', [])]
                             for k in ('collection', 'item')},
            'sections': {s.discriminator: {'parent': schema.components.get(s.discriminator, {}).get('ParentBusObjFileDiscriminator'),
                'actions': schema.components.get(s.discriminator, {}).get('SupportedActionsCode'),
                'date_effectivity': schema.components.get(s.discriminator, {}).get('DateEffectivity'),
                'date_controls_present': sorted(set(s.attribute_names) & DATE_CONTROLS)} for s in schema.sections},
            'rows': rows, 'issues': issues, 'qualification': 'not_implied_by_inventory'}


def qualify(request, audit, evidence, now=None):
    """Reviewed owner evidence, bound to the deployed template and REST Describe.

    These findings must come from the declared readers/source review; a caller
    cannot turn a blocked audit into authorization by setting a boolean.
    """
    # Retain exact compatibility for evidence captured under the old hash.
    # This only selects a hash calculated from the current complete metadata;
    # it cannot accept an arbitrary historical fingerprint after real drift.
    prior_fingerprints = {audit.get(key) for key in ('legacy_fingerprint', 'ordered_fingerprint')
                          if isinstance(audit.get(key), str) and len(audit[key]) == 64}
    if (isinstance(evidence, dict) and isinstance(evidence.get('semantic_fingerprint'), str)
            and evidence['semantic_fingerprint'] in prior_fingerprints):
        audit = {**audit, 'fingerprint': evidence['semantic_fingerprint']}
    checks = evidence.get('checks', {}) if isinstance(evidence, dict) else {}
    from self_paced_create_linkage import selected, generated, qualification_version, matching_identity
    import_mode = selected(request)
    required = {'published_hierarchy', 'deployed_registration', 'rest_describe_alignment', 'complete_attribute_review'}
    required |= ({'same_file_explicit_number_linkage', 'explicit_number_with_import_key',
                  'import_key_outside_payload', 'parent_number_outside_payload'}
                 if import_mode else {'number_linkage', 'import_keys_optional'})
    if generated(request):
        required -= {'same_file_explicit_number_linkage', 'explicit_number_with_import_key'}
        required |= OMISSION_CHECKS | {'database_title_query_source',
                     'guarded_discovery_risk_accepted'}
    missing = set(REQUIRED_SECTIONS) - set(audit['sections'])
    unknown = set(audit['sections']) - set(QUALIFIED_SECTIONS)
    if missing or unknown:
        raise ValueError(f'SPL-REGISTRATION: incomplete or unqualified section contract; '
                         f'missing={sorted(missing)}, unknown={sorted(unknown)}')
    for section in (ROOT, 'content', 'learnerFeedback'):
        if set(audit['sections'][section]['date_controls_present']) != DATE_CONTROLS:
            raise ValueError('SPL-REGISTRATION: restored date controls missing: ' + section)
    if isinstance(evidence, dict) and evidence.get('source') == ORDINARY_SOURCE:
        review = ordinary_review(request, audit, evidence.get('date_transport'), now)
        if (not validate_envelope(request, evidence, now) or evidence.get('provider') != PROVIDER
                or evidence.get('version') != (qualification_version(request) if import_mode else 1)
                or evidence.get('semantic_fingerprint') != audit['fingerprint']
                or evidence.get('linkage') != matching_identity(request)
                or evidence.get('review') != review or not evidence.get('report_reference')
                or evidence.get('omitted_unregistered_template_attributes') != review['omitted_unregistered_template_attributes']):
            raise ValueError('SPL-REGISTRATION: ordinary observation differs from current operation/metadata')
        return {'version': evidence['version'], 'fingerprint': audit['fingerprint'], 'source': ORDINARY_SOURCE,
                'report_reference': evidence['report_reference'], 'qualification_fingerprint': fingerprint(evidence)}
    if generated(request) and isinstance(evidence, dict) and evidence.get('source') == DEPLOYED_SOURCE:
        omitted = unused_template_attributes(request, audit)
        tolerated = {ROOT + '.' + name + ': missing_loader_metadata' for name in omitted}
        if (not validate_envelope(request, evidence, now)
                or evidence.get('version') != qualification_version(request)
                or evidence.get('provider') != PROVIDER
                or evidence.get('semantic_fingerprint') != audit['fingerprint']
                or evidence.get('linkage') != matching_identity(request)
                or evidence.get('omitted_unregistered_template_attributes') != omitted
                or not evidence.get('report_reference') or set(audit['issues']) - tolerated):
            raise ValueError('SPL-REGISTRATION: current complete deployed metadata required')
        return {'version': qualification_version(request), 'fingerprint': audit['fingerprint'], 'source': DEPLOYED_SOURCE,
                'report_reference': evidence['report_reference'],
                'qualification_fingerprint': fingerprint(evidence)}
    if generated(request):
        for name in sorted(OMISSION_CHECKS | {'deployment_equivalence'}):
            finding = checks.get(name, {}) if isinstance(checks, dict) else {}
            if (not isinstance(finding, dict) or finding.get('result') != 'pass'
                    or not finding.get('evidence_ref')):
                raise ValueError('SPL-GENERATED-OMISSION: missing or unresolved source finding: ' + name)
        deployment = evidence.get('deployment', {})
        if (not isinstance(deployment, dict)
                or not isinstance(deployment.get('target_label'), str) or not deployment['target_label'].strip()
                or deployment.get('source_label') != deployment['target_label']
                or not deployment.get('target_evidence_ref') or not deployment.get('source_evidence_ref')):
            raise ValueError('SPL-GENERATED-OMISSION: exact deployed/source label correspondence and provenance required')
    if request.get('operation') in ('activate', 'update', 'deactivate'):
        required |= {'date_effective_interpretation', 'effectiveOf_outside_payload'}
    omitted = unused_template_attributes(request, audit)
    tolerated = {ROOT + '.' + name + ': missing_loader_metadata' for name in omitted}
    if (not validate_envelope(request, evidence, now) or evidence.get('version') != (qualification_version(request) if import_mode else 1)
            or evidence.get('provider') != PROVIDER or evidence.get('source') != 'reviewed_owner_evaluation'
            or not evidence.get('report_reference') or evidence.get('semantic_fingerprint') != audit['fingerprint']
            or evidence.get('linkage') != matching_identity(request) or set(audit['issues']) - tolerated
            or (omitted and evidence.get('omitted_unregistered_template_attributes') != omitted)
            or not isinstance(checks, dict)
            or any(not isinstance(checks.get(k), dict) or checks[k].get('result') != 'pass'
                   or not checks[k].get('evidence_ref') for k in required)):
        raise ValueError('SPL-REGISTRATION: current complete registration/source qualification required; owner findings must resolve linkage and operation-specific date semantics')
    if request.get('operation') in ('activate', 'update', 'deactivate'):
        # Owner check labels do not bypass field eligibility or typed mapping
        # validation. Both qualification paths apply the same PATCH review.
        ordinary_review(request, audit, evidence.get('date_transport'), now)
    return {'version': qualification_version(request) if import_mode else 1, 'fingerprint': audit['fingerprint'],
            'source': 'reviewed_owner_evaluation', 'report_reference': evidence['report_reference'],
            'qualification_fingerprint': fingerprint(evidence)}
