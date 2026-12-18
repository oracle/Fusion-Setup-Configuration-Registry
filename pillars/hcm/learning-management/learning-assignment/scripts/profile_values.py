"""Numeric business values across conversational, XLSX and REST boundaries.

Only declared quantities/calendar fields have numeric semantics. Identities,
codes, dates, source keys, audience rows and attachment bytes retain their exact
meaning. Never use this normalization for approval/integrity digests.
"""
from collections.abc import Mapping
from decimal import Decimal, InvalidOperation
import re

CONFIGURATION_NUMBERS = frozenset({
    'reassignNumber', 'reassignOnDay', 'dueInNumber', 'dueOnDay',
    'validityPeriodExpiryNumber', 'validityPeriodExpiryDay', 'retakeInNumber',
})
NUMBERS = CONFIGURATION_NUMBERS | {'assignmentDueIn', 'ongoingDueIn', 'minimumDaysToComplete'}
_NUMBER = re.compile(r'[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?\Z')


def number(value):
    """Parse finite numeric scalars losslessly; booleans are never quantities."""
    if type(value) not in (str, int, float, Decimal):
        return None
    text = str(value).strip()
    if len(text) > 128 or not _NUMBER.fullmatch(text):
        return None
    try:
        result = Decimal(text)
        return result if result.is_finite() else None
    except InvalidOperation:
        return None


def whole(value, maximum=None):
    parsed = number(value)
    return (parsed is not None and parsed >= 1
            and parsed == parsed.to_integral_value()
            and (maximum is None or parsed <= maximum))


def integer(value, maximum=None):
    """Convert a validated business quantity without truncation or huge expansion."""
    parsed = number(value)
    if not whole(value, maximum) or parsed.adjusted() > 18:
        raise ValueError('Positive bounded whole number required')
    return int(parsed)


def numeric_equal(expected, actual):
    left, right = number(expected), number(actual)
    return left is not None and right is not None and left == right


def normalize_profile(profile):
    """Before capture only: emit valid whole quantities as native integers.

    Keep invalid input intact for the existing field/range validators. Never
    rewrite an already captured source or an approved execution plan.
    """
    return {k: (integer(v,9999) if k in NUMBERS and whole(v,9999) else v)
            for k,v in profile.items()}


def equal(field, expected, actual):
    if expected is None or actual is None:
        return expected is None and actual is None
    if field in NUMBERS:
        return numeric_equal(expected, actual)
    return type(expected) is type(actual) and expected == actual


def profile_equal(expected, actual):
    return (isinstance(expected, Mapping) and isinstance(actual, Mapping)
            and expected.keys() == actual.keys()
            and all(equal(k, v, actual[k]) for k, v in expected.items()))


def population_equal(expected, actual):
    """Keep every section, row, field and audience/attachment value intact."""
    if not isinstance(actual, Mapping) or expected.keys() != actual.keys():
        return False
    for section, rows in expected.items():
        received = actual[section]
        if not isinstance(received, list) or len(rows) != len(received):
            return False
        for left, right in zip(rows, received):
            if section == 'learningAssignmentProfiles':
                if not profile_equal(left, right):
                    return False
            elif (type(left) is not type(right) or left != right
                  or any(type(v) is not type(right.get(k)) for k, v in left.items())):
                return False
    return True


def canonical_number(value):
    """JSON-safe exact numeric token, independent of decimal context/precision."""
    parsed = number(value)
    if parsed is None:
        raise ValueError('Finite numeric business value required')
    if not parsed:
        return ('number', 0, (0,), 0)
    sign, digits, exponent = parsed.as_tuple()
    digits = list(digits)
    while digits[-1] == 0:
        digits.pop()
        exponent += 1
    return ('number', sign, tuple(digits), exponent)


def canonical_rules(value):
    """Duplicate-intent comparison only; never canonicalize identity or consent."""
    if isinstance(value, Mapping):
        return {k: (canonical_number(v) if (k in NUMBERS or k in {'number', 'day', 'month'})
                    and number(v) is not None else canonical_rules(v)) for k, v in value.items()}
    if isinstance(value, (list, tuple)):
        return [canonical_rules(v) for v in value]
    return value
