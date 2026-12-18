"""SPL date-transport evidence, collected through the existing Core reader.

Public lookup meanings are not internal date codes. Public registration checks
qualify the documented transport contract, not private persisted mapping facts.
Optional reviewed mapping evidence supplies those facts; neither grants approval.
No database access or registration mutation belongs in this adapter.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import re
from urllib.parse import quote, urlsplit

from catalog_access import MAX_AGE, validate_envelope
from community_create_resolver import ResolutionError

ROOT = 'learningSelfPacedItems'
CONTROLS = frozenset({'EffectiveStartDate', 'EffectiveEndDate', 'effectiveOf'})
SOURCE = 'self_paced_date_transport.collect'
OWNER_SOURCE = 'reviewed_loader_mapping'
OWNER = 'core.data-loader'
CONTRACT = 'references/date-effective-loader-boundary.md#backend-mapping'
MAX_OVERRIDE_BYTES = 65536


def fail(message):
    raise ValueError('SPL-REGISTRATION-DATE: ' + message)


def target(request, audit):
    """Identify the current REST resource, not an arbitrary historical mapping."""
    registration = audit.get('date_registration', {})
    if (registration.get('object_type') != 'ADF_REST'
            or registration.get('resource') != ROOT
            or registration.get('child_resource') != ROOT
            or not registration.get('business_object_id') or not registration.get('vo_mapping_id')):
        fail('current ADF_REST resource and VO mapping identity required')
    return {**registration, 'environment': request['environment'], 'host': request['host'],
            'semantic_fingerprint': audit['fingerprint']}


def control_rows(audit):
    result = {}
    for name in sorted(CONTROLS):
        rows = [r for r in audit['rows'] if r['section'] == ROOT and r['attribute'] == name]
        if len(rows) != 1 or not rows[0]['in_template'] or len(rows[0]['loader']) != 1:
            fail('missing or ambiguous registered date control: ' + name)
        row = rows[0]
        detail = row['loader'][0]
        if not detail.get('AttrMapId'):
            fail('date control mapping identity missing: ' + name)
        if row.get('rest') or detail.get('IncludeInPayload') not in (None, 'N', False):
            fail('date control must be outside the REST business body: ' + name)
        result[name] = str(detail['AttrMapId'])
    return result


def validate_owner(request, audit, evidence, now=None):
    """Validate attribution and current binding, not authenticate an owner report.

    Obtain these facts through the approved metadata-owner workflow. Rebinding
    or extending the timestamps on an old report is not a refresh.
    """
    now = now or datetime.now(timezone.utc)
    if not isinstance(evidence, dict):
        fail('current reviewed loader mapping evidence required')
    try:
        start = datetime.fromisoformat(evidence['checked_at'].replace('Z', '+00:00'))
        end = datetime.fromisoformat(evidence['expires_at'].replace('Z', '+00:00'))
        fresh = bool(start.tzinfo and end.tzinfo) and start <= now < end <= start + MAX_AGE
    except (KeyError, TypeError, ValueError, AttributeError):
        fresh = False
    if (not fresh or evidence.get('version') != 1 or evidence.get('source') != OWNER_SOURCE
            or evidence.get('owner') != OWNER or evidence.get('target') != target(request, audit)
            or not isinstance(evidence.get('report_reference'), str) or not evidence['report_reference'].strip()
            or not isinstance(evidence.get('reviewed_by'), str) or not evidence['reviewed_by'].strip()
            or evidence.get('source_contract') != CONTRACT):
        fail('loader mapping evidence is missing, expired, unattributed or changed')
    if evidence.get('bus_obj_date_type') != 'EFFECTIVE_DATED':
        fail('current persisted mapping is not EFFECTIVE_DATED')
    expected = control_rows(audit)
    rows = evidence.get('controls')
    if (not isinstance(rows, list) or len(rows) != len(CONTROLS)
            or any(not isinstance(r, dict) for r in rows)
            or {r.get('name') for r in rows} != CONTROLS):
        fail('complete persisted date control mappings required')
    for row in rows:
        if (row.get('attribute_mapping_id') != expected[row['name']]
                or row.get('include_in_payload') != 'N'
                or not re.fullmatch(r'PVAL[1-9][0-9]*', str(row.get('stage_column', '')))):
            fail('date control identity, staging or payload exclusion differs')
    if len({r['stage_column'] for r in rows}) != len(CONTROLS):
        fail('date controls share a staging column')
    return evidence


def override_link(registration, request, business_object_id):
    """Follow only the returned enclosure on this object's configured origin."""
    context = registration.get('@context') or {}
    if (not isinstance(context, dict) or not isinstance(registration.get('links', []), list)
            or not isinstance(context.get('links', []), list)):
        fail('malformed MetadataOverride links')
    links = registration.get('links', []) + context.get('links', [])
    if any(not isinstance(link.get('href'), str) for link in links if isinstance(link, dict)
           and link.get('name') == 'MetadataOverride' and link.get('rel') == 'enclosure'):
        fail('malformed MetadataOverride enclosure')
    matches = {link.get('href') for link in links if isinstance(link, dict)
               and link.get('name') == 'MetadataOverride' and link.get('rel') == 'enclosure'}
    if not matches:
        raise ResolutionError('SPL-DATE-OVERRIDE-MISSING: MetadataOverride enclosure is absent', 'catalog_mismatch')
    if len(matches) != 1 or not isinstance(next(iter(matches)), str):
        fail('ambiguous MetadataOverride enclosure')
    href = next(iter(matches))
    try:
        parsed, origin = urlsplit(href), urlsplit(request['host'])
        if (parsed.scheme or parsed.netloc) and (
                parsed.scheme != 'https' or parsed.hostname != origin.hostname
                or (parsed.port if parsed.port is not None else 443) != (origin.port if origin.port is not None else 443)
                or parsed.username is not None or parsed.password is not None):
            fail('MetadataOverride enclosure has a different origin')
    except ValueError:
        fail('invalid MetadataOverride enclosure origin')
    pattern = (r'/hcmRestApi/resources/(?:latest|[0-9]+(?:\.[0-9]+)*)/dataLoaderBusinessObjects/'
               + re.escape(quote(str(business_object_id), safe='')) + r'/enclosure/MetadataOverride')
    if parsed.query or parsed.fragment or not re.fullmatch(pattern, parsed.path):
        fail('MetadataOverride enclosure does not belong to the selected object')
    return href


def read_override(reads, href):
    try:
        raw = reads.get(href, binary=True)
    except ResolutionError as exc:
        if 'HTTP 404' in str(exc):
            raise ResolutionError('SPL-DATE-OVERRIDE-MISSING: MetadataOverride content is absent', 'catalog_mismatch') from None
        if exc.failure_class == 'auth/authz':
            raise ResolutionError('SPL-DATE-OVERRIDE-ACCESS: MetadataOverride access failed', 'auth/authz') from None
        raise
    try:
        if not isinstance(raw, bytes) or not raw or len(raw) > MAX_OVERRIDE_BYTES:
            raise ValueError()
        def unique(pairs):
            result = {}
            for key, value in pairs:
                if key in result:
                    raise ValueError()
                result[key] = value
            return result
        value = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
        if not isinstance(value, dict) or value.get('EffectiveDated') not in ('Y', 'N'):
            raise ValueError()
    except (UnicodeError, ValueError):
        raise ResolutionError('SPL-DATE-OVERRIDE-INVALID: bounded JSON with an explicit EffectiveDated value required', 'catalog_mismatch') from None
    if value['EffectiveDated'] != 'Y':
        fail('MetadataOverride conflicts with EFFECTIVE_DATED mapping')
    return {'effective_dated': value['EffectiveDated'], 'sha256': hashlib.sha256(raw).hexdigest(),
            'evidence_ref': href}


def collect(request, envelope, audit, registration, reads, owner_evidence=None, now=None):
    """Read the declared override and exact public control mapping identities."""
    if not validate_envelope(request, envelope, now):
        fail('fresh request-bound read envelope required')
    if any(getattr(reads, k, None) != request[k] for k in ('environment', 'host', 'runbook_ref')):
        fail('reader target differs from the request')
    identity = target(request, audit)
    control_rows(audit)
    # An explicitly supplied owner report must validate; never downgrade a bad
    # report to public-only qualification. Ordinary operation uses current public
    # registration, without asserting unseen persisted columns or flags.
    owner = validate_owner(request, audit, owner_evidence, now) if owner_evidence is not None else None
    href = override_link(registration, request, identity['business_object_id'])
    override = read_override(reads, href)
    # Core's attribute projection omits VoMappingId. This supplemental read uses
    # the same declared collection and Core client, without changing Core.
    base = urlsplit(href).path.split('/enclosure/', 1)[0]
    path = base + '/child/childBusinessObjects/' + quote(identity['business_object_id'], safe='') + '/child/attributes'
    public = reads.get(path, {'fields': 'AttributeName,AttrMapId,BusinessObjectId' + (',VoMappingId' if owner is not None else ''),
        'q': "AttributeName IN ('EffectiveStartDate','EffectiveEndDate','effectiveOf')", 'limit': '4', 'offset': '0'})
    rows = public.get('items') if isinstance(public, dict) else None
    if (not isinstance(rows, list) or len(rows) != 3 or public.get('hasMore') is not False
            or public.get('offset', 0) != 0 or any(not isinstance(r, dict) for r in rows)):
        fail('current public date mapping observation is incomplete')
    controls = [{'name': r.get('AttributeName'), 'attribute_mapping_id': str(r.get('AttrMapId')),
                 **({'vo_mapping_id': str(r['VoMappingId'])} if r.get('VoMappingId') is not None else {}),
                 'business_object_id': str(r.get('BusinessObjectId'))} for r in rows]
    fact = {k: deepcopy(envelope[k]) for k in ('binding', 'checked_at', 'expires_at')}
    if owner is not None:
        # A fresh public read cannot renew the non-public owner evidence.
        fact['expires_at'] = min((envelope['expires_at'], owner['expires_at']),
                                key=lambda v: datetime.fromisoformat(v.replace('Z', '+00:00')))
    fact.update(version=1 if owner is not None else 2, source=SOURCE, target=identity, metadata_override=override,
                public_controls=controls)
    if owner is not None:
        fact['owner_mapping'] = deepcopy(owner)
    validate(request, audit, fact, now)
    return fact


def validate(request, audit, evidence, now=None):
    if (not validate_envelope(request, evidence, now) or evidence.get('version') not in (1, 2)
            or evidence.get('source') != SOURCE or evidence.get('target') != target(request, audit)):
        fail('current request-bound date transport observation required')
    version = evidence['version']
    owner = validate_owner(request, audit, evidence.get('owner_mapping'), now) if version == 1 else None
    if version == 2 and 'owner_mapping' in evidence:
        fail('public-contract evidence cannot carry an unvalidated owner report')
    expected = control_rows(audit)
    override = evidence.get('metadata_override', {})
    if (not isinstance(override, dict) or override.get('effective_dated') != 'Y'
            or not re.fullmatch(r'[0-9a-f]{64}', str(override.get('sha256', '')))):
        fail('current MetadataOverride observation required')
    override_link({'links': [{'rel': 'enclosure', 'name': 'MetadataOverride',
                             'href': override.get('evidence_ref')}]}, request,
                  evidence['target']['business_object_id'])
    controls = evidence.get('public_controls')
    if (not isinstance(controls, list) or len(controls) != 3 or any(not isinstance(r, dict) for r in controls)
            or {r.get('name') for r in controls} != CONTROLS):
        fail('current public control mapping identities required')
    for row in controls:
        if (row.get('attribute_mapping_id') != expected[row['name']]
                or (version == 1 or 'vo_mapping_id' in row) and row.get('vo_mapping_id') != evidence['target']['vo_mapping_id']
                or row.get('business_object_id') != evidence['target']['business_object_id']):
            fail('public control mappings differ from the current reviewed mapping')
    if owner is None:
        return {'observed_date_type': None, 'declared_date_type': 'EFFECTIVE_DATED',
                'qualification_basis': 'current_public_registration', 'body_attribute_present': False,
                'persisted_mapping_verified': False, 'runtime_mapping_verified': False,
                'source_contract': CONTRACT, 'owner_report_reference': None}
    return {'observed_date_type': owner['bus_obj_date_type'], 'body_attribute_present': False,
            'persisted_mapping_verified': True, 'runtime_mapping_verified': False,
            'source_contract': CONTRACT, 'owner_report_reference': owner['report_reference']}
