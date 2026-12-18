"""Enabled lookup evidence through Apps Common's declared read-only lookup routes."""
from community_create_resolver import VERSION, resolve_lookup, resource, attributes


def enabled_code(reads, lookup_type, code):
    from event_policy_mappings import LOOKUP_TYPES
    if lookup_type not in LOOKUP_TYPES | {'ORA_WLF_DL_ENROLL_CONDITION', 'ORA_WLF_LI_STATUS', 'ORA_WLF_ELEARNING_STATUS', 'ORA_WLF_RESOURCE_STATUS', 'ORA_WLF_ONLINE_MEETING_TYPE', 'ORA_WLF_LRN_ATTACH_VISIBILITY'}:
        raise ValueError('EVT-LOOKUP: unsupported lookup owner scope')
    base = f'/fscmRestApi/resources/{VERSION}'
    values = reads.pages(base+'/commonLookupsLOV', {'finder':'LookupTypeFinder;LookupType='+lookup_type})
    matches = [row for row in values if row.get('LookupCode') == code]
    if len(matches) != 1:
        raise ValueError('EVT-LOOKUP: required value missing or ambiguous in the consuming LOV')
    if 'EnabledFlag' in matches[0]:
        # Never replace an explicit disabled or expired result with another view.
        return resolve_lookup(matches, expected=code)
    for view in ('commonLookups', 'standardLookups'):
        path = base+'/'+view+'/'+lookup_type
        try:
            parent = reads.get(path)
        except ValueError as error:
            if 'HTTP 404' in str(error):
                continue
            raise
        if parent.get('LookupType') != lookup_type:
            raise ValueError('EVT-LOOKUP: lookup owner returned a different type')
        links = [row.get('href') for row in parent.get('links', [])
                 if row.get('rel') == 'child' and row.get('name') == 'lookupCodes']
        if len(links) > 1:
            raise ValueError('EVT-LOOKUP: ambiguous code collection')
        codes = reads.pages(links[0] if links else path+'/child/lookupCodes')
        return resolve_lookup(codes, expected=code)
    raise ValueError('EVT-LOOKUP: enabled/effective-date evidence unavailable from the lookup owner')


def policy_choices(reads, lookup_type):
    """Use the consuming Event dropdown, including its context restriction."""
    if lookup_type == 'ORA_WLF_LI_ASSIGN_TASK_STATUS':
        return attendance_status_choices(reads)
    return _configured_policy_choices(reads, lookup_type)


def _configured_policy_choices(reads, lookup_type):
    """List configured choices, excluding only explicitly disabled/dated values."""
    from datetime import date
    from event_policy_mappings import LOOKUP_TYPES
    from community_create_resolver import lookup_metadata
    if lookup_type not in LOOKUP_TYPES | {'ORA_WLF_DL_ENROLL_CONDITION'}:
        raise ValueError('EVT-LOOKUP: unsupported policy lookup')
    base = f'/fscmRestApi/resources/{VERSION}/commonLookupsLOV'
    lookup_metadata(reads.get(base + '/describe'))
    rows = reads.pages(base, {'finder': 'LookupTypeFinder;LookupType=' + lookup_type})
    codes = [r.get('LookupCode') for r in rows]
    if any(not c for c in codes) or len(set(codes)) != len(codes):
        raise ValueError('EVT-LOOKUP: missing or duplicate configured codes')
    owner_rows = None
    if any('EnabledFlag' not in r for r in rows):
        root = f'/fscmRestApi/resources/{VERSION}'
        for view in ('commonLookups', 'standardLookups'):
            path = root + '/' + view + '/' + lookup_type
            try:
                owner = reads.get(path)
            except ValueError as exc:
                if 'HTTP 404' in str(exc):
                    continue
                raise
            if owner.get('LookupType') != lookup_type:
                raise ValueError('EVT-LOOKUP: incorrect owner lookup type')
            owner_rows = reads.pages(path + '/child/lookupCodes')
            break
        if owner_rows is None:
            raise ValueError('EVT-LOOKUP: enabled/effective owner evidence unavailable')
    result = []
    for row in rows:
        evidence_rows = [row]
        if 'EnabledFlag' not in row:
            matches = [r for r in owner_rows if r.get('LookupCode') == row['LookupCode']]
            if len(matches) != 1:
                raise ValueError('EVT-LOOKUP: missing or ambiguous owner code')
            evidence_rows.append(matches[0])
            # Preserve consuming meaning and any explicit consuming validity.
            row = {**matches[0], **row}
        if any(r.get('EnabledFlag') in ('N', False) for r in evidence_rows):
            continue
        if any(r.get(k) and (date.today() < date.fromisoformat(r[k][:10]) if lower else
                date.today() > date.fromisoformat(r[k][:10])) for r in evidence_rows
               for k, lower in (('StartDateActive', True), ('EndDateActive', False))):
            continue
        # If consuming rows lack enabled evidence, the owner check must succeed;
        # auth failures and missing evidence are never treated as disabled values.
        resolve_lookup([row], expected=row['LookupCode'])
        result.append(row)
    return result


ATTENDANCE_LOOKUP = 'ORA_WLF_LI_ASSIGN_TASK_STATUS'
ATTENDANCE_ROOT = f'/hcmRestApi/resources/{VERSION}/learningLookupsLOV'
ATTENDANCE_FINDER = ("findByLookupTypeAndContext;lookupType=" + ATTENDANCE_LOOKUP
                     + ",context=(learningItemCategory=='ORA_EVENT')")


def attendance_status_choices(reads):
    """Intersect the current Event-context choices with enabled/effective codes.

    Labels and order come from the UI's consuming endpoint, not cached labels.
    Metadata/access/paging errors propagate, even if the broad lookup works.
    """
    node = resource(reads.get(ATTENDANCE_ROOT + '/describe'), 'learningLookupsLOV')
    collection = node.get('collection', {})
    finder = [f for f in collection.get('finders', []) if f.get('name') == 'findByLookupTypeAndContext']
    if (not {'lookupCode', 'meaning'} <= set(attributes(node))
            or not any(a.get('method') == 'GET' and not a.get('header') for a in collection.get('actions', []))
            or len(finder) != 1
            or not {'lookupType', 'context'} <= {a.get('name') for a in finder[0].get('attributes', [])}):
        raise ValueError('EVT-ATTENDANCE-CHOICES: current Event-context lookup contract unavailable')
    rows = reads.pages(ATTENDANCE_ROOT, {'finder': ATTENDANCE_FINDER, 'fields': 'lookupCode,meaning', 'onlyData': 'true'})
    if not isinstance(rows, list):
        raise ValueError('EVT-ATTENDANCE-CHOICES: incomplete dropdown response')
    codes, labels, result = set(), set(), []
    for row in rows:
        if (not isinstance(row, dict)
                or any(not isinstance(row.get(k), str) or not row[k].strip() for k in ('lookupCode', 'meaning'))
                or row['lookupCode'] in codes or row['meaning'] in labels):
            raise ValueError('EVT-ATTENDANCE-CHOICES: incomplete or ambiguous dropdown choices')
        codes.add(row['lookupCode']); labels.add(row['meaning'])
        result.append({'LookupCode': row['lookupCode'], 'Meaning': row['meaning']})
    enabled = {r['LookupCode'] for r in _configured_policy_choices(reads, ATTENDANCE_LOOKUP)}
    result = [r for r in result if r['LookupCode'] in enabled]
    if not result:
        raise ValueError('EVT-ATTENDANCE-CHOICES: no enabled Event-context choices; no broad lookup fallback')
    return result
