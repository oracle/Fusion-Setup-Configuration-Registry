"""Read-only qualification collection under the existing Events workflow.

Owner callbacks are trusted in-process validators, never JSON input. They must
verify their source/receipt/captured-file semantics independently. Reports are
durable diagnostics; opaque observations must be recollected for a new adapter.
"""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import validate_envelope, fingerprint
from event_owner_reads import ROOT, read_event
from event_operation_qualification import target, observe, assess, OPERATIONS


def collect(request, envelope, reads, schema, describe, *, registration=None,
            overrides=None, ui_source=None, callbacks=None, now=None):
    now = now or datetime.now(timezone.utc)
    identity = envelope.get('identity', {})
    if (not validate_envelope(request, envelope, now)
            or identity.get('source') != 'verified_oauth_subject'
            or identity.get('userName') != request.get('principal')
            or any(request.get(k) != getattr(reads, k) for k in ('environment', 'host', 'runbook_ref'))):
        raise ValueError('EVT-QUALIFY: fresh verified identity, target and Run Book binding required')
    parent, activities = read_event(reads, request['object_key'])
    if not parent.get('learningItemId'):
        raise ValueError('EVT-QUALIFY: saved Event ID is required')
    expanded = reads.get(ROOT + '/' + request['object_key'], {'expand': 'userActionHints,metrics'})
    if (expanded.get('learningItemNumber') != parent.get('learningItemNumber')
            or str(expanded.get('learningItemId')) != str(parent.get('learningItemId'))
            or any(expanded.get(k) != parent.get(k) for k in ('learningItemStatus', 'learningItemTitle',
                'learningItemType', 'learningItemVisibility', 'learningItemCatalogProfileNumber'))):
        raise ValueError('EVT-QUALIFY: saved Event identity/status changed during observation')
    hints, metrics = expanded.get('userActionHints', {}), expanded.get('metrics', {})
    for name, value in (('hints', hints), ('metrics', metrics)):
        if (not isinstance(value, dict) or value.get('hasMore') is not False
                or not isinstance(value.get('items'), list) or len(value['items']) != 1):
            raise ValueError('EVT-QUALIFY: one complete current ' + name + ' observation required')
    hint = hints['items'][0]
    metric = metrics['items'][0]
    if str(metric.get('learningItemId')) != str(parent.get('learningItemId')):
        raise ValueError('EVT-QUALIFY: metrics belong to another Event')
    def clean(row):
        return {k: v for k, v in row.items() if k not in ('links', '@context', 'metrics', 'userActionHints')}
    scope = {'changes': deepcopy(request.get('inputs', {}).get('changes', {})),
             'state': parent.get('learningItemStatus'), 'visibility': parent.get('learningItemVisibility'),
             'delivery': parent.get('learningItemType'),
             'event_id': parent.get('learningItemId'),
             'activities': [{'number': a.get('activityNumber'), 'id': a.get('activityId')} for a in activities],
             'saved_graph_fingerprint': fingerprint({'parent': clean(parent),
                 'activities': sorted([clean(a) for a in activities], key=lambda a: str(a.get('activityNumber')))})}
    context = target(request, schema, describe, scope=scope, registration=registration,
                     overrides=overrides, ui_source=ui_source)
    observations = []
    root_keys = {a.get('AttributeName'): a for a in schema.attributes.get('learningEvents', [])}
    child_keys = {a.get('AttributeName'): a for a in schema.attributes.get('activities', [])}
    root_valid = (root_keys.get('learningItemNumber', {}).get('AttributeType') == 'ORA_SURROGATE_KEY'
                  and root_keys['learningItemNumber'].get('AttributeMapKeyReferenceType') == 'LOCAL')
    child_valid = (child_keys.get('activityNumber', {}).get('AttributeType') == 'ORA_SURROGATE_KEY'
                   and child_keys['activityNumber'].get('AttributeMapKeyReferenceType') == 'LOCAL'
                   and child_keys.get('learningItemNumber', {}).get('AttributeType') == 'ORA_PARENT_SURROGATE_KEY'
                   and child_keys['learningItemNumber'].get('AttributeMapKeyReferenceType') == 'PARENT')
    identities_valid = (bool(activities) and all(a.get('activityNumber') and a.get('activityId') for a in activities)
                        and len({a['activityNumber'] for a in activities}) == len(activities)
                        and len({str(a['activityId']) for a in activities}) == len(activities))
    for operation in ('parent_patch', 'parent_upsert', 'activity_patch', 'nested_activity_upsert', 'activity_remove'):
        valid = root_valid and (operation in ('parent_patch', 'parent_upsert') or child_valid and identities_valid)
        if valid:
            observations.append(observe(operation, 'keys', context, lambda: {
                'outcome': 'passed', 'evidence_ref': 'Current Data Loader attribute mappings and owner-scoped saved activity read',
                'checks': {'root_identity_local': True, 'operation_identity_and_parent_correlation': True}}, now=now))
    callbacks = callbacks or {}
    permitted = {'transport', 'capture', 'adapter', 'eligibility', 'impact', 'acceptance',
                 'readback', 'null', 'cleanup', 'fixture'}
    for operation, owners in callbacks.items():
        if operation not in OPERATIONS and not operation.startswith('clear:'):
            raise ValueError('EVT-QUALIFY: unknown owner operation')
        for kind, callback in owners.items():
            if kind not in permitted or not callable(callback):
                raise ValueError('EVT-QUALIFY: owner callbacks must be live validators, never saved flags')
            observations.append(observe(operation, kind, context,
                lambda cb=callback, op=operation: cb(op, deepcopy(context)), now=now))
    reports = {op: assess(op, context, observations, now=now) for op in sorted(OPERATIONS)}
    snapshot = {'source': 'event_qualification_collect.collect', 'checked_at': now.isoformat(),
                'context': context, 'scope': scope, 'reports': reports,
                'action_hints': hint.get('canManageLearningItem'),
                'metrics': {k: metric.get(k) for k in ('bookedSeatsCount', 'waitlistedLearners',
                            'currentCountEnrollments', 'futureCountEnrollments')},
                'transport_override_evidence': 'Not established' if overrides is None else 'Retained for owner validation',
                'ui_source_verified': bool(ui_source and ui_source.get('deployment_verified') is True),
                'write_authorized': False,
                'limitations': ['Zero enrollment counts and CAN_EDIT do not qualify state/impact semantics',
                                'Missing columns alone do not prove a transport is unsupported']}
    return {'context': context, 'observations': tuple(observations), 'snapshot': snapshot}
