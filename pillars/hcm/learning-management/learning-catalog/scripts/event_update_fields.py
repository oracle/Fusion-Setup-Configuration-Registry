"""Owner qualification for additional scalar Event PATCH fields.

Values are explicit codes, never UI defaults. This module performs reads only.
"""
from datetime import datetime, timezone

from community_create_resolver import VERSION
from event_detail_references import BINDINGS, qualify, map_values
from event_definition import require

REFERENCES = frozenset(BINDINGS.values())
LOOKUPS = frozenset({'learningItemNotificationPattern', 'learningItemBusinessDriver',
                     'learningItemLearningLevel'})
EFFORT = 'learningItemExpectedEffortInSeconds'
FIELDS = REFERENCES | LOOKUPS | {EFFORT}


def collect(delta, root, registered, reads):
    selected = {k: v for k, v in delta.items() if k in FIELDS}
    if not selected:
        return {}
    references = {k: v for k, v in selected.items() if k in REFERENCES}
    qualification = qualify(set(references) & set(registered), root, reads) if references else {}
    labels = {label: references[field] for label, field in BINDINGS.items() if field in references}
    require(map_values(labels, qualification) == references,
            'Reference updates require exact current owner codes; resolve labels before preview')
    lookups = {}
    for field in sorted(LOOKUPS & selected.keys()):
        current = lookup_choices(root, reads, field)
        matches = [row for row in current['choices'] if row['code'] == selected[field]]
        require(len(matches) == 1, 'Value is missing, ambiguous, disabled or expired: ' + field)
        lookups[field] = {'code': selected[field], 'meaning': matches[0]['name'],
                          'lookup_type': current['lookup_type']}
    if EFFORT in selected:
        require(selected[EFFORT].isascii() and selected[EFFORT].isdecimal()
                and int(selected[EFFORT]) > 0, 'Expected effort requires positive whole seconds')
    return {'values': selected, 'references': qualification, 'lookups': lookups}


def lookup_choices(root, reads, field):
    """Current enabled consuming choices for guided update/acceptance discovery."""
    from event_reference_metadata import lookup_route, _active
    require(field in LOOKUPS, 'Unknown update lookup field')
    path, query = lookup_route(root, reads.host, field)
    rows = reads.pages(path, query)
    codes = [r.get('LookupCode') for r in rows]
    require(all(isinstance(c, str) and c.strip() for c in codes)
            and len(set(codes)) == len(codes), 'Malformed or duplicate consuming lookup codes')
    kind = query['finder'].split('=', 1)[1]
    definitions = None
    for view in ('commonLookups', 'standardLookups'):
        owner_path = f'/fscmRestApi/resources/{VERSION}/{view}/{kind}'
        try:
            owner = reads.get(owner_path)
        except ValueError as error:
            if 'HTTP 404' in str(error):
                continue
            raise
        require(owner.get('LookupType') == kind, 'Consuming lookup owner changed')
        definitions = reads.pages(owner_path + '/child/lookupCodes')
        break
    require(definitions is not None, 'Enabled/effective lookup owner evidence required')
    choices = []
    for row in rows:
        owners = [v for v in definitions if v.get('LookupCode') == row['LookupCode']]
        require(len(owners) == 1, 'Missing or ambiguous owner lookup code')
        require(isinstance(row.get('Meaning'), str) and row['Meaning'].strip(), 'Current lookup meaning required')
        if _active(owners[0], datetime.now(timezone.utc).date()) and row.get('EnabledFlag') not in ('N', False):
            choices.append({'code': row['LookupCode'], 'name': row['Meaning']})
    return {'lookup_type': kind, 'choices': choices}
