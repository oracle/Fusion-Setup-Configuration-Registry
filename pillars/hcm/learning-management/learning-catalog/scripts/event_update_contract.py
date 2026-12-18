"""Events scalar update intent contract, independent of readers and execution."""
from copy import deepcopy
from event_update_fields import FIELDS as EXTRA_FIELDS

TEXT = frozenset({'learningItemTitle', 'learningItemDescription',
                  'learningItemLongDescription', 'learningItemShortDescription',
                  'learningItemObjective', 'learningItemIdealLearner'})
FLAGS = frozenset({'eventCapacityEnabled', 'eventWaitlistEnabled',
                   'eventWaitlistMaximumEnabled', 'eventWaitlistSeatAcceptanceEnabled'})
NUMBERS = frozenset({'eventCapacityMinimum', 'eventCapacityMaximum',
                     'eventWaitlistMaximum', 'eventWaitlistCutoffDays'})
DATES = frozenset({'learningItemPublishStartDate', 'learningItemPublishEndDate',
                   'learningItemEnrollmentStartDate', 'learningItemEnrollmentEndDate',
                   'learningItemFeatureStartDate', 'learningItemFeatureEndDate'})
FIELDS = TEXT | FLAGS | NUMBERS | DATES | EXTRA_FIELDS | {'eventWaitlistRule', 'learningItemEnrollCondition'}
from event_definition import require


def changes(request):
    inputs = request.get('inputs', {})
    delta = inputs.get('changes')
    require(not inputs.get('clear_fields'),
            'Explicit clearing needs a verified Data Loader null transport; blank cells mean omission')
    require(not inputs.get('activity_changes'),
            'Activity mutations require independent child access, mapping and impact qualification')
    require(isinstance(delta, dict) and delta and set(delta) <= FIELDS,
            'Supply supported parent fields; references, delivery, audience and lifecycle need their owner contracts')
    for name, value in delta.items():
        require(isinstance(value, str) and value.strip() and not any(c in value for c in '|\r\n\x00'),
                'Use explicit nonblank scalar values; clearing is not an empty cell: ' + name)
        require(value not in ('#NULL', '#N/A'), 'Unqualified null sentinel: ' + name)
        if name in FLAGS:
            require(value in ('Y', 'N'), 'Expected Y or N: ' + name)
        if name in NUMBERS:
            require(value.isascii() and value.isdecimal(), 'Expected a nonnegative integer: ' + name)
    return deepcopy(delta)
