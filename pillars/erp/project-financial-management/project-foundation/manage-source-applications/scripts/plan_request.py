#!/usr/bin/env python3
"""Offline Source Applications route/intent planner. Never authenticates or writes Fusion.

The host supplies genuine current reads and deployed DFF describes. Output is a
proposal, never execution approval or evidence that a server mutation succeeded.
"""
import argparse
import datetime as dt
import json
import sys
from urllib.parse import unquote, urlsplit

import prepare_fsm_input as fsm

COLLECTION = '/fscmRestApi/resources/11.13.18.05/standardLookups/PJF_PM_PRODUCT_CODE/child/lookupCodes'
IDENTITIES = {'LookupType', 'LookupCode', 'ViewApplicationId', 'SetId'}


def bound(document, environment):
    fsm.require(isinstance(document, dict), 'Required target-bound evidence missing')
    fsm.require(document.get('environment') == environment, 'Evidence target mismatch')
    captured = dt.datetime.fromisoformat(document['captured_at'].replace('Z', '+00:00'))
    fsm.require(captured.tzinfo is not None and captured <= dt.datetime.now(dt.timezone.utc), 'Invalid evidence capture time')


def route(request):
    fsm.require(isinstance(request, dict) and set(request) <= fsm.REQUEST_FIELDS, 'Unsupported request properties')
    fsm.require(request.get('operation') in ('create', 'validate', 'update_dff'), 'Unsupported operation')
    rows = request.get('records')
    fsm.require(isinstance(rows, list) and bool(rows) and all(isinstance(r, dict) for r in rows), 'Nonempty records required')
    has_dff = any('dff' in row for row in rows)
    for row in rows:
        fsm.require(set(row) <= {'LookupCode', *fsm.FIELDS, 'dff'}, 'Unknown fields: resolve DFF intent before choosing a route')
        if 'dff' in row:
            fsm.require(isinstance(row['dff'], dict) and bool(row['dff']), 'Resolve requested DFF fields; empty/null dff is not FSM input')
    fsm.require(request['operation'] != 'update_dff' or all('dff' in r for r in rows), 'update_dff requires DFF values on every row')
    return 'FSM' if not has_dff else 'REST' if len(rows) == 1 else 'FSM_THEN_REST'


def dff_item(row):
    collection = row.get('lookupsDFF')
    fsm.require(isinstance(collection, dict) and collection.get('hasMore') is False and len(collection.get('items', [])) == 1, 'Exactly one fully read DFF item required')
    return collection['items'][0]


def self_link(item, code):
    links = item.get('@context', {}).get('links', item.get('links', []))
    matches = [x['href'] for x in links if x.get('rel') == 'self']
    fsm.require(len(matches) == 1, 'Exact returned DFF self link required')
    parsed = urlsplit(matches[0])
    prefix = COLLECTION + '/' + code + '/child/lookupsDFF/'
    fsm.require(parsed.scheme == 'https' and parsed.hostname and unquote(parsed.path).startswith(prefix) and not parsed.query and not parsed.fragment, 'Unexpected DFF self link')
    return matches[0]  # The owning core client separately enforces the configured origin.


def validate_dff(values, current, evidence):
    context = values.get('__FLEX_Context', current.get('__FLEX_Context'))
    fsm.require(current.get('__FLEX_Context') in (None, context), 'Switching an existing nonblank context requires a separate preservation contract')
    if context is not None:
        options = evidence['contexts']
        fsm.require(options.get('hasMore') is False, 'Incomplete context options')
        matches = [x for x in options['items'] if x.get('ContextCode') == context]
        fsm.require(len(matches) == 1 and matches[0].get('EnabledFlag') == 'Y' and matches[0].get('DescriptiveFlexfieldCode') == 'FND_LOOKUP_VALUES_B', 'Unknown, ambiguous or disabled context')
    schema = evidence['base'] if context is None else evidence['by_context'].get(context)
    fsm.require(isinstance(schema, dict), 'Deployed context describe required')
    attributes = schema['attributes']
    names = [a['name'] for a in attributes]
    fsm.require(len(names) == len(set(names)), 'Ambiguous DFF metadata')
    attrs = {a['name']: a for a in attributes}
    if context is not None:
        fsm.require(attrs.get('__FLEX_Context', {}).get('defaultValue') == context, 'Context describe does not match selected context')
    for key, value in values.items():
        attr = attrs.get(key)
        fsm.require(attr is not None and key not in IDENTITIES and key != '__FLEX_Context_DisplayValue', 'Unknown or protected DFF field: ' + key)
        props = attr.get('properties', {})
        fsm.require(attr.get('updatable') is True and (key == '__FLEX_Context' or props.get('FND_ACFF_SegmentName')), 'DFF field is not a writable segment: ' + key)
        fsm.require(attr.get('type') == 'string' and isinstance(value, str) and bool(value.strip()) and not any(ord(c) < 32 for c in value), 'Only nonblank text DFF values are supported; no clears: ' + key)
        limits = [int(v) for v in (attr.get('maxLength'), props.get('FND_ACFF_MaximumLength')) if v is not None]
        fsm.require(bool(limits) and len(value) <= min(limits), 'DFF value exceeds deployed length: ' + key)
        if key != '__FLEX_Context':
            fsm.require(str(props.get('FND_ACFF_ValueSetInfo', '')).endswith('#FORMAT_ONLY'), 'DFF value-set validation is not supported for this field: ' + key)
            fsm.require(context is not None or props.get('FND_ACFF_IsGlobal') == 'true', 'Context-specific segment requires a resolved context')
    changing_context = '__FLEX_Context' in values and context != current.get('__FLEX_Context')
    for key, attr in attrs.items():
        if key in IDENTITIES or key == '__FLEX_Context_DisplayValue' or not attr.get('mandatory'):
            continue
        existing = current.get(key) if not changing_context or attr.get('properties', {}).get('FND_ACFF_IsGlobal') == 'true' else None
        fsm.require(values.get(key, existing) not in (None, ''), 'Required deployed DFF field missing: ' + key)
    return dict(values)


def plan(request, snapshot, evidence, environment):
    selected = route(request)
    if selected == 'FSM':
        fsm.normalize(request)
        return {'route': selected, 'status': 'ROUTED_TO_FSM', 'mutation_allowed': False, 'fsm_request': request, 'rest_operations': []}
    bound(snapshot, environment)
    bound(evidence, environment)
    fsm.require(snapshot.get('hasMore') is False and isinstance(snapshot.get('items'), list), 'Complete business snapshot required')
    parent = snapshot['parent']
    fsm.require(parent.get('LookupType') == fsm.LOOKUP and parent.get('CustomizationLevel') == 'E', 'Existing extensible parent required')
    current = {r['LookupCode']: r for r in snapshot['items']}
    fsm.require(len(current) == len(snapshot['items']), 'Ambiguous current codes')
    update = request['operation'] == 'update_dff'
    stripped = [{k: v for k, v in r.items() if k != 'dff'} for r in request['records']]
    validation = []
    for row in stripped:
        check = dict(row)
        if update:
            fsm.require(row.get('LookupCode') in current, 'update_dff cannot create a code')
            check.setdefault('Meaning', current[row['LookupCode']]['Meaning'])
        validation.append(check)
    normal = fsm.normalize(dict(request, operation='create', records=validation), default_enabled=False)
    new_rows, operations, outcomes, pending_dff = [], [], [], []
    for raw, base, normalized in zip(request['records'], stripped, normal):
        code = normalized['LookupCode']
        previous = current.get(code)
        fsm.require(not any(x['Meaning'] == normalized['Meaning'] and x['LookupCode'] != code for x in current.values()), 'Meaning belongs to another code')
        if previous:
            assertions = base if update else normalized
            fsm.require(all(k in previous and fsm.observed_value(k, previous[k]) == v for k, v in assertions.items()), 'Existing standard fields conflict; no standard update permitted')
            saved = dff_item(previous)
        else:
            saved = {}
        desired = validate_dff(raw.get('dff', {}), saved, evidence) if 'dff' in raw or not previous else {}
        delta = {k: v for k, v in desired.items() if saved.get(k) != v}
        fsm.require(not delta or not any(c.isspace() for c in code),
                    'DFF/context writes for lookup codes containing spaces are unsupported by this skill. '
                    'For a new code, ask the user to provide an underscore-separated replacement before any creation. '
                    'For an existing code, stop without renaming it or changing its base fields. '
                    'Keeping spaces does not override this limitation; do not discard DFF intent or partially create the batch.')
        if previous and delta:
            fsm.require(update, 'Existing DFF conflicts with create; explicitly request update_dff')
            operations.append({'LookupCode': code, 'phase': 'DFF_UPDATE', 'method': 'PATCH', 'endpoint': self_link(saved, code), 'body': delta})
        elif not previous:
            normalized.setdefault('EnabledFlag', 'Y')
            new_rows.append(base)
            if selected == 'REST':
                operations.append({'LookupCode': code, 'phase': 'BASE_CREATE', 'method': 'POST', 'endpoint': COLLECTION, 'body': dict(normalized)})
            if desired:
                pending_dff.append({'LookupCode': code, 'desired_dff': desired})
        outcomes.append({'LookupCode': code, 'base': 'EXISTING_UNCHANGED' if previous else 'PROPOSED_CREATE', 'dff': 'PENDING_BASE_VERIFICATION' if not previous and desired else 'PROPOSED_UPDATE' if delta else 'UNCHANGED'})
    return {'route': selected, 'status': 'VALIDATED_FOR_PREVIEW' if new_rows or operations else 'ALREADY_CONFIGURED', 'operation': request['operation'], 'mutation_allowed': False,
            'fsm_request': fsm.subset_request(request, new_rows) if selected == 'FSM_THEN_REST' and new_rows else None,
            'rest_operations': operations, 'pending_dff_after_verified_base': pending_dff,
            'pending_dff_after_verified_fsm': pending_dff if selected == 'FSM_THEN_REST' else [], 'outcomes': outcomes,
            'next_action': 'For validate, stop. Otherwise approve only the selected phase. Save and independently verify each new base before refreshing metadata/state and planning explicit update_dff; pending DFF is not a PATCH or execution approval.'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('request', 'environment', 'project-id'):
        parser.add_argument('--' + name, required=True)
    for name in ('snapshot', 'dff-evidence'):
        parser.add_argument('--' + name)
    parser.add_argument('--dry-run', action='store_true', help='Print proposal only; this planner always writes no files and never executes')
    args = parser.parse_args()
    try:
        inputs = {}
        for name in ('request', 'snapshot', 'dff-evidence'):
            value = getattr(args, name.replace('-', '_'))
            inputs[name] = json.loads(fsm.project_path(value, args.project_id, {'artifacts', 'baselines'}).read_text()) if value else None
        print(json.dumps(plan(inputs['request'], inputs['snapshot'], inputs['dff-evidence'], args.environment), indent=2))
        return 0
    except (ValueError, OSError, KeyError, TypeError) as exc:
        print('input_validation: ' + str(exc), file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
