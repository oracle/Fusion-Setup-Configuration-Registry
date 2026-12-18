"""Events-owned business reference mapping through live owner reads."""
from copy import deepcopy
from datetime import datetime, timezone, timedelta

from community_create_resolver import VERSION, attributes, resource

BINDINGS = {'Publisher': 'learningItemPublisher',
            'Instruction Language': 'learningItemSupportedLanguages',
            'Training Supplier': 'eventTrainingSupplierNumber'}


def qualify(registered, root, reads, *, now=None):
    """Only registered writable fields are offered; failures remain visible."""
    from event_reference_metadata import lookup_route, _active, instruction_languages
    from event_resources import supplier_search
    meta = attributes(root)
    result = {}
    now = now or datetime.now(timezone.utc)
    for label, field in BINDINGS.items():
        if (field not in registered or meta.get(field, {}).get('updatable') is not True
                or meta[field].get('allowChanges') == 'never'):
            continue
        choices = []
        if label == 'Publisher':
            path, query = lookup_route(root, reads.host, field)
            kind = query['finder'].split('=', 1)[1]
            rows = reads.pages(path, query)
            definitions = None
            for view in ('commonLookups', 'standardLookups'):
                route = f'/fscmRestApi/resources/{VERSION}/{view}/{kind}'
                try:
                    owner = reads.get(route)
                except ValueError as error:
                    if 'HTTP 404' in str(error):
                        continue
                    raise
                if owner.get('LookupType') != kind:
                    raise ValueError('EVT-DETAIL: publisher owner differs from consuming lookup')
                definitions = reads.pages(route + '/child/lookupCodes')
                break
            if definitions is None:
                raise ValueError('EVT-DETAIL: publisher enabled/effective evidence missing')
            for row in rows:
                matched = [d for d in definitions if d.get('LookupCode') == row.get('LookupCode')]
                if len(matched) != 1:
                    raise ValueError('EVT-DETAIL: ambiguous publisher owner code')
                if _active(matched[0], now.date()) and row.get('EnabledFlag') not in ('N', False):
                    choices.append({'code': row['LookupCode'], 'name': row['Meaning']})
        elif label == 'Instruction Language':
            choices = [{k: x[k] for k in ('code', 'name')} for x in instruction_languages(reads)['choices']]
        else:
            supplier = resource(reads.get(supplier_search.API + '/describe'), 'learningTrainingSuppliers')
            if not set(supplier_search.DISPLAY_FIELDS) <= set(attributes(supplier)):
                raise ValueError('EVT-DETAIL: current supplier identity/status metadata missing')
            rows = supplier_search.read_pages(lambda q: reads.get(supplier_search.API, q),
                                              supplier_search.query('list'))
            choices = [{'code': x['trainingSupplierNumber'], 'name': x['trainingSupplierTitle']}
                       for x in rows if x['trainingSupplierStatus'] == 'ORA_ACTIVE']
        codes = [x['code'] for x in choices]
        if not choices and meta[field].get('mandatory') is True:
            raise ValueError('EVT-DETAIL: no accessible choices for required ' + label)
        if any(not isinstance(x['code'], str) or not x['code'].strip()
               or not isinstance(x['name'], str) or not x['name'].strip() for x in choices) or len(set(codes)) != len(codes):
            raise ValueError('EVT-DETAIL: invalid or duplicate owner identities for ' + label)
        result[label] = {'attribute': field, 'choices': choices,
                         'checked_at': now.isoformat(), 'maxLength': meta[field].get('maxLength')}
    return result


def map_values(row, qualified):
    values = {}
    for label, field in BINDINGS.items():
        value = row.get(label)
        if value in (None, ''):
            continue
        mapping = qualified.get(label, {})
        if mapping.get('attribute') != field:
            raise ValueError('EVT-DETAIL: current owner qualification required for ' + label)
        try:
            checked = datetime.fromisoformat(mapping['checked_at'])
            age = datetime.now(timezone.utc) - checked
            fresh = checked.tzinfo is not None and timedelta(0) <= age <= timedelta(minutes=15)
        except (KeyError, TypeError, ValueError):
            fresh = False
        if not fresh:
            raise ValueError('EVT-DETAIL: refresh stale owner choices for ' + label)
        selected = value if isinstance(value, list) else str(value).split(',') if label == 'Instruction Language' else [value]
        if label != 'Instruction Language' and len(selected) != 1:
            raise ValueError('EVT-DETAIL: select exactly one ' + label)
        codes = []
        for entry in selected:
            if not isinstance(entry, str) or not entry.strip():
                raise ValueError('EVT-DETAIL: nonblank exact reference required for ' + label)
            matches = [c for c in mapping['choices'] if entry.strip() in (c['code'], c['name'])]
            if len(matches) != 1 or matches[0]['code'] in codes:
                raise ValueError('EVT-DETAIL: unknown, ambiguous or duplicate ' + label)
            codes.append(matches[0]['code'])
        if not codes or any(any(c in code for c in ',|\r\n\x00') for code in codes):
            raise ValueError('EVT-DETAIL: unsupported owner code encoding')
        values[field] = ','.join(codes)
        if mapping.get('maxLength') and len(values[field]) > int(mapping['maxLength']):
            raise ValueError('EVT-DETAIL: selected references exceed current field length')
    return values


def apply_choices(spec, qualified):
    result = deepcopy(spec)
    for sheet in result['sheets']:
        if sheet['title'] == 'Events':
            for field in sheet['fields']:
                if field['name'] in qualified:
                    choices = qualified[field['name']]['choices']
                    # Duplicate labels require numbers rather than ambiguous display text.
                    names = [c['name'] for c in choices]
                    field['choices'] = [c['code'] if names.count(c['name']) > 1 else c['name'] for c in choices]
    return result
