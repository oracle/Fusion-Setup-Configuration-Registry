"""Current configured joining rules plus capacity/waitlist semantic checks."""
from event_live_values import policy_choices

def integer(event,name,minimum=0):
    value=event.get(name)
    if isinstance(value,bool) or not isinstance(value,str) or not value.isascii() or not value.isdecimal() or int(value)<minimum:
        raise ValueError('EVT-POLICY: invalid whole-number '+name)
    return int(value)

def validate(event, reads=None):
    for key in ('eventCapacityEnabled','eventWaitlistEnabled','eventWaitlistMaximumEnabled','eventWaitlistSeatAcceptanceEnabled'):
        if key in event and event[key] not in ('Y','N'):
            raise ValueError('EVT-POLICY: explicit Y/N required for '+key)
    if event.get('eventCapacityEnabled')=='Y':
        maximum=integer(event,'eventCapacityMaximum',1)
        minimum=integer(event,'eventCapacityMinimum') if 'eventCapacityMinimum' in event else 0
        if minimum>maximum: raise ValueError('EVT-POLICY: minimum capacity exceeds maximum')
    elif any(k in event and event[k] not in ('0',) for k in ('eventCapacityMinimum','eventCapacityMaximum')):
        raise ValueError('EVT-POLICY: inactive capacity limits must be explicitly removed or zero')
    enabled=event.get('eventWaitlistEnabled')=='Y'
    limit=event.get('eventWaitlistMaximumEnabled')=='Y'
    if limit and not enabled: raise ValueError('EVT-POLICY: waitlist limit requires waitlisting')
    if limit: integer(event,'eventWaitlistMaximum')
    elif 'eventWaitlistMaximum' in event and integer(event,'eventWaitlistMaximum')!=0:
        raise ValueError('EVT-POLICY: inactive waitlist maximum must be removed or zero')
    for key in ('eventWaitlistCutoffDays',):
        if key in event:
            cutoff=integer(event,key)
            if not enabled and cutoff!=0: raise ValueError('EVT-POLICY: positive waitlist cutoff requires waitlisting')
    if event.get('eventWaitlistSeatAcceptanceEnabled')=='Y' and not enabled:
        raise ValueError('EVT-POLICY: seat acceptance requires waitlisting')
    rule=event.get('eventWaitlistRule')
    if rule:
        if not enabled: raise ValueError('EVT-POLICY: joining rule requires waitlisting')
        if reads is None: raise ValueError('EVT-POLICY: current joining-rule owner lookup required')
        rows=policy_choices(reads,'ORA_WLF_EVENT_WAITLIST_RULE')
        if len([r for r in rows if r['LookupCode']==rule])!=1:
            raise ValueError('EVT-POLICY: joining rule is not currently enabled/effective')
    return {'status':'verified','joining_rule':rule,'capacity_enabled':event.get('eventCapacityEnabled'),
            'waitlist_enabled':event.get('eventWaitlistEnabled'),'live_learner_effects':'not_verified'}
