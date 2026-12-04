"""Validate captured generic lookup identity reads; never connect or mutate."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from urllib.parse import urlsplit

from workbook_intake import IntakeError, TASK, TYPE, require

IDENTITY = ('ViewApplicationId', 'LookupType', 'SetId', 'LookupCode')


def origin(url):
    u = urlsplit(url)
    require(u.scheme == 'https' and u.hostname and not u.username and not u.password
            and not u.fragment, 'Untrusted resource URL')
    return u.hostname.lower(), u.port or 443


def links(record, base_url):
    values = record.get('links', record.get('@context', {}).get('links', []))
    require(isinstance(values, list), 'Malformed resource links')
    for link in values:
        require(isinstance(link, dict) and origin(link.get('href', '')) == origin(base_url),
                'Resource link crosses the selected environment')
    return values


def collection(pages, base_url):
    require(bool(pages), 'Missing collection pages')
    rows, offset = [], 0
    for index, page in enumerate(pages):
        require(isinstance(page, dict) and isinstance(page.get('items'), list), 'Malformed collection')
        items = page['items']
        require(type(page.get('offset')) is int and page['offset'] == offset
                and type(page.get('count')) is int and page['count'] == len(items),
                'Collection count or offset is incomplete or repeated')
        require(page.get('hasMore') is (index < len(pages) - 1), 'Incomplete pagination')
        require(bool(items) or index == len(pages) - 1, 'Non-advancing collection page')
        links(page, base_url)
        for row in items:
            require(isinstance(row, dict), 'Malformed collection row')
            links(row, base_url)
        rows.extend(items)
        offset += len(items)
    return rows


def identifier(value):
    require(not isinstance(value, bool) and isinstance(value, (str, int))
            and str(value) != '', 'Missing identity coordinate')
    return str(value)


def assemble(description, parents, sets, codes, selected_sets, environment, base_url, captured_at):
    require(isinstance(environment, str) and bool(environment), 'Target environment is required')
    origin(base_url)
    captured = datetime.fromisoformat(captured_at.replace('Z', '+00:00'))
    require(captured.tzinfo is not None and 0 <= (datetime.now(timezone.utc)-captured).total_seconds() <= 3600,
            'Stale or future source evidence; recapture through the routed client')
    try:
        metadata = description['Resources']['genericLookups']['children']['lookupCodes']['item']['links']
    except (KeyError, TypeError) as exc:
        raise IntakeError('Missing code-child relationship description') from exc
    relationship = [r for r in metadata if r.get('name') == 'lookupsDFF']
    require(len(relationship) == 1, 'Missing or ambiguous identity child relationship')
    links({'links': relationship}, base_url)
    cardinality = relationship[0].get('cardinality', {})
    require(cardinality.get('value') == '1 to 1' and all(
        tuple(x.strip() for x in cardinality.get(k, '').split(',')) == IDENTITY
        for k in ('sourceAttributes', 'destinationAttributes')), 'Identity child mapping is not qualified')
    parent_rows = collection(parents, base_url)
    require(len(parent_rows) == 1 and parent_rows[0].get('LookupType') == TYPE,
            'Fixed lookup type missing or ambiguous')
    parent = parent_rows[0]
    view = identifier(parent.get('ViewApplicationId'))
    child_links = [r for r in links(parent, base_url) if r.get('rel') == 'child' and r.get('name') == 'lookupCodes']
    require(len(child_links) == 1, 'Missing or ambiguous lookupCodes child link')
    set_rows = collection(sets, base_url)
    by_id, by_code = {}, {}
    for row in set_rows:
        sid, code = identifier(row.get('SetId')), row.get('SetCode')
        require(isinstance(code, str) and code and sid not in by_id and code not in by_code,
                'Missing or ambiguous reference set identity')
        by_id[sid] = code
        by_code[code] = sid
    require(isinstance(selected_sets,list) and len(selected_sets) == len(set(selected_sets))
            and all(code in by_code for code in selected_sets), 'Selected reference set missing or ambiguous')
    rows, seen, observed_sets = [], set(), set()
    for row in collection(codes, base_url):
        own_links = [l for l in links(row, base_url) if l.get('rel') in ('self','canonical')]
        parent_path = urlsplit(child_links[0]['href']).path.rstrip('/')+'/'
        require(own_links and all(urlsplit(l['href']).path.startswith(parent_path) for l in own_links),
                'Code response is not bound to the returned fixed-type child collection')
        children = row.get('lookupsDFF')
        if isinstance(children, dict):
            children = collection([children], base_url)
        require(isinstance(children, list) and len(children) == 1 and isinstance(children[0], dict),
                'Exactly one expanded identity child is required for each code')
        child = children[0]
        links(child, base_url)
        require(row.get('LookupType', TYPE) == child.get('LookupType') == TYPE
                and row.get('LookupCode') == child.get('LookupCode')
                and identifier(row.get('ViewApplicationId')) == identifier(child.get('ViewApplicationId')) == view,
                'Identity child does not match its parent code')
        require(isinstance(row.get('LookupCode'), str) and row['LookupCode'], 'Missing code identity')
        sid = identifier(child.get('SetId'))
        require(sid in by_id, 'Resolve every observed SetId independently before classification: ' + sid)
        key = (TYPE, row['LookupCode'], view, sid)
        require(key not in seen, 'Duplicate full code identity')
        seen.add(key)
        observed_sets.add(sid)
        value = {k: v for k, v in row.items() if k not in ('links', '@context', 'lookupsDFF')}
        value.update(LookupType=TYPE, SetId=sid, SetCode=by_id[sid], ViewApplicationId=view)
        rows.append(value)
    # A returned existing row proves that set/view association without guessing
    # COMMON or deriving a set from an opaque key. Otherwise acquire a separate
    # qualified compatibility source; this helper must not invent one.
    require(all(by_code[c] in observed_sets for c in selected_sets),
            'Selected set/view compatibility needs independent qualification; no observed identity association')
    def check(values):
        return dict(status='succeeded', complete=True, has_more=False,
                    source_ref='See source_artifacts in this captured evidence', rows=values)
    return dict(schema_version='card-types-preflight-v1', task_code=TASK, environment=environment,
                captured_at=captured_at, base_url=base_url, checks=dict(
                    type=check([{k: parent[k] for k in ('LookupType','ViewApplicationId','ModuleId','CustomizationLevel')}]),
                    sets=check([dict(SetCode=c,SetId=by_code[c],view_compatible=True) for c in selected_sets]),
                    codes=dict(check(rows),set_aware=True)),
                identity_basis='Described exact one-to-one child keys joined to independently read reference sets; no DFF changes')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--describe', required=True, type=Path)
    for kind in ('parents', 'sets', 'codes'):
        p.add_argument('--'+kind, action='append', required=True, type=Path)
    p.add_argument('--set-code', action='append', default=[])
    p.add_argument('--environment', required=True)
    p.add_argument('--base-url', required=True)
    p.add_argument('--captured-at', required=True)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    try:
        read = lambda f: json.loads(f.read_text())
        result = assemble(read(a.describe), [read(f) for f in a.parents], [read(f) for f in a.sets],
                          [read(f) for f in a.codes], a.set_code, a.environment, a.base_url, a.captured_at)
        result['source_artifacts'] = [dict(path=str(f.resolve()),sha256=hashlib.sha256(f.read_bytes()).hexdigest())
                                      for f in [a.describe]+a.parents+a.sets+a.codes]
        for name, files in (('type',a.parents),('sets',a.sets),('codes',a.codes)):
            result['checks'][name]['source_ref'] = json.dumps([str(f.resolve()) for f in files])
        with a.output.open('x') as output:
            output.write(json.dumps(result, indent=2)+'\n')
        print(json.dumps(dict(status='ASSEMBLED', rows=len(result['checks']['codes']['rows']), output=str(a.output))))
        return 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps(dict(status='BLOCKED', failure_class='input_validation', message=str(error))))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
