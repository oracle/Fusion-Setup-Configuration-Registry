"""Current activity policy semantics; no writes, inferred outcomes or defaults."""
from datetime import datetime
from community_create_resolver import resource, attributes, VERSION
from event_policy_mappings import MAPPINGS, qualify, map_values
from event_live_values import policy_choices

FIELDS=frozenset(row[1] for row in MAPPINGS['Activities'])


def semantics(event,activity):
    # previously observed target 213051 rejected these automatic online-attendance settings on
    # in-person-only activities. Describe identifies the threshold/outcomes as
    # online meeting controls; completionRule=ORA_ATTENDANCE alone is manual.
    online_controls={'minimumAttendance','minimumAttendanceUOM',
                     'learnerNotAttendStatus','learnerNoMinimumAttendanceStatus'}
    if (activity.get('enableAttendanceProcessing')=='Y'
            or any(activity.get(k) is not None for k in online_controls)):
        if activity.get('onlineMeetingType')!='ORA_INSTRUCTOR_ACCOUNT':
            raise ValueError('EVT-ACTIVITY-POLICY: Automatic attendance processing, thresholds and online nonattendance outcomes require an instructor provider account meeting (ORA_INSTRUCTOR_ACCOUNT). Preserve the supplied values; correct the delivery/provider details or explicitly remove these optional controls. Do not substitute an online meeting automatically.')
    threshold=activity.get('minimumAttendance')
    unit=activity.get('minimumAttendanceUOM')
    if (threshold is None)!=(unit is None):
        raise ValueError('EVT-ACTIVITY-POLICY: attendance threshold and unit are required together')
    if threshold is not None:
        if not isinstance(threshold,str) or not threshold.isascii() or not threshold.isdecimal():
            raise ValueError('EVT-ACTIVITY-POLICY: attendance threshold requires a nonnegative whole number')
        value=int(threshold)
        if unit=='ORA_PERCENTAGE':
            if value>100:raise ValueError('EVT-ACTIVITY-POLICY: attendance percentage cannot exceed 100')
        elif unit=='ORA_MINUTES':
            start=datetime.fromisoformat(activity['startDate'].replace('Z','+00:00'))
            end=datetime.fromisoformat(activity['endDate'].replace('Z','+00:00'))
            if not start.tzinfo or not end.tzinfo or (end-start).total_seconds()<=0:
                raise ValueError('EVT-ACTIVITY-POLICY: positive offset-aware scheduled duration required')
            if value*60>(end-start).total_seconds():
                raise ValueError('EVT-ACTIVITY-POLICY: required attendance exceeds scheduled duration')
        else:
            raise ValueError('EVT-ACTIVITY-POLICY: attendance unit needs a reviewed semantic validator')
    if activity.get('enableBreakoutRooms')=='Y' and (
            activity.get('onlineMeetingType')!='ORA_INSTRUCTOR_ACCOUNT'
            or activity.get('providerType')!='ORA_MSTEAMS'):
        raise ValueError('EVT-ACTIVITY-POLICY: breakout rooms require a qualified Microsoft Teams instructor account and advanced meeting profile')


def collect(event,reads):
    selected=[a for a in event['activities'] if FIELDS & a.keys()]
    if not selected:return []
    for activity in selected:semantics(event,activity)
    schema,_=reads.loader()
    node=resource(reads.get(f'/hcmRestApi/resources/{VERSION}/learningEvents/describe'),'learningEvents')['children']['activities']
    metadata=attributes(node)
    choices={}
    def current(lookup):
        if lookup not in choices:choices[lookup]=policy_choices(reads,lookup)
        return choices[lookup]
    labels={label for label,attr,*_ in MAPPINGS['Activities'] if any(attr in a for a in selected)}
    qualified=qualify('Activities',schema.sections_by_discriminator['activities'].attribute_names,metadata,current,labels=labels)
    observations=[]
    for activity in selected:
        supplied={label:activity[attr] for label,attr,*_ in MAPPINGS['Activities'] if attr in activity}
        wire=map_values('Activities',supplied,qualified)
        if wire!={k:v for k,v in activity.items() if k in FIELDS}:
            raise ValueError('EVT-ACTIVITY-POLICY: policy values changed during normalization; correct before capture')
        for name,value in wire.items():
            maximum=metadata[name].get('maxLength')
            if maximum is not None and len(value)>int(maximum):
                raise ValueError('EVT-ACTIVITY-POLICY: value exceeds current field length: '+name)
        observations.append({'activity_title':activity['title'],'values':wire,'status':'verified',
                             'learner_outcomes':'configured values validated; actual outcomes require learner tests'})
    return observations
