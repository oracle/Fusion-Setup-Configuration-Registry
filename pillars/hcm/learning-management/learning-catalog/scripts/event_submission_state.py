"""Pre-submit owner dispatch; checks existing approval evidence without renewing it."""
from catalog_access import validate_envelope

def revalidate(reads, request, evidence, *, now=None):
    if not validate_envelope(request,evidence,now):
        raise ValueError('EVT-SESSION: expired owner validation; refresh the preview')
    if request.get('phase')=='audience':
        from event_audience_session import revalidate as check
        return check(reads,request,evidence,now=now)
    if request.get('operation') not in ('update','activate'):
        raise ValueError('EVT-SESSION: unsupported existing-event state check')
    provider_fact = None
    if request.get('operation')=='activate':
        from event_activation import revalidate as check
        snapshot=evidence['foundations']['event_activation_snapshot']
        current = check(reads,request,evidence,snapshot,now=now)
        provider_fact = current.get('event_provider') if isinstance(current, dict) else None
    else:
        if request.get('phase')=='activities':
            from event_activity_update import revalidate as check
        else:
            from event_update import revalidate as check
        snapshot=evidence['foundations']['event_update_snapshot']
        check(reads,request,snapshot,now=now)
    from event_schedule_contract import collect
    collect(request,evidence,reads,snapshot=snapshot,now=now,provider_fact=provider_fact)
