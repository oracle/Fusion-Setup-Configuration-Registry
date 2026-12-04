"""Task-owned issuer validation. Pure functions: no network, approval or mutation."""
from datetime import datetime, timezone
import hashlib
import json
from urllib.parse import urlsplit

ALIASES = {'EXM_CORPORATE_CARD_ISSUER', 'ORA_EXM_SETUP_PARTY_REFERENCE'}
KEYS = {'PartyNumber', 'PartySiteNumber'}
FIELDS = KEYS | {'PartyName', 'PartySiteName', 'Status', 'Address1', 'Address2', 'Address3', 'Address4', 'Country', 'City', 'State', 'Province', 'PostalCode', 'CreatedByModule', 'CreatedByModule1', 'CreatedByModule2', 'CreatedByModule3'}
REQUIRED = KEYS | {'PartyName', 'Country', 'Status'}
ADDRESS = {'Address1', 'Address2', 'Address3', 'Address4', 'Country', 'City', 'State', 'Province', 'PostalCode'}
# EO Precision provides an upper bound in characters regardless of whether the
# deployed storage uses byte or character semantics. It does NOT prove the unit.
# Exact target length semantics for all supplied fields are a reference gate.
CEILINGS = {'PartyNumber': 30, 'PartySiteNumber': 30, 'PartyName': 360, 'PartySiteName': 240, 'CreatedByModule': 30}


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode('utf-8')).hexdigest()


def records(design):
    return [{**op['targetKey'], **op['values']} for op in design['operations']]


def effective_field_values(row):
    """Values whose deployed limits apply, including the importer's site default.

    Keep the input and its digest unchanged: the fallback is a server default,
    not an input normalization or authorization to change the requested design.
    """
    return {**row, 'PartySiteName': row.get('PartySiteName') or 'EXM_PARTY_SITE_' + row['PartyName']}


def design_digest(design):
    # Aliases, operation IDs and prose do not alter the requested business data.
    return digest(sorted(records(design), key=lambda r: (r['PartyNumber'], r['PartySiteNumber'])))


def check_inputs(design):
    errors = []
    def fail(row, field, code, message):
        errors.append({'row': row, 'field': field, 'code': code, 'message': message})
    if not isinstance(design, dict) or not isinstance(design.get('operations'), list) or not design['operations']:
        return {'status': 'FAIL', 'errors': [{'code': 'OPERATIONS', 'message': 'A nonempty operations array is required.'}]}
    seen, parties, sites = set(), {}, {}
    for i, op in enumerate(design['operations'], 1):
        if not isinstance(op, dict):
            fail(i, '', 'SHAPE', 'Operation must be an object.'); continue
        if op.get('action') != 'create' or op.get('entity') not in ALIASES:
            fail(i, '', 'OPERATION', 'Only issuer create is supported.')
        target, values = op.get('targetKey'), op.get('values')
        if not isinstance(target, dict) or not isinstance(values, dict):
            fail(i, '', 'SHAPE', 'targetKey and values must be objects.'); continue
        if set(target) != KEYS:
            fail(i, 'targetKey', 'IDENTITY', 'Supply exactly PartyNumber and PartySiteNumber.')
        if set(target) & set(values):
            fail(i, 'values', 'IDENTITY', 'Identity must not be repeated in values.')
        row = {**target, **values}
        for field in sorted(set(row) - FIELDS):
            fail(i, field, 'UNSUPPORTED_FIELD', 'Unsupported issuer-create field; preserve it as pending scope outside this design.')
        for field in sorted(REQUIRED):
            if not isinstance(row.get(field), str) or not row[field].strip():
                fail(i, field, 'REQUIRED', 'Must be a nonblank string.')
        for field, value in row.items():
            if not isinstance(value, str):
                fail(i, field, 'TYPE', 'Must be text; do not coerce numeric identifiers or postal codes.'); continue
            if value != value.strip():
                fail(i, field, 'WHITESPACE', 'Remove leading/trailing whitespace explicitly; values are not silently trimmed.')
            if any(ord(c) < 32 or 0x7f <= ord(c) <= 0x9f or 0xd800 <= ord(c) <= 0xdfff or (ord(c) & 0xffff) in (0xfffe, 0xffff) for c in value):
                fail(i, field, 'CONTROL_CHARACTER', 'Control characters, surrogate code points and XML noncharacters are not accepted.')
            if field in CEILINGS and len(value) > CEILINGS[field]:
                fail(i, field, 'LENGTH', f'Exceeds the reviewed EO precision ceiling of {CEILINGS[field]}; exact target byte/character semantics also require validation.')
        if not row.get('PartySiteName') and isinstance(row.get('PartyName'), str) and len('EXM_PARTY_SITE_' + row['PartyName']) > CEILINGS['PartySiteName']:
            fail(i, 'PartySiteName', 'DERIVED_LENGTH', 'Supply an explicit site name; the source-derived fallback would exceed the site-name precision ceiling.')
        if row.get('Status') not in ('A', 'I', 'M'):
            fail(i, 'Status', 'STATUS', 'Use the explicit source code A, I or M; no implicit Active default.')
        country = row.get('Country')
        if not isinstance(country, str) or len(country) != 2 or not country.isascii() or not country.isalpha() or country != country.upper():
            fail(i, 'Country', 'COUNTRY', 'Use an uppercase two-letter code; enabled tenant membership is checked separately.')
        # An address is the requested scope. Country alone is not a supplied address.
        if not any(isinstance(row.get(f), str) and row[f].strip() for f in ADDRESS - {'Country'}):
            fail(i, 'Address1', 'ADDRESS_MISSING', 'Supply address details; the tenant determines which address components are required.')
        if not all(isinstance(target.get(k), str) and target[k].strip() for k in KEYS):
            continue
        party, site = target['PartyNumber'], target['PartySiteNumber']
        key = (party, site)
        if key in seen:
            fail(i, 'targetKey', 'DUPLICATE', 'Duplicate issuer target across equivalent CSV aliases.')
        seen.add(key)
        context = (row.get('PartyName'), row.get('Status'), row.get('CreatedByModule', ''))
        if party in parties and parties[party] != context:
            fail(i, 'PartyNumber', 'PARTY_CONFLICT', 'All sites for a party must agree on its name, status and party module override.')
        parties[party] = context
        if site in sites and sites[site] != party:
            fail(i, 'PartySiteNumber', 'SITE_CONFLICT', 'One site number cannot belong to different parties.')
        sites[site] = party
    return {'status': 'FAIL' if errors else 'PASS', 'errors': errors, 'scope': 'static-input-only', 'submissionReady': False}


def timestamp(value):
    if not isinstance(value, str):
        raise ValueError('Timezone-aware timestamp required.')
    result = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if result.tzinfo is None:
        raise ValueError('Timestamp must include timezone.')
    return result


def origin(value):
    p = urlsplit(value)
    if p.scheme != 'https' or not p.hostname or p.username or p.password or p.query or p.fragment or p.path not in ('', '/'):
        raise ValueError('A credential-free HTTPS origin is required.')
    return value.rstrip('/')


def envelope_errors(evidence, design, environment, base_url, max_age_seconds=3600, now=None):
    now = now or datetime.now(timezone.utc)
    errors = []
    if not isinstance(evidence, dict):
        return ['Missing evidence object.']
    try:
        if not isinstance(max_age_seconds, int) or isinstance(max_age_seconds, bool) or not 1 <= max_age_seconds <= 86400:
            raise ValueError('Freshness window must be 1..86400 seconds (execution policy, not a Fusion rule).')
        if not isinstance(environment, str) or not environment.strip():
            raise ValueError('Target environment is required.')
        if evidence.get('environment') != environment or origin(evidence.get('baseUrl', '')) != origin(base_url):
            errors.append('Evidence does not match the selected environment/origin.')
        if evidence.get('designSha256') != design_digest(design):
            errors.append('Evidence is bound to a different business design.')
        age = (now - timestamp(evidence.get('capturedAt'))).total_seconds()
        if age < -60 or age > max_age_seconds:
            errors.append('Evidence is stale or future-dated; collect a fresh snapshot.')
    except (ValueError, TypeError, AttributeError) as exc:
        errors.append(str(exc))
    return errors


def collection(evidence, name, scope):
    """Normalized core-client collection with explicit completeness and scope."""
    c = evidence.get(name)
    if not isinstance(c, dict) or c.get('scope') != scope or c.get('complete') is not True or c.get('visibilityConfirmed') is not True or not isinstance(c.get('sourceRef'), str) or not c['sourceRef'].strip():
        raise ValueError(f'{name}: complete, visibility-confirmed scoped evidence with a sourceRef is required.')
    pages = c.get('pages')
    if not isinstance(pages, list) or not pages:
        raise ValueError(f'{name}: at least one page is required, even for zero matches.')
    rows, offset = [], 0
    for i, page in enumerate(pages):
        if not isinstance(page, dict) or not isinstance(page.get('items'), list) or not all(isinstance(x, dict) for x in page['items']):
            raise ValueError(f'{name}: invalid items page.')
        if type(page.get('offset')) is not int or page['offset'] != offset or type(page.get('count')) is not int or page['count'] != len(page['items']):
            raise ValueError(f'{name}: inconsistent pagination/count.')
        if page.get('hasMore') is not (i < len(pages) - 1):
            raise ValueError(f'{name}: incomplete or inconsistent pagination.')
        if i < len(pages) - 1 and not page['items']:
            raise ValueError(f'{name}: empty intermediate page.')
        rows.extend(page['items']); offset += len(page['items'])
    return rows


def check_references(design, evidence, environment, base_url, max_age_seconds=3600, now=None):
    static = check_inputs(design)
    if static['status'] != 'PASS':
        return {'status': 'FAIL', 'errors': static['errors'], 'submissionReady': False}
    failures = [{'check': 'binding', 'message': e} for e in envelope_errors(evidence, design, environment, base_url, max_age_seconds, now)]
    if failures:
        return {'status': 'BLOCKED', 'errors': failures, 'submissionReady': False}
    rows = records(design)
    scope = sorted({r['PartyNumber'] for r in rows})
    sites = sorted({r['PartySiteNumber'] for r in rows})
    def get(name, keys):
        try:
            items = collection(evidence, name, keys)
            key_field = {'parties': 'PartyNumber', 'sites': 'PartySiteNumber', 'countries': 'Country', 'fieldConstraints': 'field', 'modules': 'module'}.get(name)
            if key_field and any(not isinstance(item.get(key_field), str) or item[key_field] not in keys for item in items):
                raise ValueError(f'{name}: missing or out-of-scope identity in evidence.')
            if name == 'sites' and any(not isinstance(item.get('PartyNumber'), str) or not item['PartyNumber'] for item in items):
                raise ValueError('sites: owner identity is missing.')
            return items
        except ValueError as exc:
            failures.append({'check': name, 'message': str(exc)}); return None
    parties = get('parties', scope)
    owners = get('sites', sites)
    countries = get('countries', sorted({r['Country'] for r in rows}))
    constraints = get('fieldConstraints', sorted({f for r in rows for f in effective_field_values(r)}))
    modules = sorted({v for r in rows for k, v in r.items() if k.startswith('CreatedByModule') and v})
    module_rows = get('modules', modules) if modules else []
    addresses = get('addresses', [list(k) for k in sorted((r['PartyNumber'], r['PartySiteNumber']) for r in rows)])
    def fail(check, row, message):
        failures.append({'check': check, 'targetKey': {k: row[k] for k in sorted(KEYS)}, 'message': message})
    for row in rows:
        if parties is not None:
            matches = [p for p in parties if p.get('PartyNumber') == row['PartyNumber']]
            if matches:
                fail('parties', row, 'Party already exists or is ambiguous. New-issuer mode cannot silently add a site or update/retry it; reconcile existing state first.')
        if owners is not None and any(s.get('PartySiteNumber') == row['PartySiteNumber'] for s in owners):
            fail('sites', row, 'Site number already exists; do not rely on importer EXM_ renaming or truncation.')
        if countries is not None:
            matches = [c for c in countries if c.get('Country') == row['Country']]
            if len(matches) != 1 or matches[0].get('enabled') is not True:
                fail('countries', row, 'Country must resolve to exactly one enabled tenant territory.')
            elif not isinstance(matches[0].get('requiredFields'), list) or not all(isinstance(f, str) and f in ADDRESS for f in matches[0]['requiredFields']):
                fail('countries', row, 'Tenant address requiredness contract is missing or invalid.')
            else:
                for field in matches[0]['requiredFields']:
                    if not row.get(field): fail('countries', row, f'Tenant requires {field}.')
        if constraints is not None:
            for field, value in effective_field_values(row).items():
                matches = [c for c in constraints if c.get('field') == field]
                if len(matches) != 1:
                    fail('fieldConstraints', row, f'{field}: one source-qualified constraint is required.'); continue
                c = matches[0]
                if type(c.get('maxLength')) is not int or c['maxLength'] < 1 or c.get('lengthUnit') not in ('characters', 'bytes') or not c.get('sourceRef'):
                    fail('fieldConstraints', row, f'{field}: exact length/unit/source is unresolved.'); continue
                size = len(value) if c['lengthUnit'] == 'characters' else len(value.encode('utf-8'))
                if size > c['maxLength']: fail('fieldConstraints', row, f'{field} exceeds target {c["lengthUnit"]} limit {c["maxLength"]}.')
        if module_rows is not None:
            for field, value in row.items():
                if field.startswith('CreatedByModule') and value:
                    matches = [m for m in module_rows if m.get('module') == value]
                    if len(matches) != 1 or matches[0].get('valid') is not True:
                        fail('modules', row, f'{field}: override is not qualified in target.')
        if addresses is not None:
            matches = [a for a in addresses if a.get('targetKey') == {k: row[k] for k in KEYS}]
            if len(matches) != 1 or matches[0].get('rowSha256') != digest(row) or matches[0].get('status') != 'PASS' or not matches[0].get('sourceRef'):
                fail('addresses', row, 'Exact address/geography validation receipt is missing or failed; country shape alone is insufficient.')
    statuses = evidence.get('createStatuses')
    if not isinstance(statuses, dict) or not statuses.get('sourceRef') or not isinstance(statuses.get('allowed'), list) or any(r['Status'] not in statuses['allowed'] for r in rows):
        failures.append({'check': 'createStatuses', 'message': 'Source-qualified new-issuer status semantics are required; A/I/M membership alone does not qualify merged-status creation.'})
    grants = evidence.get('authorization')
    if not isinstance(grants, dict) or not all(grants.get(k) is True for k in ['identityVerified', 'readVisibilityVerified', 'importPrivilegeVerified', 'runbookActive']) or not grants.get('sourceRef') or not grants.get('principal') or not grants.get('runbookId'):
        failures.append({'check': 'authorization', 'message': 'Target principal, scoped visibility, import privileges and active Run Book require current workflow evidence.'})
    return {'status': 'BLOCKED' if failures else 'PASS', 'errors': failures, 'submissionReady': not failures, 'designSha256': design_digest(design), 'environment': environment, 'baseUrl': base_url, 'approvalGranted': False}


def verify_readback(design, evidence, environment, base_url, max_age_seconds=3600, now=None):
    static = check_inputs(design)
    if static['status'] != 'PASS': return {'status': 'FAIL', 'errors': static['errors'], 'operations': []}
    errors = envelope_errors(evidence, design, environment, base_url, max_age_seconds, now)
    if errors: return {'status': 'UNVERIFIED', 'errors': errors, 'operations': []}
    try: orgs = collection(evidence, 'organizations', sorted({r['PartyNumber'] for r in records(design)}))
    except ValueError as exc: return {'status': 'UNVERIFIED', 'errors': [str(exc)], 'operations': []}
    outcomes = []
    for row in records(design):
        issues = []
        matches = [o for o in orgs if o.get('PartyNumber') == row['PartyNumber']]
        state = 'MISSING' if not matches else 'CONFLICT'
        if len(matches) != 1:
            issues.append('Expected exactly one organization; absence is scoped to confirmed visibility.')
        else:
            org = matches[0]
            for local, remote in [('PartyName', 'OrganizationName'), ('Status', 'Status')]:
                if org.get(remote) != row[local]: issues.append(f'{local} differs or is not observable.')
            if not org.get('PartyId'): issues.append('PartyId is not observable.')
            try:
                addrs = collection(org, 'addresses', [row['PartyNumber']])
                usages = collection(org, 'usages', [row['PartyNumber']])
            except ValueError as exc: issues.append(str(exc)); addrs=[]; usages=[]
            sites = [a for a in addrs if a.get('AddressNumber') == row['PartySiteNumber']]
            if len(sites) != 1: issues.append('Expected exactly one requested site; nested pagination must be complete.')
            else:
                site = sites[0]
                if not site.get('PartySiteId') or not site.get('LocationId'): issues.append('PartySiteId/LocationId is not observable.')
                for field in ADDRESS:
                    # Omitted address lines must still be observable as empty;
                    # masked/missing fields do not equal a verified blank.
                    if field not in site or (site[field] is not None and not isinstance(site[field], str)) or ('' if site[field] is None else site[field]) != row.get(field, ''):
                        issues.append(f'{field} differs, is masked, or is missing.')
                expected_name = row.get('PartySiteName') or 'EXM_PARTY_SITE_' + row['PartyName']
                if site.get('PartySiteName') != expected_name: issues.append('PartySiteName differs or is missing.')
            if not any(u.get('PartyUsageCode') == 'CREDIT_CARD_PROVIDER' for u in usages): issues.append('Issuer usage CREDIT_CARD_PROVIDER is not observable.')
            state = 'VERIFIED' if not issues else 'CONFLICT'
        outcomes.append({'targetKey': {k: row[k] for k in sorted(KEYS)}, 'state': state, 'errors': issues, 'automaticRetryAllowed': False})
    return {'status': 'PASS' if all(o['state'] == 'VERIFIED' for o in outcomes) else 'UNVERIFIED', 'operations': outcomes, 'errors': errors, 'automaticRetryAllowed': False, 'retryGuidance': 'Never replay the whole batch. Preserve verified rows; inspect incomplete/failed jobs and partial party/site state. Prepare a new absent-target-only design with fresh evidence and new core approval.'}
