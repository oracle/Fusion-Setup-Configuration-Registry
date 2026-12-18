"""Events leaf reference metadata helpers; no orchestration dependencies."""
from datetime import datetime
from urllib.parse import parse_qs, urlsplit
import re
from community_create_resolver import VERSION, attributes, resource

LANGUAGES = f'/fscmRestApi/resources/{VERSION}/naturalLanguagesLOV'
LANGUAGE_FINDER = 'EnabledLanguageFinder'

def _active(row, today):
    if row.get('EnabledFlag') != 'Y' or not {'StartDateActive', 'EndDateActive'} <= row.keys():
        return False
    try:
        start, end = row['StartDateActive'], row['EndDateActive']
        return ((start is None or datetime.fromisoformat(start[:10]).date() <= today)
                and (end is None or datetime.fromisoformat(end[:10]).date() >= today))
    except (TypeError, ValueError):
        return False



def lookup_route(content, host, field="type"):
    """Follow only the exact LOV link advertised for content.type, same origin."""
    attr = attributes(content)[field]
    lov = attr.get("lov", {})
    if {"source": "LookupCode", "target": field} not in lov.get("attributeMap", []):
        raise ValueError("Content type lacks its LookupCode mapping")
    ref = lov.get("childRef")
    links = [x for x in content.get("item", {}).get("links", [])
             if ref and x.get("name") == ref and x.get("rel") == "lov"]
    if len(links) != 1:
        raise ValueError("Content type requires one advertised LOV link")
    target, origin = urlsplit(links[0]["href"]), urlsplit(host)
    if target.netloc and (target.scheme, target.hostname, target.port or 443) != (origin.scheme, origin.hostname, origin.port or 443):
        raise ValueError("Content type lookup differs from the selected target")
    query = parse_qs(target.query)
    finder = query.get("finder", [])
    if (target.fragment or not re.fullmatch(r"/(?:hcm|fscm)RestApi/resources/[^/]+/commonLookupsLOV", target.path)
            or set(query) != {"finder"} or len(finder) != 1
            or not re.fullmatch(r"LookupTypeFinder;LookupType=[A-Za-z0-9_]+", finder[0])):
        raise ValueError("Content type lookup link is incomplete or unsupported")
    return target.path, {"finder": finder[0]}



def instruction_languages(reads):
    """Match Event layout.json languagesSDP, not installed UI languages."""
    node = resource(reads.get(LANGUAGES + '/describe'), 'naturalLanguagesLOV')
    collection = node.get('collection', {})
    if (not {'Name', 'LanguageCode', 'EnabledFlag'} <= set(attributes(node))
            or not any(f.get('name') == LANGUAGE_FINDER for f in collection.get('finders', []))
            or not any(a.get('method') == 'GET' and not a.get('header')
                       for a in collection.get('actions', []))):
        raise ValueError('EVT-LANGUAGE: current enabled-language lookup contract unavailable')
    rows = reads.pages(LANGUAGES, {'finder': LANGUAGE_FINDER, 'orderBy': 'Name', 'onlyData': 'true'})
    choices, codes = [], set()
    for row in rows:
        code, name = row.get('LanguageCode'), row.get('Name')
        if (not isinstance(code, str) or not code.strip() or code in codes
                or not isinstance(name, str) or not name.strip()
                or row.get('EnabledFlag') not in ('Y', 'N')):
            raise ValueError('EVT-LANGUAGE: incomplete or duplicate language evidence')
        codes.add(code)
        if row['EnabledFlag'] == 'Y':
            choices.append({'selection': len(choices) + 1, 'code': code, 'name': name})
    return {'route': LANGUAGES, 'finder': LANGUAGE_FINDER, 'complete': True, 'choices': choices}
