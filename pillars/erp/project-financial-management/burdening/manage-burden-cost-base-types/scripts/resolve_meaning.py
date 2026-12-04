"""Resolve an exact business Meaning using captured, target-bound GET evidence.

This offline helper performs no network requests or writes to Fusion. Collection
and item captures must be acquired through the owning Apps Common capability.
"""
import argparse
import importlib.util
import json
from pathlib import Path
import re
from urllib.parse import unquote, quote

spec = importlib.util.spec_from_file_location('pjf_evidence', Path(__file__).with_name('resolve_dff.py'))
ev = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ev)
COLLECTION = ev.COLLECTION.rstrip('/')


class NameMatchError(ev.DffError):
    """Retain business choices only after the matching collection is validated."""

    def __init__(self, code, message, details):
        super().__init__(code, message)
        self.details = details


def require_unique_name(request, rows):
    meaning = request['meaning']
    rows = list(rows)
    # Verify scope before reporting either absence or business-record choices.
    for row in rows:
        endpoint = COLLECTION + '/' + quote(row['LookupCode'], safe='')
        if (row.get('LookupType', ev.PARENT) != ev.PARENT
                or item_links(row, request['target']) != {endpoint}):
            ev.stop('invalid_identity', 'Collection record identity differs from the fixed parent/code')
    matches = [row for row in rows if row['Meaning'] == meaning]
    context = {'requested_name': meaning, 'environment': request['environment'],
               'lookup_type': ev.PARENT, 'match_count': len(matches),
               'execution_authorized': False}
    if not matches:
        raise NameMatchError('unresolved_reference',
                             f"The burden cost base type named {meaning!r} was not found under "
                             f"{ev.PARENT} in {request['environment']}. Check the name or provide the code.",
                             {**context, 'candidates': []})
    if len(matches) > 1:
        candidates = [{'code': row['LookupCode'], 'name': row['Meaning']} for row in matches]
        raise NameMatchError('ambiguous_reference',
                             f"I found {len(matches)} burden cost base types named {meaning!r} under "
                             f"{ev.PARENT} in {request['environment']}. Select one of the listed codes.",
                             {**context, 'candidates': candidates})
    return matches[0]


def response_language(receipt):
    """Require the actual single response header captured by the owning CLI."""
    if not isinstance(receipt, dict):
        ev.stop('invalid_evidence', 'Require a bound response language')
    language = receipt.get('response_language')
    headers = receipt.get('response_headers')
    if (not isinstance(language, str)
            or re.fullmatch(r'[A-Za-z]{1,8}(?:-[A-Za-z0-9]{1,8})*', language) is None
            or not isinstance(headers, dict)
            or any(not isinstance(k, str) or not isinstance(v, str) for k, v in headers.items())
            or receipt.get('response_language_source') != 'response_header:Content-Language'):
        ev.stop('invalid_evidence', 'Require actual Content-Language from the owning GET receipt; requested language is not response evidence')
    actual = [v for k, v in headers.items() if k.lower() == 'content-language']
    if actual != [language]:
        ev.stop('invalid_evidence', 'Response language must match one captured Content-Language header')
    return language


def item_links(row, target):
    links = row.get('links')
    if (not isinstance(links, list) or any(not isinstance(link, dict)
            or not isinstance(link.get('rel'), str) or not isinstance(link.get('href'), str)
            for link in links)):
        ev.stop('invalid_evidence', 'Item links must be a list of objects with text rel and href')
    return {ev.item_path(link['href'], target, COLLECTION + '/') for link in links
            if link['rel'] in ('self', 'canonical')}


def complete_collection(request, capture, language):
    if not isinstance(language, str) or not language.strip():
        ev.stop('invalid_evidence', 'Require a bound response language')
    collection, collection_ref = ev.bound(capture, request, COLLECTION)
    receipt = capture['receipt']
    query = receipt.get('query')
    if (response_language(receipt) != language or not isinstance(query, dict)
            or set(query) - {'onlyData', 'limit', 'offset'}
            or ('onlyData' in query and query['onlyData'] != 'true')
            or ('offset' in query and str(query['offset']) != '0')
            or ('limit' in query and (not str(query['limit']).isdigit() or int(query['limit']) < 1))):
        ev.stop('invalid_evidence', 'Require the requested response language and an unfiltered complete collection query')
    items = collection.get('items')
    if (not isinstance(items, list) or collection.get('hasMore') is not False
            or collection.get('offset', 0) != 0 or collection.get('count') != len(items)):
        ev.stop('incomplete_collection', 'Require one complete collection from offset zero')
    if any(not isinstance(x, dict) or not isinstance(x.get('Meaning'), str) or not isinstance(x.get('LookupCode'), str) or not x['LookupCode'] for x in items):
        ev.stop('invalid_evidence', 'Every collection item must include Meaning and LookupCode')
    if len({x['LookupCode'] for x in items}) != len(items):
        ev.stop('invalid_evidence', 'Collection contains duplicate code identities')
    return items, collection_ref


def body_collection(request, capture, endpoint):
    value, ref = ev.bound(capture, request, endpoint)
    query = capture['receipt'].get('query')
    if (not isinstance(query, dict) or set(query) - {'onlyData', 'limit', 'offset'}
            or ('onlyData' in query and query['onlyData'] != 'true')
            or str(query.get('offset', 0)) != '0'
            or ('limit' in query and (not str(query['limit']).isdigit() or int(query['limit']) < 1))):
        ev.stop('invalid_evidence', 'Require unfiltered offset-zero collection query')
    items = value.get('items')
    if (not isinstance(items, list) or value.get('hasMore') is not False
            or type(value.get('offset')) is not int or value['offset'] != 0
            or type(value.get('count')) is not int or value['count'] != len(items)):
        ev.stop('incomplete_collection', 'Require complete collection with matching count')
    return items, ref


def translation_rows(request, capture, code):
    item = COLLECTION + '/' + quote(code, safe='')
    endpoint = item + '/child/translations'
    rows, ref = body_collection(request, capture, endpoint)
    result, paths = {}, set()
    for row in rows:
        if (not isinstance(row, dict) or not isinstance(row.get('Language'), str)
                or not row['Language'].strip() or not isinstance(row.get('SourceLang'), str)
                or not row['SourceLang'].strip() or not isinstance(row.get('Meaning'), str)
                or not row['Meaning'].strip()
                or 'Description' not in row or not (row['Description'] is None or isinstance(row['Description'], str))
                or row['Language'] in result):
            ev.stop('invalid_evidence', 'Translation requires unique language, source language and text fields')
        links = row.get('links')
        if (not isinstance(links, list) or not all(isinstance(x, dict)
                and isinstance(x.get('rel'), str) and isinstance(x.get('href'), str) for x in links)):
            ev.stop('invalid_identity', 'Translation requires canonical and parent links')
        canonical = {ev.item_path(x['href'], request['target'], endpoint + '/')
                     for x in links if x.get('rel') in ('canonical', 'self') and isinstance(x.get('href'), str)}
        parents = {ev.item_path(x['href'], request['target'], COLLECTION + '/')
                   for x in links if x.get('rel') == 'parent' and isinstance(x.get('href'), str)}
        if (not any(x.get('rel') == 'canonical' and isinstance(x.get('href'), str) for x in links)
                or len(canonical) != 1 or parents != {item} or paths.intersection(canonical)):
            ev.stop('invalid_identity', 'Translation canonical or parent identity differs from code')
        paths.update(canonical)
        result[row['Language']] = row
    if not result or any(row['SourceLang'] not in result for row in result.values()):
        ev.stop('invalid_evidence', 'Translation source language must be present in the complete collection')
    return result, ref


def body_projection(request, collection_capture, translations):
    items, ref = body_collection(request, collection_capture, COLLECTION)
    if not items or not isinstance(translations, dict):
        ev.stop('invalid_evidence', 'Require translations for every collection code')
    identities = {}
    for row in items:
        if (not isinstance(row, dict) or not isinstance(row.get('LookupCode'), str)
                or not row['LookupCode'].strip() or not isinstance(row.get('Meaning'), str)
                or not row['Meaning'].strip()
                or 'Description' not in row or not (row['Description'] is None or isinstance(row['Description'], str))
                or row['LookupCode'] in identities):
            ev.stop('invalid_evidence', 'Require unique collection codes and explicit Meaning and Description')
        code = row['LookupCode']
        if row.get('LookupType', ev.PARENT) != ev.PARENT:
            ev.stop('invalid_identity', 'Collection item belongs to another lookup type')
        if (not any(link.get('rel') == 'canonical' for link in row.get('links', []) if isinstance(link, dict))
                or item_links(row, request['target']) != {COLLECTION + '/' + quote(code, safe='')}):
            ev.stop('invalid_identity', 'Collection item identity does not match its exact code')
        identities[code] = row
    if set(translations) != set(identities):
        ev.stop('invalid_evidence', 'Require translations for exactly every collection code')
    start = ev.instant(collection_capture['receipt']['captured_at'])
    languages = None
    latest = start
    for code, row in identities.items():
        capture = translations[code]
        translated, _ = translation_rows(request, capture, code)
        stamp = ev.instant(capture['receipt']['captured_at'])
        if stamp < start:
            ev.stop('invalid_evidence', 'Translation captures must follow the base collection')
        latest = max(latest, stamp)
        matches = {language for language, tr in translated.items()
                   if tr['Meaning'] == row['Meaning'] and tr['Description'] == row['Description']}
        languages = matches if languages is None else languages & matches
    if not languages or len(languages) != 1:
        ev.stop('ambiguous_reference', 'Body projection must uniquely determine one language across all rows')
    return identities, next(iter(languages)), ref, latest


def body_current(request, evidence, identities, language, latest, code):
    row = identities.get(code)
    if row is None:
        ev.stop('unresolved_reference', 'Current code is absent from the base collection')
    translations = evidence.get('current_translations')
    translated, translation_ref = translation_rows(request, translations, code)
    stamp = ev.instant(translations['receipt']['captured_at'])
    if stamp < latest:
        ev.stop('invalid_evidence', 'Current translations must follow all global translation reads')
    endpoint = COLLECTION + '/' + quote(code, safe='')
    current, current_ref = ev.bound(evidence.get('current'), request, endpoint)
    if ev.instant(evidence['current']['receipt']['captured_at']) < stamp:
        ev.stop('invalid_evidence', 'Current item must follow current translations')
    if (current.get('LookupCode') != code or current.get('LookupType', ev.PARENT) != ev.PARENT
            or item_links(current, request['target']) != {endpoint}
            or current.get('Meaning') != row['Meaning']
            or 'Description' not in current or current['Description'] != row['Description']):
        ev.stop('identity_drift', 'Current item differs from base collection')
    selected = translated.get(language)
    global_translated, _ = translation_rows(request, evidence['meaning_translations'][code], code)
    prefix = endpoint + '/child/translations/'
    def canonical(row):
        return {ev.item_path(link['href'], request['target'], prefix) for link in row['links']
                if link['rel'] == 'canonical'}
    if (set(translated) != set(global_translated)
            or any(any(translated[key][field] != global_translated[key][field]
                       for field in ('Language', 'SourceLang', 'Meaning', 'Description'))
                   or canonical(translated[key]) != canonical(global_translated[key])
                   for key in translated)):
        ev.stop('identity_drift', 'Current translations differ from the complete global snapshot')
    if (not selected or selected['Meaning'] != row['Meaning']
            or selected['Description'] != row['Description']):
        ev.stop('identity_drift', 'Current translation differs from the selected body projection')
    return current, current_ref, translation_ref


def resolve(data):
    if not isinstance(data, dict):
        ev.stop('invalid_input', 'Input must be an object')
    request = data.get('request', {})
    if not isinstance(request, dict) or not {'environment', 'target', 'not_before', 'meaning'}.issubset(request) or set(request) - {'environment', 'target', 'not_before', 'meaning', 'response_language'}:
        ev.stop('invalid_input', 'Require environment, target, not_before and an exact meaning. response_language applies only to the response-language path and must be omitted for body projection.')
    if any(not isinstance(request[key], str) or not request[key].strip() for key in ('environment', 'target')):
        ev.stop('invalid_input', 'Environment and target must be nonempty text')
    meaning, language = request['meaning'], request.get('response_language')
    if not isinstance(meaning, str) or not meaning.strip():
        ev.stop('invalid_input', 'Meaning must be nonempty text')
    ev.origin(request['target'])
    evidence = data.get('evidence', {})
    if not isinstance(evidence, dict):
        ev.stop('invalid_evidence', 'Evidence must be an object')
    if 'meaning_translations' in evidence:
        if 'response_language' in request:
            ev.stop('invalid_input', 'Body projection does not accept a language override')
        rows, language, collection_ref, latest = body_projection(request, evidence.get('collection'), evidence['meaning_translations'])
        code = require_unique_name(request, rows.values())['LookupCode']
        _, current_ref, translation_ref = body_current(request, evidence, rows, language, latest, code)
        return {'status': 'resolved_local_only', 'code': code, 'meaning': meaning,
                'projection_language': language, 'language_authority': 'body_projection',
                'endpoint': COLLECTION + '/' + quote(code, safe=''), 'collection_ref': collection_ref,
                'current_ref': current_ref, 'current_translations_ref': translation_ref,
                'execution_authorized': False}
    if not isinstance(language, str) or not language.strip():
        ev.stop('invalid_evidence', 'Require a bound response language')
    items, collection_ref = complete_collection(request, evidence.get('collection'), language)
    receipt = evidence['collection']['receipt']
    row = require_unique_name(request, items)
    links = item_links(row, request['target'])
    if len(links) != 1 or unquote(next(iter(links)).rsplit('/', 1)[-1]) != row['LookupCode']:
        ev.stop('invalid_identity', 'Require a unique same-target fixed-parent item link matching the code')
    endpoint = next(iter(links))
    current, current_ref = ev.bound(evidence.get('current'), request, endpoint)
    current_receipt = evidence['current']['receipt']
    if response_language(current_receipt) != language or ev.instant(current_receipt['captured_at']) < ev.instant(receipt['captured_at']):
        ev.stop('invalid_evidence', 'Exact item read must follow collection in the same response language')
    if current.get('LookupCode') != row['LookupCode'] or current.get('Meaning') != meaning:
        ev.stop('identity_drift', 'Exact item no longer matches the resolved code and Meaning')
    current_links = item_links(current, request['target'])
    if current_links != {endpoint}:
        ev.stop('invalid_identity', 'Exact item identity must match the collection link')
    return {'status': 'resolved_local_only', 'code': row['LookupCode'], 'meaning': meaning,
            'response_language': language, 'endpoint': endpoint, 'collection_ref': collection_ref,
            'current_ref': current_ref, 'execution_authorized': False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', required=True, type=Path)
    args = parser.parse_args()
    try:
        result = resolve(ev.strict_json(args.input.read_text()))
    except (ValueError, OSError, KeyError, TypeError) as exc:
        result = {'status': 'blocked', 'code': getattr(exc, 'code', 'invalid_input'), 'message': str(exc)}
        if isinstance(exc, NameMatchError):
            result.update(exc.details)
        print(json.dumps(result))
        return 2
    print(json.dumps(result, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
