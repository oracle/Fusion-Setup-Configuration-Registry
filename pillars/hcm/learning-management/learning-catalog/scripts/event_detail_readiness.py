"""Connect retained guided detail answers to the same qualified workbook adapter."""
from copy import deepcopy
from community_create_resolver import resource, attributes
from event_detail_fields import qualify_text, map_text, unresolved
from event_detail_references import qualify as qualify_references, map_values
from event_media import qualify_attachments, selected_plans


def collect(state, workspace, schema, describe, reads, *, now=None):
    from event_extra_settings import collect as extra_settings
    if state.get('environment') != reads.environment or state.get('host', '').rstrip('/') != reads.host.rstrip('/'):
        raise ValueError('EVT-DETAIL: retained intake differs from the live target')
    root = resource(describe, 'learningEvents')
    registered = schema.sections_by_discriminator['learningEvents'].attribute_names
    row = deepcopy(state.get('event_details', {}))
    qualified = {'event_details': qualify_text(registered, attributes(root)),
                 'event_references': qualify_references(registered, root, reads, now=now),
                 'event_media': qualify_attachments([row], workspace, describe)}
    extras = extra_settings(state, workspace)
    qualified.update(deepcopy(extras))
    remaining = unresolved(row, qualified)
    if remaining:
        raise ValueError('EVT-DETAIL: unqualified retained details: ' + ', '.join(remaining))
    values = {**map_text(row, qualified['event_details']), **map_values(row, qualified['event_references'])}
    # A retained selection must still identify the same current owner value.
    selections = state.get('reference_selections', {})
    for label, key in (('Publisher', 'code'), ('Training Supplier', 'number')):
        selected = selections.get(label)
        mapping = qualified['event_references'].get(label)
        if selected and mapping and values.get(mapping['attribute']) != selected.get(key):
            raise ValueError('EVT-DETAIL: selected owner identity changed for ' + label)
    language = selections.get('Instruction Language')
    if language and values.get('learningItemSupportedLanguages', '').split(',') != language.get('codes'):
        raise ValueError('EVT-DETAIL: selected language identities changed')
    return {**extras, 'environment': reads.environment, 'host': reads.host,
            'qualified': qualified, 'canonical_details': values,
            'media_intent': selected_plans(row, qualified['event_media']),
            'status': 'qualified', 'live_upload_tested': False}
