"""Pure LAP-02 default resolution; inputs are already authorized observations.

No lookup, payload serialization, or approval occurs here. Only current defaults
bound to the selected item/type/target/principal may be supplied by the host.
Never persist the returned business values when they include protected data.
"""
from copy import deepcopy
from datetime import date
from collections.abc import Mapping
from profile_item_defaults import RENEWAL, VALIDITY
import profile_values as numeric

IDENTITY_FIELDS = frozenset({'assignmentProfileTitle', 'assignmentProfileNumber',
    'learningItemId', 'learningItemNumber', 'learningItemType', 'assignmentSubType',
    'attributionId', 'attributionType', 'assignmentProfileId', 'processId',
    'createdBy', 'creationDate', 'lastProcessedDate', 'lastModifiedDate', 'assignedOnDate'})
RESOLVED_IDENTITY_FIELDS = frozenset({'learningItemId','learningItemNumber','learningItemType',
                                     'assignmentSubType','attributionId','attributionType'})
DUE_FIELDS = frozenset({'assignmentDueDateType', 'assignmentDueDate', 'assignmentDueIn',
    'assignmentDueInUnits', 'ongoingDueDateType', 'ongoingAssignmentDueDate',
    'ongoingDueIn', 'ongoingDueInUnits'})
CONTINUOUS_FIELDS = frozenset({'withdrawOnProcessing', 'assignmentProfileEndDate',
    'ongoingDueDateType', 'ongoingAssignmentDueDate', 'ongoingDueIn', 'ongoingDueInUnits',
    'processingFrequency', 'runAsPersonId', 'minimumDaysToComplete'})


def resolve_defaults(user, *, resolved=None, learning=None, tenant=None, delivered=None, product_date):
    """Return independent values, origins and conflicts without altering input.

    Effective supplied defaults are not recommendations. Null/blank explicit
    values remain user values for validation; false and zero are never missing.
    product_date is a date resolved in the user's product context by the host.
    Native field names must be checked against current Core metadata separately.
    """
    empty_if_none = lambda value: {} if value is None else value
    layers = [('User-provided', user), ('Resolved', empty_if_none(resolved)),
              ('Inherited/defaulted: learning', empty_if_none(learning)),
              ('Inherited/defaulted: tenant', empty_if_none(tenant)),
              ('Inherited/defaulted: delivered', empty_if_none(delivered))]
    if any(not isinstance(values, Mapping) for _, values in layers):
        raise ValueError('Default layers must be field mappings')
    if type(product_date) is not date:
        raise ValueError('Resolve product_date in the product date context')
    # A dependent value from another rule is not a default for the chosen rule.
    # Keep raw explicit input for conflict reporting; discard only inheritance.
    selected_period = next((layer['renewalPeriod'] for _, layer in layers
                            if layer.get('renewalPeriod') not in (None, '')), None)
    selected_expiry = next((layer['validityPeriodExpiryRule'] for _, layer in layers
                            if layer.get('validityPeriodExpiryRule') not in (None, '')), None)
    values, origins, conflicts = {}, {}, []
    for origin, layer in layers:
        for field, value in layer.items():
            if origin != 'User-provided':
                if (field in RENEWAL and field != 'renewalPeriod'
                        and layer.get('renewalPeriod') not in (None, selected_period)):
                    continue
                if (field in VALIDITY and field not in ('validityPeriodBeginRule', 'validityPeriodExpiryRule')
                        and layer.get('validityPeriodExpiryRule') not in (None, selected_expiry)):
                    continue
            if field in values or (origin != 'User-provided' and field in IDENTITY_FIELDS
                    and not (origin == 'Resolved' and field in RESOLVED_IDENTITY_FIELDS)):
                continue
            if origin != 'User-provided' and (value is None or value == ''):
                continue
            values[field] = deepcopy(value)
            origins[field] = origin
    values = numeric.normalize_profile(values)
    if 'assignmentProfileStartDate' not in values:
        values['assignmentProfileStartDate'] = product_date.isoformat()
        origins['assignmentProfileStartDate'] = 'Inherited/defaulted: product date'
    inapplicable = set()
    if values.get('assignmentType') == 'ORA_JOIN_ASSIGNMENT':
        inapplicable.update(DUE_FIELDS)
        inapplicable.update(RENEWAL)
        inapplicable.add('minimumDaysToComplete')
        if values.get('enableRenewals') == 'Y':
            if 'enableRenewals' in user:
                conflicts.append({'code': 'VOLUNTARY_RENEWALS', 'field': 'enableRenewals'})
            else:
                values.pop('enableRenewals', None); origins.pop('enableRenewals', None)
    if values.get('enableRenewals') != 'Y':
        inapplicable.update(RENEWAL)
    else:
        inapplicable.update(set(VALIDITY) - {'validityPeriodBeginRule'})
        if 'retakeRule' not in user:
            values['retakeRule'] = 'ORA_RETAKE_LEARNING'
            origins['retakeRule'] = 'Inherited/defaulted: product applicability'
    if values.get('processingRule') == 'ORA_WLF_ASSGN_PRULE_ONE_TIME':
        inapplicable.update(CONTINUOUS_FIELDS)
    if values.get('ongoingDueDateType') != 'ORA_SPECIFIC_DATE':
        inapplicable.add('minimumDaysToComplete')
    for field in sorted(inapplicable & values.keys()):
        if field in user:
            conflicts.append({'code': 'INAPPLICABLE_USER_VALUE', 'field': field})
        else:
            del values[field]; del origins[field]
    # Selecting specific dates suppresses inherited relative values and vice versa.
    for kind, specific, amount, units in [
        ('assignmentDueDateType','assignmentDueDate','assignmentDueIn','assignmentDueInUnits'),
        ('ongoingDueDateType','ongoingAssignmentDueDate','ongoingDueIn','ongoingDueInUnits')]:
        obsolete = (amount, units) if values.get(kind) == 'ORA_SPECIFIC_DATE' else (specific,) if values.get(kind) == 'ORA_RELATIVE_DATE' else ()
        for field in obsolete:
            if field in values and field not in user:
                del values[field]; del origins[field]
    recommendations=[]
    if (values.get('assignmentType')=='ORA_REQUIRE_ASSIGNMENT'
            and values.get('processingRule')=='ORA_WLF_ASSGN_PRULE_AUTOMATIC'
            and values.get('ongoingDueDateType')=='ORA_SPECIFIC_DATE'
            and 'minimumDaysToComplete' not in values
            and values.get('assignmentDueDateType')=='ORA_RELATIVE_DATE'
            and values.get('assignmentDueInUnits')=='ORA_DAYS'):
        amount=values.get('assignmentDueIn')
        if numeric.whole(amount,9999):
            values['minimumDaysToComplete']=numeric.integer(amount,9999)
            origins['minimumDaysToComplete']='Recommended'
            recommendations.append({'field':'minimumDaysToComplete','value':numeric.integer(amount,9999),
                'basis':'Established initial relative completion window in days',
                'requires_acceptance_in_exact_proposal':True})
    return {'values': values, 'origins': origins, 'conflicts': conflicts,
            'recommendations':recommendations}
