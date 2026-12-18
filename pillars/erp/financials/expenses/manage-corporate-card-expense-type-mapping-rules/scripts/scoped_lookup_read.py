"""Capture and check one complete source lookup and the card type lookups."""
import re
from urllib.parse import unquote, urlsplit

GENERIC = '/fscmRestApi/resources/11.13.18.05/genericLookups'
SCOPED_SCHEMA = 'card-mapping-references-scoped-v1'
LOV = GENERIC + 'LOV'
TARGET = 'EXM_CARD_EXPENSE_TYPE'
VIEWS = (0, 10016)
MODULE = '47110F64AC0608E2E040449823C60DB6'
COORDINATES = ('ViewApplicationId', 'LookupType', 'SetId', 'LookupCode')
LINK = re.compile(r'(?:https?|file|ftp)://|www\.', re.IGNORECASE)


def require(ok, message):
    if not ok:
        raise ValueError(message)


def token(value):
    return isinstance(value, str) and re.fullmatch(r'[A-Za-z0-9_]+', value) is not None


def number(value):
    if isinstance(value, str) and re.fullmatch(r'0|-?[1-9][0-9]{0,18}', value):
        value = int(value)
    require(type(value) is int and -(2**63) <= value < 2**63, 'Invalid lookup coordinate')
    return value


def meaning(value):
    require(isinstance(value, str), 'Lookup label missing')
    return '' if LINK.search(value) else value


def child_link(row, origin):
    links = row.get('links') or row.get('@context', {}).get('links', [])
    child = [item['href'] for item in links if item.get('rel') == 'child' and item.get('name') == 'lookupCodes']
    require(len(child) == 1, 'Expected one lookup code collection link')
    href = urlsplit(child[0])
    base = urlsplit(origin)
    require(href.scheme == 'https' and href.hostname == base.hostname
            and (href.port or 443) == (base.port or 443) and not href.username
            and not href.password and not href.query and not href.fragment,
            'Unsafe lookup code collection link')
    opaque = re.fullmatch(re.escape(GENERIC) + r'/([^/]+)/child/lookupCodes', href.path)
    require(opaque is not None, 'Unexpected lookup code collection link')
    segment = unquote(opaque[1])
    require(segment not in ('.', '..') and not any(c in segment for c in '/\\?#%')
            and all(ord(c) > 32 for c in segment), 'Unsafe opaque lookup identity')
    return href.path


def pages(get, path, filters):
    offset = 0
    rows = []
    for _ in range(100):
        page = get(path, {**filters, 'limit': '500', 'offset': str(offset)})
        items = page.get('items')
        require(isinstance(items, list) and len(items) <= 500
                and type(page.get('count')) is int and page['count'] == len(items)
                and type(page.get('offset')) is int and page['offset'] == offset
                and type(page.get('hasMore')) is bool, 'Invalid lookup pagination')
        require(bool(items) or not (offset or page['hasMore']), 'Nonprogressing lookup pagination')
        rows.extend(items)
        if not page['hasMore']:
            return rows
        offset += len(items)
    raise ValueError('Lookup pagination exceeded the supported limit')


def capture_scoped(get, origin, source):
    require(token(source) and len(source) <= 30, 'Select one exact source lookup type')
    description = get(GENERIC + '/describe', {})
    links = description['Resources']['genericLookups']['children']['lookupCodes']['item']['links']
    relationship = [row['cardinality'] for row in links if row.get('name') == 'lookupsDFF']
    require(len(relationship) == 1 and relationship[0].get('value') == '1 to 1'
            and all(tuple(k.strip() for k in relationship[0].get(field, '').split(',')) == COORDINATES
                    for field in ('sourceAttributes', 'destinationAttributes')), 'Missing lookup set identity relationship')
    types, codes, all_scopes, active_scopes = {}, {}, {}, {}
    for name in dict.fromkeys((source, TARGET)):
        codes[name], all_scopes[name], active_scopes[name] = [], [], []
        for view in VIEWS:
            rows = pages(get, GENERIC, {'finder': f'LookupTypeFinder;LookupType={name},ViewApplicationId={view}'})
            if not rows:
                continue
            require(len(rows) == 1 and name not in types, 'Lookup type is ambiguous across Expenses views')
            parent, = rows
            app = parent.get('ApplicationShortName')
            require(parent['LookupType'] == name and number(parent['ViewApplicationId']) == view
                    and parent.get('ModuleId') == MODULE and number(parent.get('ApplicationId')) == view
                    and token(app), 'Lookup parent is outside the Expenses scope')
            require(parent.get('RestAccessSecured') in ('AUTH', 'ANON'),
                    'Selected lookup type is not available through the generic finders')
            types[name] = {'LookupType': name, 'Meaning': meaning(parent['Meaning'])}
            path = child_link(parent, origin)
            seen = set()
            for row in pages(get, path, {'expand': 'lookupsDFF', 'orderBy': 'LookupCode:asc'}):
                expanded = row.get('lookupsDFF')
                if isinstance(expanded, dict):
                    require(expanded.get('hasMore') is False and expanded.get('offset') == 0
                            and expanded.get('count') == 1, 'Incomplete expanded lookup identity')
                    expanded = expanded.get('items')
                require(isinstance(expanded, list) and len(expanded) == 1, 'Expected one lookup set identity')
                item, = expanded
                code = row['LookupCode']
                require(isinstance(code, str) and bool(code) and code not in seen and not LINK.search(code)
                        and number(row['ViewApplicationId']) == number(item['ViewApplicationId']) == view
                        and item['LookupType'] == name and item['LookupCode'] == code,
                        'Duplicate or inconsistent lookup identity')
                seen.add(code)
                codes[name].append({**{k: row[k] for k in ('LookupCode', 'EnabledFlag',
                                                           'StartDateActive', 'EndDateActive')},
                                    'Meaning': meaning(row['Meaning']),
                                    'ViewApplicationId': view, 'SetId': number(item['SetId'])})
            require(seen, 'Selected lookup type returned no code rows')
            finder = f'LookupType={name},ApplicationCode={app}'
            for kind, destination in (('LookupTypeAllRowsFinder', all_scopes),
                                      ('LookupTypeFinder', active_scopes)):
                if kind == 'LookupTypeFinder' and name != TARGET:
                    continue
                observed = pages(get, LOV, {'finder': kind + ';' + finder, 'onlyData': 'true',
                                             'fields': 'LookupType,LookupCode,ApplicationCode',
                                             'orderBy': 'LookupCode:asc'})
                require(all(r.get('LookupType') == name and r.get('ApplicationCode') == app
                            and r.get('LookupCode') in seen for r in observed),
                        'Lookup finder returned a different scope')
                destination[name].extend(r['LookupCode'] for r in observed)
        require(name in types, 'Selected lookup type is not visible in either Expenses view')
    return {'sourceLookupType': source, 'types': list(types.values()), 'codes': codes,
            'allFinderCodes': all_scopes, 'activeDefaultFinderCodes': active_scopes[TARGET]}


def verify_scoped(snapshot, types, codes, mapping_targets):
    """Recompute separate source and default membership from the captured lists."""
    source = snapshot.get('sourceLookupType')
    require(token(source) and set(types) == {source, TARGET}, 'Lookup snapshot is not single-source scoped')
    all_codes = snapshot.get('allFinderCodes')
    require(isinstance(all_codes, dict) and set(all_codes) == set(types), 'Missing all-rows finder evidence')
    for name, rows in snapshot['codes'].items():
        keys = {row['LookupCode'] for row in rows}
        observed = all_codes[name]
        require(isinstance(observed, list) and all(isinstance(x, str) for x in observed)
                and len(rows) == len(keys) == len(observed) and set(observed) == keys,
                'All-rows finder and lookup code collection do not cover the same scope')
        require(all(type(row.get('ViewApplicationId')) is int and row['ViewApplicationId'] in VIEWS
                    and type(row.get('SetId')) is int for row in rows)
                and len({row['ViewApplicationId'] for row in rows}) == 1,
                'Missing or inconsistent physical lookup coordinates')
        require(all(isinstance(row.get('Meaning'), str) for row in rows), 'Lookup label missing')
    active = snapshot.get('activeDefaultFinderCodes')
    require(isinstance(active, list) and all(isinstance(x, str) for x in active)
            and len(active) == len(set(active)) and set(active) <= mapping_targets.keys()
            and codes[TARGET].keys() <= set(active), 'Default finder membership is incomplete or inconsistent')
    return {code: mapping_targets[code] for code in active}
