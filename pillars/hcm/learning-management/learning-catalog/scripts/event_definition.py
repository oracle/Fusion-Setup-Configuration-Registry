"""Shared Event business definitions; no update workflow dependencies."""
from copy import deepcopy

DEFINITION = ('learningItemNumber', 'learningItemTitle', 'learningItemType',
              'learningItemStatus', 'learningItemVisibility', 'learningItemCatalogProfileNumber',
              'eventCapacityEnabled', 'eventCapacityMinimum', 'eventCapacityMaximum',
              'eventWaitlistEnabled', 'eventWaitlistMaximum', 'eventWaitlistMaximumEnabled',
              'eventClassroomNumber', 'eventTrainingSupplierNumber', 'eventWaitlistRule',
              'eventWaitlistCutoffDays', 'eventWaitlistSeatAcceptanceEnabled')
ACTIVITY = ('title', 'activityType', 'startDate', 'endDate', 'timezone', 'classrooms', 'instructors')
from event_activity_policies import FIELDS as ACTIVITY_POLICY_FIELDS
ACTIVITY += tuple(sorted(ACTIVITY_POLICY_FIELDS))
# Preserve delivery state in existing-item proposals; provider mutation gates still apply.
ACTIVITY += ('onlineMeetingType', 'virtualClassroomURL', 'providerType', 'providerInstructorAccountId')


def require(ok, message):
    if not ok:
        raise ValueError('EVT-UPDATE: ' + message)


def definition(parent, activities, delta=None):
    value = {k: str(parent[k]) for k in DEFINITION if parent.get(k) is not None}
    value.update(delta or {})
    value['activities'] = [{k: str(row[k]) for k in ACTIVITY if row.get(k) is not None}
                           for row in activities]
    return value
