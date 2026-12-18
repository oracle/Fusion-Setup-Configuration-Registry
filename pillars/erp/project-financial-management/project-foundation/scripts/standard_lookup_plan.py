"""Offline request planning for fixed Project Foundation Standard Lookups.

Task entry points bind the lookup type. The caller supplies Fusion evidence and
retains the execution approval. This module produces proposals only.
"""
import argparse
import datetime as dt
import hashlib
import json
import sys
from urllib.parse import quote, unquote, urlsplit

import standard_lookup_input as request_input

IDENTITIES = {'LookupType', 'LookupCode', 'ViewApplicationId', 'SetId'}


def bound(document, environment, label):
    request_input.require(isinstance(document, dict), f'Required target-bound evidence missing: {label}')
    request_input.require(document.get('environment') == environment, f'Evidence target mismatch: {label}.environment')
    stamp = document.get('captured_at')
    message = f'{label}.captured_at must be a valid ISO timestamp with a timezone and cannot be in the future'
    request_input.require(isinstance(stamp, str) and bool(stamp), message)
    try:
        captured = dt.datetime.fromisoformat(stamp.replace('Z', '+00:00'))
    except ValueError:
        raise request_input.ContractError(message) from None
    request_input.require(captured.tzinfo is not None and captured <= dt.datetime.now(dt.timezone.utc), message)


def complete_items(collection, label):
    request_input.require(isinstance(collection, dict) and collection.get('hasMore') is False,
                          f'{label}.hasMore must be false')
    items = collection.get('items')
    request_input.require(isinstance(items, list) and all(isinstance(item, dict) for item in items),
                          f'{label}.items must be a list of objects')
    return items


def validate_request(request):
    request_input.require(isinstance(request, dict) and set(request) <= request_input.REQUEST_FIELDS, 'Unsupported request properties')
    request_input.require(request.get('operation') in ('create', 'validate', 'update_dff'), 'Unsupported operation')
    rows = request.get('records')
    request_input.require(isinstance(rows, list) and bool(rows) and all(isinstance(r, dict) for r in rows), 'Nonempty records required')
    for row in rows:
        request_input.require(set(row) <= {'LookupCode', *request_input.FIELDS, 'dff'}, 'Unknown fields: resolve DFF intent before choosing a route')
        request_input.require(isinstance(row.get('LookupCode'), str), 'Each record requires a text LookupCode')
        if 'dff' in row:
            request_input.require(isinstance(row['dff'], dict) and bool(row['dff']), 'Resolve requested DFF fields; dff must be a nonempty object')
    request_input.require(request['operation'] != 'update_dff' or all('dff' in r for r in rows), 'update_dff requires DFF values on every row')


def https_url(url, label):
    message = f'Invalid {label}'
    request_input.require(isinstance(url, str) and not any(c.isspace() or ord(c) <= 32 or ord(c) == 127 for c in url)
                          and '\\' not in url, message)
    try:
        parsed = urlsplit(url)
        port = parsed.port
    except ValueError:
        raise request_input.ContractError(message) from None
    request_input.require(parsed.scheme == 'https' and parsed.hostname and parsed.username is None
                          and parsed.password is None and not parsed.query and not parsed.fragment
                          and port != 0 and not parsed.netloc.endswith(':'), message)
    return parsed


def returned_self_link(item, code, target_origin, resource):
    context = item.get('@context', {})
    request_input.require(isinstance(context, dict), f'{code} {resource} item @context must be an object')
    links = context.get('links', item.get('links', []))
    request_input.require(isinstance(links, list) and all(isinstance(link, dict) for link in links),
                          f'{code} {resource} item links must be a list of objects')
    matches = [link.get('href') for link in links if link.get('rel') == 'self']
    request_input.require(len(matches) == 1, f'Exact returned {resource} self link required')
    parsed = https_url(matches[0], f'{resource} self link')
    expected = https_url(target_origin, 'configured target HTTPS origin')
    request_input.require(expected.path in ('', '/'), 'Configured target HTTPS origin must omit the resource path')
    request_input.require((parsed.hostname, parsed.port or 443) == (expected.hostname, expected.port or 443),
                          f'{resource} self link does not match the configured target origin')
    return matches[0], parsed.path


def dff_attributes(schema):
    request_input.require(isinstance(schema, dict), 'Deployed context describe required')
    attributes = schema.get('attributes')
    request_input.require(isinstance(attributes, list) and bool(attributes)
                          and all(isinstance(attr, dict) and isinstance(attr.get('name'), str) and bool(attr['name'])
                                  and isinstance(attr.get('properties', {}), dict) for attr in attributes),
                          'DFF describe attributes must be a nonempty list of named objects with object properties')
    names = [attr['name'] for attr in attributes]
    request_input.require(len(names) == len(set(names)), 'Ambiguous DFF metadata')
    return {attr['name']: attr for attr in attributes}


def has_dff_value(value):
    return value is not None and (not isinstance(value, str) or bool(value.strip()))


def is_required_dff(attr, check_configured_required):
    props = attr.get('properties', {})
    required = props.get('FND_ACFF_IsRequired')
    return attr.get('mandatory') is True or (
        check_configured_required and (props.get('FND_ACFF_SegmentName') or attr['name'] == '__FLEX_Context')
        and (required is True or required == 'true')
    )


def validate_dff(values, current, evidence, code, *, staged_create=False):
    new_code = current is None
    values = dict(values)
    if not new_code and '__FLEX_Context' in values:
        request_input.require('__FLEX_Context' in current, 'Saved DFF item is missing __FLEX_Context; read the complete item')
    current = current if current is not None else {}
    saved_context = current.get('__FLEX_Context')
    request_input.require(saved_context is None or (isinstance(saved_context, str) and bool(saved_context.strip())),
                          'Saved DFF __FLEX_Context must be an explicit null or nonblank context code')
    base_attrs = dff_attributes(evidence.get('base')) if new_code else {}
    default_context = base_attrs.get('__FLEX_Context', {}).get('defaultValue') if new_code else saved_context
    if default_context == '':
        default_context = None
    context = values.get('__FLEX_Context', default_context)
    request_input.require(context is None or (isinstance(context, str) and bool(context.strip())),
                          'Requested DFF __FLEX_Context must be a context code')
    request_input.require(saved_context in (None, context), 'Switching an existing nonblank context requires a separate preservation contract')
    if context is not None:
        options = complete_items(evidence.get('contexts'), 'Incomplete context options')
        matches = [item for item in options if item.get('ContextCode') == context]
        request_input.require(len(matches) == 1 and matches[0].get('EnabledFlag') == 'Y'
                              and matches[0].get('DescriptiveFlexfieldCode') == 'FND_LOOKUP_VALUES_B',
                              'Unknown, ambiguous or disabled context')
        by_context = evidence.get('by_context')
        request_input.require(isinstance(by_context, dict), 'DFF evidence.by_context must be an object')
        attrs = dff_attributes(by_context.get(context))
        request_input.require(attrs.get('__FLEX_Context', {}).get('defaultValue') == context,
                              'Context describe does not match selected context')
    else:
        attrs = base_attrs if new_code else dff_attributes(evidence.get('base'))

    required_global = {key for key, attr in base_attrs.items()
                       if attr.get('properties', {}).get('FND_ACFF_IsGlobal') == 'true'
                       and is_required_dff(attr, True)}
    for key in sorted(required_global):
        request_input.require(key in attrs, f'Required global DFF field missing from the applicable describe: {key} for {code}')

    check_configured_required = new_code or staged_create
    changing_context = context != saved_context
    for key, attr in attrs.items():
        if key in IDENTITIES or key == '__FLEX_Context_DisplayValue':
            continue
        props = attr.get('properties', {})
        is_segment = bool(props.get('FND_ACFF_SegmentName'))
        is_global = props.get('FND_ACFF_IsGlobal') == 'true'
        if check_configured_required and key != '__FLEX_Context' and is_segment and not is_global and context is None:
            continue
        check_segment_required = check_configured_required or (changing_context and is_segment and not is_global)
        if key not in required_global and not is_required_dff(attr, check_segment_required):
            continue
        existing = current.get(key) if not changing_context or is_global else None
        if new_code and key not in values:
            default = context if key == '__FLEX_Context' else attr.get('defaultValue')
            if has_dff_value(default):
                values[key] = default
        name = attr.get('title') or key
        request_input.require(has_dff_value(values.get(key, existing)),
                              f'Required deployed DFF field missing: {name} ({key}) for {code}')

    if new_code and context is not None and any(
        key != '__FLEX_Context' and attrs.get(key, {}).get('properties', {}).get('FND_ACFF_SegmentName')
        and attrs[key].get('properties', {}).get('FND_ACFF_IsGlobal') != 'true' for key in values
    ):
        values.setdefault('__FLEX_Context', context)
    for key, value in values.items():
        attr = attrs.get(key)
        request_input.require(attr is not None and key not in IDENTITIES and key != '__FLEX_Context_DisplayValue', 'Unknown or protected DFF field: ' + key)
        props = attr.get('properties', {})
        request_input.require(attr.get('updatable') is True and (key == '__FLEX_Context' or props.get('FND_ACFF_SegmentName')), 'DFF field is not a writable segment: ' + key)
        request_input.require(attr.get('type') == 'string' and isinstance(value, str) and bool(value.strip())
                              and not any(ord(c) < 32 or ord(c) == 127 for c in value),
                              'Only nonblank text DFF values are supported; no clears: ' + key)
        try:
            limits = [int(v) for v in (attr.get('maxLength'), props.get('FND_ACFF_MaximumLength')) if v is not None]
        except (ValueError, TypeError, OverflowError):
            raise request_input.ContractError('Invalid DFF length metadata for ' + key) from None
        request_input.require(bool(limits) and len(value) <= min(limits), 'DFF value exceeds deployed length: ' + key)
        if key != '__FLEX_Context':
            request_input.require(str(props.get('FND_ACFF_ValueSetInfo', '')).endswith('#FORMAT_ONLY'), 'DFF value-set validation is not supported for this field: ' + key)
            request_input.require(context is not None or props.get('FND_ACFF_IsGlobal') == 'true', 'Context-specific segment requires a resolved context')
    return values


def preview_sha256(preview):
    canonical = json.dumps(preview, sort_keys=True, separators=(',', ':'), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(canonical.encode('utf-8')).hexdigest()


class StandardLookupPlanner:
    """Bind planning and evidence checks to one fixed task lookup type."""

    def __init__(self, lookup_type):
        self.lookup_type = lookup_type
        self.lookup_type_endpoint = '/fscmRestApi/resources/11.13.18.05/standardLookups/' + lookup_type
        self.collection = self.lookup_type_endpoint + '/child/lookupCodes'

    def snapshot_parent(self, snapshot, environment):
        bound(snapshot, environment, 'snapshot')
        parent = snapshot.get('parent')
        request_input.require(isinstance(parent, dict) and parent.get('LookupType') == self.lookup_type
                              and parent.get('CustomizationLevel') == 'E', 'Existing extensible parent required')
        return parent

    def snapshot_codes(self, snapshot, environment):
        self.snapshot_parent(snapshot, environment)
        items = complete_items(snapshot, 'snapshot')
        request_input.require(all(isinstance(row.get('LookupCode'), str) and bool(row['LookupCode'])
                                  and isinstance(row.get('Meaning'), str) for row in items),
                              'Current codes require exact LookupCode and Meaning')
        request_input.require(all(row.get('LookupType', self.lookup_type) == self.lookup_type
                                  for row in items),
                              'Current code belongs to a different lookup type')
        current = {row['LookupCode']: row for row in items}
        request_input.require(len(current) == len(items), 'Ambiguous current codes')
        return current

    def dff_item(self, row):
        code = row['LookupCode']
        items = complete_items(row.get('lookupsDFF'), f'{code} lookupsDFF (DFF item evidence)')
        request_input.require(len(items) == 1, f'Exactly one fully read DFF item required for {code}')
        item = items[0]
        request_input.require(item.get('LookupType') == self.lookup_type and item.get('LookupCode') == code,
                              f'DFF item identity does not match {self.lookup_type}/{code}')
        return item

    def plan_code_read(self, code, snapshot, environment, target_origin):
        request_input.validate_code(code)
        current = self.snapshot_codes(snapshot, environment)
        request_input.require(code in current, 'Code read requires an exact existing LookupCode')
        href, path = returned_self_link(current[code], code, target_origin, 'lookup code')
        parent_path, _, key = path.rpartition('/')
        decoded = unquote(unquote(key))
        request_input.require(parent_path == self.collection and bool(decoded) and decoded not in {'.', '..'}
                              and '/' not in decoded and '\\' not in decoded,
                              'Unexpected lookup-code item path')

        endpoint = href
        mode = 'RETURNED_LINK'
        if 'failed_returned_get' in snapshot:
            failure = snapshot['failed_returned_get']
            request_input.require(failure == {'method': 'GET', 'endpoint': href, 'http_status': 404},
                                  'The fallback requires HTTP 404 from the exact returned GET')
            encoded_code = quote(code, safe='')
            double_encoded_spaces = encoded_code.replace('%20', '%2520')
            eligible_keys = {
                double_encoded_spaces,
                encoded_code.replace('%27', '%2527'),
                double_encoded_spaces.replace('%27', '%2527'),
            } - {encoded_code}
            request_input.require(key in eligible_keys,
                                  'The returned item link does not double-encode spaces or apostrophes in the exact saved code')
            endpoint = self.collection + '/' + encoded_code
            mode = 'SINGLE_ENCODED_FALLBACK'

        result = {'environment': environment, 'LookupType': self.lookup_type, 'LookupCode': code,
                  'mode': mode, 'mutation_allowed': False}
        if 'item_readback' not in snapshot:
            return dict(result, status='READ_PROPOSED', read_operation={'method': 'GET', 'endpoint': endpoint})

        readback = snapshot['item_readback']
        request_input.require(isinstance(readback, dict) and readback.get('method') == 'GET'
                              and readback.get('endpoint') == endpoint and readback.get('http_status') == 200,
                              'Readback must be HTTP 200 from the selected GET endpoint')
        item = readback.get('item')
        request_input.require(isinstance(item, dict) and item.get('LookupCode') == code
                              and item.get('LookupType', self.lookup_type) == self.lookup_type,
                              'Readback identity does not match the exact lookup code')
        observed = {field: item[field] for field in ('LookupCode', *request_input.FIELDS) if field in item}
        return dict(result, status='ITEM_READ_VERIFIED', observed=observed)

    def self_link(self, item, code, target_origin):
        href, path = returned_self_link(item, code, target_origin, 'DFF')
        parent_path, _, key = path.rpartition('/')
        child_key = unquote(key)
        request_input.require(bool(child_key) and child_key not in {'.', '..'}
                              and '/' not in child_key and '\\' not in child_key
                              and unquote(parent_path) == self.collection + '/' + code + '/child/lookupsDFF',
                              'Unexpected DFF self link for ' + code)
        return href

    def base_create(self, body):
        return {'LookupCode': body['LookupCode'], 'phase': 'BASE_CREATE', 'method': 'POST',
                'endpoint': self.collection, 'body': body}

    def base_create_preview(self, environment, creates):
        return {'environment': environment, 'LookupType': self.lookup_type, 'base_creates': creates}

    def staged_create_preview(self, environment, creates, pending_dff):
        return {**self.base_create_preview(environment, creates),
                'dff_updates': [dict(entry, method='PATCH', resource='lookupsDFF')
                                for entry in pending_dff]}

    def plan_lookup_type_update(self, request, snapshot, environment):
        request_input.require(set(request) == {'operation', 'lookup_type'},
                              'update_lookup_type accepts only operation and lookup_type')
        values = request.get('lookup_type')
        limits = request_input.LOOKUP_TYPE_TEXT_LIMITS
        request_input.require(isinstance(values, dict) and bool(values),
                              'lookup_type must contain Meaning, Description, or both')
        unsupported = values.keys() - limits.keys()
        request_input.require(not unsupported, f'{self.lookup_type} currently supports updating Meaning and Description only. '
                              'Unsupported lookup type fields are ' + ', '.join(sorted(unsupported)) + '.')
        for field, value in values.items():
            request_input.validate_text(field, value, limits[field])
            request_input.require(not any(ord(char) < 32 or ord(char) == 127 for char in value),
                                  f'Control characters are unsupported in {field}')

        parent = self.snapshot_parent(snapshot, environment)
        request_input.require(isinstance(parent.get('Meaning'), str), 'snapshot.parent.Meaning must be text')
        request_input.require('Description' in parent and (parent['Description'] is None
                              or isinstance(parent['Description'], str)), 'snapshot.parent.Description must be text or null')
        for field in ('ModuleId', 'RestAccessSecured'):
            request_input.require(field in parent and (parent[field] is None or isinstance(parent[field], str)),
                                  f'snapshot.parent.{field} must be present as text or null for preservation checks')
        current = {field: parent[field] for field in values}
        changes = {field: value for field, value in values.items() if value != current[field]}
        operations = []
        if changes:
            operations.append({'LookupType': self.lookup_type, 'phase': 'LOOKUP_TYPE_UPDATE',
                               'method': 'PATCH', 'endpoint': self.lookup_type_endpoint, 'body': changes})
        return {
            'route': 'REST', 'environment': environment, 'operation': request['operation'],
            'status': 'VALIDATED_FOR_PREVIEW' if changes else 'ALREADY_CONFIGURED',
            'mutation_allowed': False, 'rest_operations': operations, 'pending_dff_after_verified_base': [],
            'outcomes': [{'LookupType': self.lookup_type, 'current': current, 'requested': values}],
            'next_action': ('Use Apps Common Lookups to approve the exact lookup-type PATCH and verify the saved parent.'
                            if changes else 'The requested lookup-type values already match.'),
        }

    def plan_code_update(self, request, snapshot, environment, target_origin):
        request_input.require(set(request) == {'operation', 'records'},
                              'update_code accepts only operation and records')
        records = request.get('records')
        request_input.require(isinstance(records, list) and bool(records), 'Nonempty records required')
        current = self.snapshot_codes(snapshot, environment)
        operations, outcomes = [], []
        seen_codes, changed_meanings = set(), set()
        for row in records:
            request_input.require(isinstance(row, dict) and set(row) <= {'LookupCode', *request_input.FIELDS},
                                  'update_code accepts LookupCode and standard code fields only')
            code = row.get('LookupCode')
            request_input.validate_code(code)
            request_input.require(code not in seen_codes, 'Duplicate request LookupCode: ' + code)
            seen_codes.add(code)
            request_input.require(code in current, 'update_code requires an existing LookupCode: ' + code)
            previous = current[code]
            requested = {field: row[field] for field in request_input.FIELDS if field in row}
            request_input.require(bool(requested), 'Provide at least one standard field to update for ' + code)
            request_input.validate_code_fields(requested)
            request_input.require(requested.keys() <= previous.keys(), 'Incomplete saved code fields for ' + code)
            observed = {field: request_input.observed_value(field, previous[field]) for field in requested}
            changes = {field: value for field, value in requested.items() if value != observed[field]}
            if 'StartDateActive' in changes or 'EndDateActive' in changes:
                dates = ('StartDateActive', 'EndDateActive')
                request_input.require(all(field in row or field in previous for field in dates),
                                      'Both effective dates must be known before updating ' + code)
                start, end = (row[field] if field in row else request_input.observed_value(field, previous[field])
                              for field in dates)
                if start and end:
                    request_input.require(request_input.date(start) <= request_input.date(end),
                                          'EndDateActive precedes StartDateActive for ' + code)
            if 'Meaning' in changes:
                meaning = changes['Meaning']
                request_input.require(meaning not in changed_meanings and not any(
                    saved['Meaning'] == meaning for other, saved in current.items() if other != code),
                    'Meaning belongs to another code or update: ' + meaning)
                changed_meanings.add(meaning)
            if changes:
                href, path = returned_self_link(previous, code, target_origin, 'lookup code')
                parent_path, _, key = path.rpartition('/')
                decoded_key = unquote(key)
                request_input.require(unquote(parent_path) == self.collection and bool(decoded_key)
                                      and decoded_key not in {'.', '..'} and '/' not in decoded_key
                                      and '\\' not in decoded_key,
                                      'Unexpected lookup code self link for ' + code)
                operations.append({'LookupCode': code, 'phase': 'CODE_UPDATE', 'method': 'PATCH',
                                   'endpoint': href, 'body': changes})
            outcomes.append({'LookupCode': code, 'current': observed, 'requested': requested})
        return {
            'route': 'REST', 'environment': environment, 'operation': 'update_code',
            'status': 'VALIDATED_FOR_PREVIEW' if operations else 'ALREADY_CONFIGURED',
            'mutation_allowed': False, 'rest_operations': operations, 'pending_dff_after_verified_base': [],
            'outcomes': outcomes,
            'next_action': ('Use Apps Common Lookups to approve the exact code PATCHes and verify the saved values.'
                            if operations else 'The requested lookup code values already match.'),
        }

    def plan(self, request, snapshot, evidence, environment, *, target_origin=None, staged_create=False):
        if isinstance(request, dict) and request.get('operation') == 'update_lookup_type':
            return self.plan_lookup_type_update(request, snapshot, environment)
        if isinstance(request, dict) and request.get('operation') == 'update_code':
            return self.plan_code_update(request, snapshot, environment, target_origin)
        validate_request(request)
        current = self.snapshot_codes(snapshot, environment)
        update = request['operation'] == 'update_dff'
        stripped = [{k: v for k, v in r.items() if k != 'dff'} for r in request['records']]
        validation = []
        for row in stripped:
            check = dict(row)
            if update:
                request_input.require(row.get('LookupCode') in current, 'update_dff cannot create a code')
                check.setdefault('Meaning', current[row['LookupCode']]['Meaning'])
            validation.append(check)
        normal = request_input.normalize(dict(request, operation='create', records=validation),
                                         default_enabled=False, existing_codes=current)
        if any('dff' in row or row['LookupCode'] not in current for row in request['records']):
            bound(evidence, environment, 'dff_evidence')
        operations, outcomes, pending_dff = [], [], []
        for raw, base, normalized in zip(request['records'], stripped, normal):
            code = normalized['LookupCode']
            previous = current.get(code)
            request_input.require(not any(x['Meaning'] == normalized['Meaning'] and x['LookupCode'] != code for x in current.values()), 'Meaning belongs to another code')
            if previous:
                assertions = base if update else normalized
                request_input.require(all(k in previous and request_input.observed_value(k, previous[k]) == v for k, v in assertions.items()), 'Existing standard fields conflict; no standard update permitted')
            saved = self.dff_item(previous) if previous and 'dff' in raw else None
            desired = {}
            if 'dff' in raw or not previous:
                desired = validate_dff(raw.get('dff', {}), saved, evidence, code, staged_create=staged_create)
            delta = {k: v for k, v in desired.items() if saved is None or saved.get(k) != v}
            request_input.require(not delta or not any(c.isspace() for c in code),
                        'DFF/context writes on an existing code containing spaces are unsupported by this skill. '
                        'Preserve the exact code and stop the request before any write.')
            if previous and delta:
                request_input.require(update, 'Existing DFF conflicts with create; explicitly request update_dff')
                operations.append({'LookupCode': code, 'phase': 'DFF_UPDATE', 'method': 'PATCH',
                                   'endpoint': self.self_link(saved, code, target_origin), 'body': delta})
            elif not previous:
                normalized.setdefault('EnabledFlag', 'Y')
                operations.append(self.base_create(normalized))
                if desired:
                    pending_dff.append({'LookupCode': code, 'desired_dff': desired})
            outcomes.append({'LookupCode': code, 'base': 'EXISTING_UNCHANGED' if previous else 'PROPOSED_CREATE', 'dff': 'PENDING_BASE_VERIFICATION' if not previous and desired else 'PROPOSED_UPDATE' if delta else 'UNCHANGED'})
        if request['operation'] == 'validate':
            next_action = 'Return the validation result without submitting any writes.'
        elif not operations:
            next_action = 'The saved values already match the request.'
        elif update:
            next_action = 'Use Apps Common Lookups to approve the exact DFF PATCHes and independently verify the saved values.'
        else:
            next_action = ('Request one explicit approval for the full create batch. Before each POST, recheck the '
                           'parent, code absence and Meaning uniqueness. Submit only the approved POST and independently '
                           'verify the saved code before continuing.')
        result = {'route': 'REST', 'status': 'VALIDATED_FOR_PREVIEW' if operations else 'ALREADY_CONFIGURED',
                  'operation': request['operation'], 'mutation_allowed': False,
                  'rest_operations': operations, 'pending_dff_after_verified_base': pending_dff,
                  'outcomes': outcomes, 'next_action': next_action}
        if request['operation'] == 'create' and pending_dff:
            preview = self.staged_create_preview(environment, operations, pending_dff)
            result['staged_create_preview'] = preview
            result['staged_create_preview_sha256'] = preview_sha256(preview)
            result['next_action'] = ('Request one explicit approval for the staged create preview. Submit base POSTs '
                                     'first. Verify every saved code and refresh DFF evidence before planning PATCHes.')
        elif request['operation'] == 'create' and operations:
            preview = self.base_create_preview(environment, operations)
            result['ordinary_create_preview'] = preview
            result['ordinary_create_preview_sha256'] = preview_sha256(preview)
        return result

    def plan_staged_dff(self, request, snapshot, evidence, environment, preview, base_readback, *,
                        approved_preview_sha256=None, target_origin=None):
        """Check a staged continuation against the original preview and saved state."""
        validate_request(request)
        request_input.require(request['operation'] == 'create',
                    'Staged DFF continuation requires the original REST create request')
        request_input.require(isinstance(preview, dict), 'Staged create preview with approved base creates required')
        request_input.require(isinstance(approved_preview_sha256, str) and bool(approved_preview_sha256),
                              'Original approved preview SHA-256 from the active approval is required')
        request_input.require(preview_sha256(preview) == approved_preview_sha256,
                              'Staged create preview does not match the original target and values or complete approved batch')
        creates = preview.get('base_creates')
        request_input.require(isinstance(creates, list) and bool(creates)
                              and all(isinstance(entry, dict) and isinstance(entry.get('LookupCode'), str) for entry in creates),
                              'Approved preview.base_creates must list objects with an exact LookupCode')
        codes = {entry['LookupCode'] for entry in creates}
        new_records = [row for row in request['records'] if row['LookupCode'] in codes]
        standard_request = dict(request, records=[{k: v for k, v in row.items() if k != 'dff'}
                                                  for row in new_records])
        bodies = request_input.normalize(standard_request)
        bound(evidence, environment, 'dff_evidence')
        pending_dff = []
        for row in new_records:
            code = row['LookupCode']
            desired = validate_dff(row.get('dff', {}), None, evidence, code)
            if desired:
                pending_dff.append({'LookupCode': code, 'desired_dff': desired})
        request_input.require(pending_dff and preview == self.staged_create_preview(
                        environment, [self.base_create(body) for body in bodies], pending_dff),
                    'Staged create preview does not match the original target and values')

        bound(base_readback, environment, 'base_readback')
        readback_items = base_readback.get('items')
        request_input.require(isinstance(readback_items, list) and len(readback_items) == len(codes)
                    and all(isinstance(row, dict) and isinstance(row.get('LookupCode'), str) for row in readback_items),
                    'One independent base readback per staged create required in base_readback.items')
        saved = {row['LookupCode']: row for row in readback_items}
        request_input.require(saved.keys() == codes, 'Independent base readback identities do not match the staged creates')
        request_input.require(
            all(row.get('LookupType', self.lookup_type) == self.lookup_type for row in saved.values()),
            'Independent base readback belongs to a different lookup type',
        )
        collection = self.snapshot_codes(snapshot, environment)
        for body in bodies:
            code = body['LookupCode']
            for observed, source in ((saved[code], 'Independent base readback'),
                                     (collection.get(code, {}), 'Saved code in complete collection')):
                request_input.require(all(k in observed and request_input.observed_value(k, observed[k]) == v for k, v in body.items()),
                            f'{source} does not match the staged create for {code}')

        # Reuse the existing planner for exact DFF item resolution and minimal deltas.
        desired = {entry['LookupCode']: entry['desired_dff'] for entry in pending_dff}
        continuation = {'operation': 'update_dff',
                        'records': [dict(body, dff=desired[body['LookupCode']])
                                    for body in bodies if body['LookupCode'] in desired]}
        result = self.plan(continuation, snapshot, evidence, environment, target_origin=target_origin, staged_create=True)
        if result['rest_operations']:
            result['next_action'] = ('Confirm the saved base verification and the original staged approval for the exact '
                                     'children and changes. Submit the approved DFF PATCHes and verify the saved values.')
        else:
            result['next_action'] = 'The approved DFF values already match the saved records.'
        return result

    def main(self):
        parser = argparse.ArgumentParser(description=__doc__)
        intent = parser.add_mutually_exclusive_group(required=True)
        intent.add_argument('--request', help='Project JSON request for validation or write planning')
        intent.add_argument('--read-code', help='Exact existing lookup code to read without a write')
        for name in ('environment', 'project-id'):
            parser.add_argument('--' + name, required=True)
        parser.add_argument('--snapshot', help='Project JSON path, or "-" to read the live lookup snapshot from standard input')
        parser.add_argument('--target-origin', help='Configured Fusion HTTPS origin for item link validation')
        parser.add_argument('--approved-preview-sha256', help='Original preview fingerprint retained by the active approval workflow')
        optional_inputs = ('dff-evidence', 'staged-create-preview', 'base-readback')
        for name in optional_inputs:
            parser.add_argument('--' + name)
        parser.add_argument('--dry-run', action='store_true', help='Print proposal only; this planner always writes no files and never executes')
        args = parser.parse_args()
        try:
            if args.read_code is not None:
                request_input.require(args.snapshot == '-', 'Code read planning requires the live snapshot on standard input (--snapshot -)')
                request_input.require(not any(getattr(args, name.replace('-', '_')) for name in
                                              (*optional_inputs, 'approved-preview-sha256')),
                                      'Code reads accept only the live lookup snapshot and target')
                result = self.plan_code_read(args.read_code, json.load(sys.stdin), args.environment, args.target_origin)
                print(json.dumps(result, indent=2))
                return 0
            inputs = {}
            for name in ('request', 'snapshot', *optional_inputs):
                value = getattr(args, name.replace('-', '_'))
                if name == 'snapshot' and isinstance(inputs['request'], dict):
                    if inputs['request'].get('operation') in ('update_lookup_type', 'update_code'):
                        request_input.require(value == '-', 'The update requires the live lookup snapshot on standard input (--snapshot -)')
                if name == 'snapshot' and value == '-':
                    inputs[name] = json.load(sys.stdin)
                else:
                    inputs[name] = json.loads(request_input.project_path(value, args.project_id, {'artifacts', 'baselines'}).read_text()) if value else None
            common = (inputs['request'], inputs['snapshot'], inputs['dff-evidence'], args.environment)
            if args.staged_create_preview or args.base_readback or args.approved_preview_sha256:
                result = self.plan_staged_dff(*common, inputs['staged-create-preview'], inputs['base-readback'],
                                         approved_preview_sha256=args.approved_preview_sha256, target_origin=args.target_origin)
            else:
                result = self.plan(*common, target_origin=args.target_origin)
            request_input.require(args.snapshot == '-' or all(op['method'] != 'PATCH' for op in result['rest_operations']),
                                  'PATCH planning requires the live lookup snapshot on standard input (--snapshot -)')
            print(json.dumps(result, indent=2))
            return 0
        except (ValueError, OSError, KeyError, TypeError) as exc:
            print('input_validation: ' + str(exc), file=sys.stderr)
            return 2
