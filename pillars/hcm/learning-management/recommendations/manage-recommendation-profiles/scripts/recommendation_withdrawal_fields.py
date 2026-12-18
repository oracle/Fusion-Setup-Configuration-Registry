"""Local withdrawal field checks against supplied, environment-bound constraints.

This does not qualify a manual reason catalog or authenticate tenant policy.
Missing policy stays unverified; nullable REST metadata alone is not that policy.
"""
import recommendation_contract as C

ABSENT = object()


def comments_intake(reason_code, *, environment, choice=None, comments=ABSENT, constraints=None):
    """Offer optional comments once; an explicit skip omits the field entirely.

    Already supplied text is preserved. This local conversation state does not
    validate reason applicability or confer execution/approval authority.
    """
    C.require(choice in (None, 'leave_blank', 'provide'), 'Unknown comments choice')
    C.require(not (choice == 'leave_blank' and comments is not ABSENT),
              'Choose omission or provide comments, not both')
    required = isinstance(constraints, dict) and constraints.get('commentsRequired') is True
    if comments is ABSENT and choice is None:
        # Validate the policy shape without mistaking an unanswered prompt for
        # a submitted request. Required-policy validation happens on the answer.
        prompt_constraints = dict(constraints) if isinstance(constraints, dict) else constraints
        if required:
            prompt_constraints['commentsRequired'] = False
        check(reason_code, environment=environment, constraints=prompt_constraints)
        return {'status': 'needs_comments_choice', 'executionEnabled': False,
                'question': ('Enter the required withdrawal comments.' if required else
                             'Optional withdrawal comments: enter the exact comment to save, or choose Leave comments blank.'),
                'choices': [] if required else [{'value': 'leave_blank', 'label': 'Leave comments blank'}],
                'commentsRequiredBySuppliedPolicy': required,
                'policyVerified': False}
    C.require(choice != 'provide' or comments is not ABSENT, 'Enter comments or choose Leave comments blank')
    fields = check(reason_code, comments=comments, constraints=constraints, environment=environment)
    return {'status': 'captured', 'executionEnabled': False,
            'commentsChoice': 'leave_blank' if comments is ABSENT else 'provide',
            'fields': {} if comments is ABSENT else {'comments': comments},
            'fieldValidation': fields}


def check(reason_code, *, comments=ABSENT, constraints=None, environment):
    """Validate without changing, defaulting or truncating supplied values.

Optional maximum lengths are character counts from an explicitly supplied
contract. Do not infer character/byte semantics from database precision.
"""
    C.text(reason_code, 'reason code')
    if comments is not ABSENT:
        C.require(isinstance(comments, str) and bool(comments.strip()),
                  'Comments must be nonblank text when supplied')
        C.require('\x00' not in comments, 'Comments contain a null character')
    result = {'status': 'unverified', 'verified': False, 'commentsRequired': None}
    if constraints is None:
        return result
    required = {'environment', 'sourceReference', 'commentsRequired'}
    C.require(isinstance(constraints, dict) and required <= set(constraints)
              and set(constraints) <= required | {'commentsMaxLength', 'reasonCodeMaxLength'},
              'Malformed withdrawal field constraints')
    C.text(constraints['environment'], 'constraints environment')
    C.text(constraints['sourceReference'], 'constraints source reference')
    C.require(constraints['environment'] == environment, 'Field constraints belong to another environment')
    C.require(type(constraints['commentsRequired']) is bool, 'Comments requirement must be an explicit boolean')
    C.require(not constraints['commentsRequired'] or comments is not ABSENT,
              'Comments are required by the supplied tenant policy')
    for field, value in (('reasonCodeMaxLength', reason_code), ('commentsMaxLength', comments)):
        if field not in constraints:
            continue
        maximum = constraints[field]
        C.require(type(maximum) is int and maximum > 0, field + ' must be a positive integer')
        C.require(value is ABSENT or len(value) <= maximum, field + ' exceeded; correct the input without truncation')
    result.update(status='supplied_not_live_verified', commentsRequired=constraints['commentsRequired'],
                  sourceReference=constraints['sourceReference'], constraints=dict(constraints))
    return result
