"""Draft Event classroom readiness through documented shared GET routes."""
import re
from event_activity_contract import graph
from community_create_resolver import VERSION, resolve_lookup
from event_live_values import enabled_code

ROOT = f"/hcmRestApi/resources/{VERSION}/learningClassrooms"


def persisted_classroom_parameters(activity, persisted):
    """Identity-only finder reads the unchanged persisted schedule and excludes itself.

    Explicit schedule parameters take precedence over identity in Fusion's
    finder; combining them leaves the exclusion unset. Never use this route
    to validate a proposed reschedule or a different timezone.
    """
    from event_resources import availability_parameters
    availability_parameters(activity)
    if (not persisted.get('activityId') or not persisted.get('activityNumber')
            or any(activity.get(key) != persisted.get(key)
                   for key in ('startDate','endDate','timezone'))):
        raise ValueError('Unchanged persisted activity identity and schedule required for classroom exclusion')
    return {'activityId':str(persisted['activityId']), 'activityNumber':persisted['activityNumber']}

def activity_classroom_parameters(activity, proposed, snapshot):
    """Exclude only an exact unchanged booking from the captured child baseline."""
    from event_resources import availability_parameters
    params = availability_parameters(activity)
    if not proposed.get('activityId') or not proposed.get('activityNumber'):
        return params  # Added activities have no persisted booking to exclude.
    baseline = [row for row in snapshot.get('baseline_activities', [])
                if str(row.get('activityId')) == str(proposed['activityId'])
                and row.get('activityNumber') == proposed['activityNumber']]
    if len(baseline) != 1:
        raise ValueError('Exact original activity identity required for classroom self-exclusion')
    original = baseline[0]
    if any(activity.get(key) != original.get(key)
           for key in ('startDate', 'endDate', 'timezone', 'classrooms')):
        return params  # Proposed schedules/resources must never use old booking windows.
    return persisted_classroom_parameters(activity, original)


def collect(request, envelope, reads, *, snapshot=None, now=None, provider_fact=None):
    event = graph(request)  # Validates interval, IANA zone, offsets and overlap.
    from event_provider_contract import applies as provider_applies
    provider_managed = provider_applies(request)
    if provider_managed:
        from event_provider_contract import require_execution
        require_execution(request, {'event_provider': provider_fact}, now)
    from event_delivery import plan as delivery_plan
    delivery_plan(event, request.get('delivery_intent'))
    if request.get('operation') == 'activate':
        from event_activation import assess
        if assess(request, snapshot, now)['status'] != 'satisfied':
            raise ValueError('Current activation snapshot required for schedule checks')
    if request.get('operation') == 'update':
        from event_update import assess
        if assess(request, snapshot, now)['status'] != 'satisfied':
            raise ValueError('Current update snapshot required for schedule checks')
    from event_resources import collect as resource_collect, availability_parameters
    from event_capacity_waitlist import validate as policy_validate
    resources = resource_collect(request, reads, snapshot=snapshot, now=now)
    policies = policy_validate(event, reads)
    from event_activity_policies import collect as activity_policy_collect
    activity_policies = activity_policy_collect(event, reads)
    numbers = {a.get("classrooms") for a in event["activities"] if a.get("classrooms")}
    if event.get("eventClassroomNumber"):
        numbers.add(event["eventClassroomNumber"])
    if any(not re.fullmatch(r"[A-Za-z0-9]+", n) for n in numbers):
        raise ValueError("Require exact individual classroom numbers")
    active = enabled_code(reads, 'ORA_WLF_LI_STATUS', 'ORA_ACTIVE') if numbers else None
    observations = []
    for number in sorted(numbers):
        rows = reads.pages(ROOT, {"finder":"findByClassroomNumber;classroomNumber=" + number})
        if len(rows) != 1 or rows[0].get("classroomNumber") != number:
            raise ValueError("Require one exact classroom identity")
        row = rows[0]
        if row.get("classroomStatus") != active:
            raise ValueError("Classroom is not active")
        # Exact identity finder does not compute booking availability. Query
        # each requested window through the documented schedule finder.
        windows = [a for a in event["activities"] if a.get("classrooms") == number or
                   (not a.get("classrooms") and event.get("eventClassroomNumber") == number)]
        if not windows:
            raise ValueError("Classroom must be bound to an activity schedule")
        for activity in windows:
            params = availability_parameters(activity)
            if request.get('operation') in ('activate', 'update'):
                # Exclude the persisted activity itself from its conflict search.
                matches = [row for row in snapshot['activities']
                           if row.get('title') == activity['title']
                           and row.get('startDate') == activity['startDate']
                           and row.get('endDate') == activity['endDate']
                           and row.get('timezone') == activity['timezone']]
                if len(matches) != 1:
                    raise ValueError('One persisted activity identity is required for availability')
                if matches[0].get('activityId') and matches[0].get('activityNumber'):
                    if request.get('phase') == 'activities':
                        params = activity_classroom_parameters(activity, matches[0], snapshot)
                    else:
                        params = persisted_classroom_parameters(activity, matches[0])
                    if 'activityId' in params:
                        from community_create_resolver import resource
                        from event_resources import finders
                        if not set(params) <= finders(resource(reads.get(ROOT+'/describe'),'learningClassrooms')).get('findByWord',set()):
                            raise ValueError('Current classroom finder lacks persisted-activity identity parameters')
                elif request.get('phase')!='activities':
                    raise ValueError('One persisted activity identity is required for availability')
            finder = "findByWord;" + ",".join(k+"="+v for k,v in params.items())
            scheduled = [item for item in reads.pages(ROOT, {"finder":finder, "fields":"classroomNumber,classroomId,classroomAvailability,classroomCapacity,classroomStatus"})
                         if item.get("classroomNumber") == number]
            if len(scheduled) != 1:
                raise ValueError("Classroom missing or ambiguous in schedule-aware results")
            scheduled_row = scheduled[0]
            if scheduled_row.get('classroomStatus') != active:
                raise ValueError('Classroom is not active for this activity window')
            if event.get('eventCapacityEnabled') == 'Y':
                if int(scheduled_row.get('classroomCapacity', 0)) < int(event['eventCapacityMaximum']):
                    raise ValueError('Scheduled classroom capacity is below attendance')
            observed = scheduled_row.get("classroomAvailability")
            if observed != "ORA_BOOKING_AVAILABLE":
                raise ValueError("Classroom schedule is unavailable or indeterminate")
            observations.append({"classroomNumber":number,"schedule":params,"classroomAvailability":observed})
        availability = observed
        accepted = availability == "ORA_BOOKING_AVAILABLE"
        if not accepted:
            raise ValueError("Classroom availability is unavailable or not accepted")
        if event.get("eventCapacityEnabled") == "Y":
            try:
                demand = int(event["eventCapacityMaximum"])
                capacity = int(row["classroomCapacity"])
            except (KeyError, ValueError, TypeError):
                raise ValueError("Capacity requires numeric event demand and classroom capacity")
            if demand < 1 or capacity < demand:
                raise ValueError("Classroom capacity is below requested attendance")
        observations.append({k:row.get(k) for k in ("classroomNumber", "classroomStatus", "classroomCapacity", "classroomAvailability")})
    return {**{k:envelope[k] for k in ("binding", "checked_at", "expires_at")},
            "provider":"learning-catalog.manage-events", "source":"event_schedule_contract.collect",
            "classrooms":observations, "resources":resources, "capacity_waitlist":policies,
            "activity_policies":activity_policies,
            "availability_basis":"Status-only activation preserves verified saved instructor assignments without revalidating booking availability; instructor identity/status still checked. Other instructor windows require Available. Classroom availability remains independently required; not a reservation",
            "checks":[{"name":name, "result":"pass", "evidence_ref":"event_schedule_contract.collect"}
                      for name in ("exact_resources", "capacity", "availability", "timezone")]}
