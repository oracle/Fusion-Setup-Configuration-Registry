"""Recommendations native FILE preparation; shared bytes, own entity linkage.

No network, upload or approval. Metadata qualification is required at workbook
creation; independent linked-file readback and runtime readiness remain separate.
"""
import copy
import hashlib
from pathlib import Path
import sys

import recommendation_contract as C

COMMON = Path(__file__).resolve().parents[3] / 'learning-management-common/scripts'
if str(COMMON) not in sys.path:
    sys.path.insert(0, str(COMMON))
from native_person_file import validate_bytes, TYPES
from person_file_content import prepare_inline_file, decode_inline_file

METHODS = {'Person number list': ('person_number_file', 'person_number', 'PersonNumber'),
           'Person email list': ('work_email_file', 'email', 'WorkEmailAddress')}


def prepare(audience, content, *, filename, resolve_person):
    """Preserve captured bytes; every identifier must resolve and pass ID recheck."""
    C.require(isinstance(audience, dict) and set(audience) == {'method', 'reference', 'representation'}
              and audience['method'] in METHODS and audience['representation'] == 'native_file'
              and audience['reference'] == 'file:' + filename,
              'Native input must select one exact registered filename')
    kind, lookup_kind, field = METHODS[audience['method']]
    parsed = validate_bytes(content, kind)
    attachment = prepare_inline_file(content, filename)
    C.text(filename, 'native filename')
    members, identities = [], set()
    for value in parsed['rows']:
        result = resolve_person({'kind': lookup_kind, 'value': value})
        C.require(isinstance(result, dict) and result.get('status') == 'resolved'
                  and isinstance(result.get('person'), dict), 'Native person lookup did not resolve')
        person = result['person']
        identity = C.identifier(str(person.get('PersonId')), 'native person ID')
        C.require(person.get(field) == value and identity not in identities,
                  'Native identifiers are ambiguous, repeated or changed')
        fresh = resolve_person({'kind': 'person_id', 'value': identity})
        C.require(isinstance(fresh, dict) and fresh.get('status') == 'resolved'
                  and str(fresh.get('person', {}).get('PersonId')) == identity
                  and fresh['person'].get(field) == value, 'Native person ID recheck changed')
        identities.add(identity)
        members.append({'reference': value, 'id': identity})
    return {'input': copy.deepcopy(audience), 'nativeFile': attachment,
            'sha256': parsed['sha256'], 'members': members}


def criterion(audience, proof):
    C.require(isinstance(proof, dict) and set(proof) == {'input', 'nativeFile', 'sha256', 'members'}
              and proof['input'] == audience and audience.get('representation') == 'native_file'
              and audience.get('method') in METHODS, 'Exact native-file evidence required')
    attachment = proof['nativeFile']
    C.require(isinstance(attachment, dict) and set(attachment) == {'DatatypeCode', 'FileName', 'FileContents'}
              and attachment['DatatypeCode'] == 'FILE'
              and audience.get('reference') == 'file:' + attachment['FileName'], 'Native attachment identity changed')
    content = decode_inline_file(attachment['FileContents'])
    parsed = validate_bytes(content, METHODS[audience['method']][0])
    C.require(proof['sha256'] == parsed['sha256'] and isinstance(proof['members'], list)
              and len(proof['members']) == len(parsed['rows']), 'Native content or population changed')
    seen = set()
    for value, member in zip(parsed['rows'], proof['members']):
        C.require(isinstance(member, dict) and set(member) == {'reference', 'id'}
                  and member['reference'] == value, 'Incomplete native population evidence')
        identity = C.identifier(member['id'], 'native person ID')
        C.require(identity not in seen, 'Repeated native person identity')
        seen.add(identity)
    return {'sourceType': parsed['sourceType'], 'personListAttachment': [copy.deepcopy(attachment)]}


def validate_criterion(row):
    C.require(isinstance(row, dict) and set(row) == {'sourceType', 'personListAttachment'}
              and row['sourceType'] in TYPES.values(), 'Native criterion must omit generated IDs')
    files = row['personListAttachment']
    C.require(isinstance(files, list) and len(files) == 1 and isinstance(files[0], dict),
              'Exactly one native attachment per criterion')
    file = files[0]
    C.require(set(file) == {'DatatypeCode', 'FileName', 'FileContents'} and file['DatatypeCode'] == 'FILE',
              'Unsupported native content fields')
    content = decode_inline_file(file['FileContents'])
    prepare_inline_file(content, file['FileName'])
    C.text(file['FileName'], 'native filename')
    parsed = validate_bytes(content, next(k for k, v in TYPES.items() if v == row['sourceType']))
    return parsed


def staging_key(import_key, index):
    return 'F' + hashlib.sha256((import_key + ':' + str(index)).encode()).hexdigest()[:16]


def legacy_staging_key(import_key, index):
    """Recognize old captures without rewriting their source keys or approval."""
    return 'REC_FILE_' + hashlib.sha256((import_key + ':' + str(index)).encode()).hexdigest()[:24]


def qualify_schema(schema, key_mappings=None, *, key_length=17):
    """Qualify safe text linkage; optional raw rows must never contradict it."""
    try:
        C.require(type(key_length) is int and key_length in (17, 33), 'Unsupported native staging key length')
        C.require(schema.discriminator == C.ROOT and schema.object_type == 'ADF_REST', 'Wrong native BO')
        sections = {s.discriminator: s for s in schema.sections}
        expected = [('profileCriteria', 'LOCAL'), ('personListAttachment', 'PARENT')]
        C.require(key_mappings is None or isinstance(key_mappings, (list, tuple)) and key_mappings,
                  'Invalid optional raw key registration')
        C.require(key_length == 17 or key_mappings is not None,
                  'Legacy native staging keys require raw payload-exclusion evidence')
        mapping_ids, attr_ids = set(), set()
        for section, ref in expected:
            component = schema.components[section]
            C.require(component.get('SupportedActionsCode') in ('MERGE', 'MERGE_DELETE'), 'Native create unavailable')
            fields = set(sections[section].attribute_names)
            needed = {'criteriaId', 'sourceType', 'RecommendationProfileImportKey', 'RestAction'} if section == 'profileCriteria' else {
                'criteriaId', 'DatatypeCode', 'FileName', 'FileContents', 'RestAction'}
            C.require(needed <= fields, 'Native template fields unavailable')
            mid = C.identifier(str(component['VoMappingId']), 'mapping ID')
            attrs = [a for a in schema.attributes[section] if a['AttributeName'] == 'criteriaId']
            C.require(len(attrs) == 1 and attrs[0]['AttributeMapKeyReferenceType'] == ref, 'Native key reference mismatch')
            attribute = attrs[0]
            expected_type = 'ORA_SURROGATE_KEY' if ref == 'LOCAL' else 'ORA_PARENT_SURROGATE_KEY'
            length = attribute.get('DataLength')
            C.require(attribute.get('AttributeType') == expected_type
                      and attribute.get('AttributeDatatype') == 'ORA_VARCHAR'
                      and type(length) in (int, str) and str(length).isascii()
                      and str(length).isdecimal() and int(length) >= key_length,
                      'Native staging key requires a text surrogate mapping with capacity for the complete key')
            for field in ('INCLUDE_IN_PAYLOAD', 'IncludeInPayload'):
                C.require(field not in attribute or attribute[field] == 'N',
                          'Native staging key has contradictory payload-exclusion metadata')
            aid = C.identifier(str(attrs[0]['AttrMapId']), 'attribute ID')
            if key_mappings is not None:
                matches = [r for r in key_mappings if str(r['VO_MAPPING_ID']) == mid and r['VO_ATTRIBUTE_NAME'] == 'criteriaId']
                C.require(len(matches) == 1 and str(matches[0]['VO_ATTRIBUTE_MAPPING_ID']) == aid
                          and matches[0]['REF_TYPE'] == ref and matches[0]['INCLUDE_IN_PAYLOAD'] == 'N',
                          'Native staging keys have contradictory raw payload-exclusion evidence')
            C.require(mid not in mapping_ids and aid not in attr_ids, 'Native mappings must be distinct')
            mapping_ids.add(mid); attr_ids.add(aid)
        C.require(schema.components['profileCriteria']['ParentBusObjFileDiscriminator'] == C.ROOT,
                  'Native criterion has the wrong root')
        C.require(schema.components['personListAttachment']['ParentBusObjFileDiscriminator'] == 'profileCriteria',
                  'Native attachment has the wrong parent')
    except (KeyError, TypeError, AttributeError) as exc:
        raise C.ContractError('Incomplete native Recommendations registration') from exc
    return {'status': 'shape_qualified', 'liveReady': False}


def persisted(expected, actual):
    """Compare an independently expanded criterion and its own linked FILE.

    Never compare server IDs to staging keys or infer membership from file bytes.
    Require complete attachment metadata. Compare bytes whenever returned;
    absent bytes leave exact-content verification unobserved, not failed.
    """
    validate_criterion(expected)
    if not isinstance(actual, dict) or actual.get('sourceType') != expected['sourceType']:
        return False
    try:
        C.identifier(actual.get('criteriaId'), 'persisted criterion ID')
        C.identifier(actual.get('sourceId'), 'server-created destination ID')
        files = C.child_items(actual, 'personListAttachment')
        if len(files) != 1 or not isinstance(files[0], dict):
            return False
        file, intended = files[0], expected['personListAttachment'][0]
        C.identifier(file.get('AttachedDocumentId'), 'persisted attachment ID')
        if (file.get('DatatypeCode') != 'FILE' or file.get('FileName') != intended['FileName']
                or file.get('ErrorStatusCode') or file.get('ErrorStatusMessage')):
            return False
        wanted = decode_inline_file(intended['FileContents'])
        if str(file.get('UploadedFileLength')) != str(len(wanted)):
            return False
        if file.get('FileContents') is None:
            return True
        return decode_inline_file(file['FileContents']) == wanted
    except (ValueError, KeyError, TypeError):
        return False


def readback(profile, *, host, core_get):
    """Complete native children through advertised same-target Core GET links.

    The callback is the selected Core reader, not a transport selected here.
    No writes, endpoint guesses, approval or membership inference occur.
    """
    import time
    from urllib.parse import urljoin, urlsplit, unquote
    origin = urlsplit(host)
    C.require(origin.scheme == 'https' and origin.hostname and not origin.username
              and not origin.password and origin.path in ('', '/') and not origin.query
              and not origin.fragment, 'Invalid native readback origin')
    result = copy.deepcopy(profile)
    root = C.PATH + '/' + C.profile_identity(result)
    deadline = time.monotonic() + 60
    budget = [20]

    def collect(parent, name, expected):
        links = parent.get('links', []) + parent.get('@context', {}).get('links', [])
        hrefs = list(dict.fromkeys(x.get('href') for x in links
                                  if x.get('rel') == 'child' and x.get('name') == name))
        C.require(len(hrefs) == 1 and isinstance(hrefs[0], str), 'Missing or ambiguous native child link')
        url = urlsplit(urljoin(host + '/', hrefs[0]))
        C.require(url.scheme == 'https' and url.hostname == origin.hostname
                  and (url.port or 443) == (origin.port or 443)
                  and not url.username and not url.password and not url.query and not url.fragment
                  and unquote(url.path) == expected, 'Native child link changed target or ancestry')
        offset, output, seen = 0, [], set()
        while True:
            C.require(budget[0] > 0 and time.monotonic() < deadline, 'Native child readback budget exceeded')
            budget[0] -= 1
            page = core_get(url.path, {'onlyData': 'false', 'limit': '100', 'offset': str(offset)})
            C.require(time.monotonic() < deadline and isinstance(page, dict)
                      and isinstance(page.get('items'), list) and len(page['items']) <= 100
                      and type(page.get('offset')) is int and page['offset'] == offset
                      and type(page.get('count')) is int and page['count'] == len(page['items'])
                      and type(page.get('hasMore')) is bool
                      and all(isinstance(row, dict) for row in page['items']), 'Incomplete native child page')
            digest = hashlib.sha256(repr(page['items']).encode()).hexdigest()
            C.require(not page['items'] or digest not in seen, 'Repeated native child page')
            seen.add(digest)
            output.extend(page['items'])
            if not page['hasMore']:
                return {'items': output, 'offset': 0, 'count': len(output), 'hasMore': False}
            C.require(page['items'], 'Nonadvancing native child page')
            offset += len(page['items'])

    for child in C.CHILDREN:
        result[child] = collect(result, child, root + '/child/' + child)
    for row in result['profileCriteria']['items']:
        if row.get('sourceType') in TYPES.values():
            cid = C.identifier(row.get('criteriaId'), 'native persisted criterion ID')
            row['personListAttachment'] = collect(row, 'personListAttachment',
                root + '/child/profileCriteria/' + cid + '/child/personListAttachment')
    return result
