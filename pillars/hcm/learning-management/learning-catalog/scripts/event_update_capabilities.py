"""Current update coverage and explicit owner/transport blockers, read-only."""
from copy import deepcopy
from community_create_resolver import attributes, resource
from event_operation_qualification import assess, metadata_fingerprint


def transport(schema, describe, *, context=None, observations=(), operation='parent_upsert'):
    root = resource(describe, 'learningEvents')
    actions = root.get('collection', {}).get('actions', [])
    upsert = [a for a in actions if a.get('method') == 'POST'
              and a.get('header') == 'Upsert-Mode=true']
    columns = list(schema.sections_by_discriminator['learningEvents'].attribute_names)
    child = schema.sections_by_discriminator.get('activities')
    child_columns = list(child.attribute_names) if child else []
    context = context or {'metadata_fingerprint': metadata_fingerprint(schema, describe),
                         'business_object_id': str(getattr(schema, 'business_object_id', ''))}
    qualification = assess(operation, context, observations)
    if context.get('schema_fingerprint') not in (None, metadata_fingerprint(schema, describe)):
        qualification = {'operation': operation, 'status': 'Unverified', 'write_authorized': False,
                         'missing': ['Current schema/Describe changed; recollect qualification'], 'evidence': []}
    return {**qualification, 'contract': 'event-upsert-qualification-v2',
            'rest_advertises_upsert': len(upsert) == 1,
            'registered_root_controls': [v for v in ('RestAction', 'effectiveOf', 'Upsert-Mode') if v in columns],
            'activity_effective_of_count': child_columns.count('effectiveOf'),
            'missing_contracts': qualification.get('missing', []),
            'reason': 'Missing template columns alone do not establish unsupported transport. '
                      'Inspect owner mappings/overrides, captured files and exact-key acceptance separately. '
                      'Qualification reports never authorize a write.'}


def owner(name):
    if name in ('learningItemPublisher', 'learningItemSupportedLanguages', 'eventTrainingSupplierNumber'):
        return 'Consuming choices plus enabled/effective reference owner'
    if name in ('learningItemNotificationPattern', 'learningItemBusinessDriver', 'learningItemLearningLevel'):
        return 'Describe-advertised consuming LOV plus enabled/effective lookup owner'
    if 'CatalogProfile' in name:
        return 'CAP replacement access and administrator-impact owner'
    if any(v in name for v in ('Author', 'Coord')):
        return 'Person identity/access and collaborator owner'
    if any(v in name for v in ('Visibility', 'Approval', 'Withdrawal', 'Enrollment', 'Questionnaire')):
        return 'Audience/enrollment/withdrawal policy and learner-impact owner'
    if any(v in name for v in ('Completion', 'Certificate', 'Signal', 'Badging')):
        return 'Completion workflow/certificate owner and learner outcome verification'
    return 'Field-specific business semantics and registered transport owner'


def matrix(schema, describe, *, ui_groups=None, context=None, observations=()):
    observations = tuple(observations)
    from event_update_contract import FIELDS
    from event_activity_update import BASE_FIELDS
    from event_activity_policies import FIELDS as POLICY_FIELDS
    ACTIVITY_FIELDS = BASE_FIELDS | POLICY_FIELDS
    root = resource(describe, 'learningEvents')
    rows = []
    for section, node in [('learningEvents', root), ('activities', root.get('children', {}).get('activities', {}))]:
        registered = set(schema.sections_by_discriminator[section].attribute_names) if section in schema.sections_by_discriminator else set()
        for name, field in attributes(node).items():
            writable = field.get('updatable') is True and field.get('allowChanges') == 'always'
            adapter = name in (FIELDS if section == 'learningEvents' else ACTIVITY_FIELDS)
            status = ('not-editable' if not writable else 'blocked' if name not in registered or not adapter
                      else 'implemented' if section == 'learningEvents' else 'conditional')
            rows.append({'section': section, 'field': name, 'status': status,
                         'registered': name in registered, 'describe_writable': writable,
                         'eligible_states': ['ORA_DRAFT'] if adapter else [],
                         'visibility': ['PUBLIC'] if adapter else [],
                         'delivery': ['ORA_IN_PERSON'] if adapter else [],
                         'owner_validation': owner(name),
                         'transport': 'Core Data Loader parent PATCH' if section == 'learningEvents' and adapter
                                      else 'Child PATCH requires its own effectiveOf; additions/removals require owner acceptance',
                         'dependencies': ['Fresh baseline', 'Current Describe/registration', 'Core captured-file validation'],
                         'impact': 'Exact changed fields only; state/delivery/audience transitions remain separately blocked',
                         'readback': 'Exact requested values, saved identities and all untouched stable parent/activity fields',
                         'live_acceptance': 'Consult per-fixture receipts; metadata presence is not live acceptance',
                         'blocker': None if status == 'implemented' else
                             'Read-only/derived identity' if status == 'not-editable' else
                             'Unregistered field or unqualified owner/operation transport'})
    known = {r['field'] for r in rows if r['section'] == 'learningEvents'}
    for group, names in (ui_groups or {}).items():
        for name in names:
            if name not in known:
                rows.append({'section': 'learningEvents', 'field': name, 'ui_group': group,
                             'status': 'blocked', 'blocker': 'UI alias or nested field; direct wire mapping unqualified',
                             'owner_validation': owner(name)})
                known.add(name)
    implementation = {
        'parent_patch': 'implemented: qualified Public in-person Draft fields only',
        'combined_parent_activity': 'blocked: parent upsert/header and existing-child contract',
        'active_private_virtual_edits': 'blocked: field/state transport and learner/provider impact acceptance',
        'clear': 'blocked: per-field null/empty Data Loader transport',
        'audience_maintenance': 'blocked: existing association identity/removal contract',
        'media_maintenance': 'blocked: replacement/deactivation and Active-item contract',
        'materials_maintenance': 'blocked: existing material replacement/removal contract',
        'dff_translation_feedback': 'blocked: nested keys, correction/language and owner acceptance',
        'lifecycle_duplicate': 'blocked: lifecycle/history effects and copy batchEnabled=false',
        'execution_concurrency': 'unverified: final backend same-field race protection'}
    names = ('parent_patch', 'parent_upsert', 'activity_patch', 'nested_activity_upsert',
             'activity_add', 'activity_remove', 'audience_maintenance', 'media_maintenance',
             'materials_maintenance', 'dff', 'translations', 'feedback', 'lifecycle', 'duplicate', 'concurrency')
    context = context or {'metadata_fingerprint': metadata_fingerprint(schema, describe),
                         'business_object_id': str(getattr(schema, 'business_object_id', ''))}
    if context.get('schema_fingerprint') not in (None, metadata_fingerprint(schema, describe)):
        context = {}  # All operations must be recollected after metadata drift.
    operations = {name: assess(name, context, observations) for name in names}
    # Clearing is field-specific, not one global null-sentinel switch.
    for row in rows:
        if row.get('describe_writable') and row['section'] == 'learningEvents' and row['field'] in FIELDS:
            key = 'clear:' + row['field']
            operations[key] = assess(key, context, observations)
    return {'contract': 'event-update-capability-matrix-v2',
            'transport': transport(schema, describe, context=context, observations=observations),
            'fields': deepcopy(rows), 'implementation': implementation, 'operations': operations,
            'write_authorized': False}
