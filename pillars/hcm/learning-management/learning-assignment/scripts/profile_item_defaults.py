"""Read selected-learning defaults through the Profiles workflow's Core GET.

The caller owns authentication, current Describe and catalog eligibility. This
adapter never opens a connection, changes configuration, or grants approval.
Observations and their integrity digests stay private and in memory.
"""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
import math
import time
from urllib.parse import urlsplit

import assignment_policy as policy
import profile_values as numeric

ROOT = 'learningCatalogItemDetails'
PATH = '/hcmRestApi/resources/11.13.18.05/' + ROOT
IDENTITY = ('learningItemId', 'learningItemNumber', 'learningItemType')
VALIDITY = ('validityPeriodBeginRule', 'validityPeriodExpiryRule',
            'validityPeriodExpiryNumber', 'validityPeriodExpiryUOM',
            'validityPeriodExpiryFrom', 'validityPeriodExpiryDay', 'validityPeriodExpiryMonth')
RENEWAL = ('renewalPeriod', 'renewalOption', 'dueInNumber', 'dueInUOM',
           'dueOnDay', 'dueMonth', 'reassignNumber', 'reassignUOM',
           'reassignOnDay', 'reassignOnMonth')
NUMBERS = numeric.CONFIGURATION_NUMBERS - {'retakeInNumber'}
TYPES = frozenset({'ORA_REQUIRE_ASSIGNMENT', 'ORA_JOIN_ASSIGNMENT'})


class ItemDefaultsError(ValueError):
    def __init__(self, code, failure_class='catalog_mismatch'):
        self.code, self.failure_class = code, failure_class
        super().__init__(code)  # No returned payload, identity or URL in diagnostics.


def _digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                    allow_nan=False).encode()).hexdigest()


def _context(context):
    if (not isinstance(context, dict) or any(not isinstance(context.get(k), str)
            or not context[k].strip() for k in ('origin', 'environment', 'principal', 'learning_item'))):
        raise ItemDefaultsError('ITEM_DEFAULT_CONTEXT_REQUIRED', 'input_validation')
    try:
        url = urlsplit(context['origin'])
        url.port
        if (url.scheme != 'https' or not url.hostname or url.username or url.password
                or url.path or url.query or url.fragment or any(ord(c) < 33 for c in context['origin'])):
            raise ValueError()
    except ValueError:
        raise ItemDefaultsError('ITEM_DEFAULT_CONTEXT_REQUIRED', 'input_validation') from None
    return {k: context[k] for k in ('origin', 'environment', 'principal', 'learning_item')}


def _binding(catalog_item, family, assignment_type, context):
    scoped = _context(context)
    if (family not in policy.ITEM_FAMILIES or assignment_type not in TYPES
            or not isinstance(catalog_item, dict)
            or not policy.positive_id(catalog_item.get('learningItemId'))
            or str(catalog_item['learningItemId']) != scoped['learning_item']
            or not isinstance(catalog_item.get('learningItemNumber'), str)
            or not catalog_item['learningItemNumber'].strip()
            or catalog_item.get('learningItemType') not in policy.ITEM_FAMILIES[family]
            or (family != 'event' and catalog_item.get('learningItemCategory') == 'ORA_EVENT')
            or (family == 'event' and catalog_item.get('learningItemType') == 'ORA_ELEARNING'
                and catalog_item.get('learningItemCategory') != 'ORA_EVENT')):
        raise ItemDefaultsError('ITEM_DEFAULT_IDENTITY_REQUIRED', 'input_validation')
    return dict(context=scoped, family=family, assignment_type=assignment_type,
                identity={**{k: str(catalog_item[k]) for k in IDENTITY},
                          'learningItemCategory': catalog_item.get('learningItemCategory')})


def _fields(family):
    # Events retain validity but never inherit unsupported renewal configuration.
    return IDENTITY + VALIDITY + (() if family == 'event' else ('isRenewalsEnabled',) + RENEWAL)


def _values(item, family, assignment_type):
    values = {}
    for field in _fields(family):
        if field in IDENTITY:
            continue
        value = item[field]
        if value is None:
            continue  # Explicitly observed absence, not a delivered/UI default.
        if field in NUMBERS:
            if not numeric.whole(value,9999):
                raise ItemDefaultsError('ITEM_DEFAULT_INVALID_VALUE')
            value = numeric.integer(value,9999)
        elif not isinstance(value, str) or not value.strip():
            raise ItemDefaultsError('ITEM_DEFAULT_INVALID_VALUE')
        if field == 'isRenewalsEnabled':
            if value not in ('Y', 'N'):
                raise ItemDefaultsError('ITEM_DEFAULT_INVALID_VALUE')
            field = 'enableRenewals'
        if field == 'dueInUOM' and value == 'ORA_CAL_YEARS':
            value = 'ORA_YEARS'  # The item-selection UI performs this translation.
        values[field] = value
    if assignment_type == 'ORA_JOIN_ASSIGNMENT':
        for field in (*RENEWAL, 'enableRenewals'):
            values.pop(field, None)
        # Product applicability locks this for Voluntary. Explicit conflicts are
        # still retained by the ordinary user-precedence/configuration checks.
        if 'validityPeriodBeginRule' in values:
            values['validityPeriodBeginRule'] = 'ORA_AFT_COMP'
    return values


def read_defaults(catalog_item, *, family, assignment_type, describe, context,
                  core_get, now=None, clock=time.monotonic):
    """Read one independently resolved item at resolve_assignment_learning_defaults.

    core_get(url, query, timeout=seconds) uses the existing Core REST client,
    Framework 9, the same verified principal/target, and no redirects/retries.
    The workflow supplies the current resource Describe and eligible catalog
    owner identity. Its service contract uses the numeric learningItemId.
    An absent response field is incomplete evidence; an explicit null is absence.
    """
    binding = _binding(catalog_item, family, assignment_type, context)
    observed = datetime.now(timezone.utc) if now is None else now
    if not callable(core_get) or not isinstance(observed, datetime) or observed.utcoffset() is None:
        raise ItemDefaultsError('ITEM_DEFAULT_READER_REQUIRED', 'input_validation')
    fields = _fields(family)
    try:
        resource = describe['Resources'][ROOT]
        attrs = [a['name'] for a in resource['attributes']]
        if (len(attrs) != len(set(attrs)) or not set(fields) <= set(attrs)
                or not any(a.get('method') == 'GET' and not a.get('header')
                           for a in resource['item']['actions'])):
            raise ValueError()
    except (KeyError, TypeError, AttributeError, ValueError):
        raise ItemDefaultsError('ITEM_DEFAULT_METADATA_REQUIRED') from None
    start = clock()
    item = core_get(context['origin'] + PATH + '/' + str(int(catalog_item['learningItemId'])),
                    {'onlyData': 'true', 'fields': ','.join(fields)}, timeout=15)
    if clock() - start > 15:
        raise ItemDefaultsError('ITEM_DEFAULT_READ_TIMEOUT', 'process_timeout')
    if not isinstance(item, dict) or not set(fields) <= set(item):
        raise ItemDefaultsError('ITEM_DEFAULT_RESPONSE_INCOMPLETE')
    detail_types = {binding['identity']['learningItemType'], policy.PROFILE_ITEM_TYPES[family]}
    if family == 'event':
        detail_types.add('ORA_EVENT')
    if (any(str(item[k]) != binding['identity'][k] for k in IDENTITY[:2])
            or item['learningItemType'] not in detail_types):
        raise ItemDefaultsError('ITEM_DEFAULT_IDENTITY_CHANGED')
    body = dict(binding, values=_values(item, family, assignment_type),
                observed_at=observed.isoformat())
    return {'body': body, 'digest': _digest(body)}


def validate_observation(observation, *, catalog_item, family, assignment_type,
                         context, now, max_age_seconds=300):
    try:
        binding = _binding(catalog_item, family, assignment_type, context)
        body = observation['body']
        if (not isinstance(now, datetime) or now.utcoffset() is None
                or type(max_age_seconds) not in (int, float) or not math.isfinite(max_age_seconds)
                or not 0 <= max_age_seconds <= 300 or _digest(body) != observation['digest']
                or any(body[k] != v for k, v in binding.items())
                or not isinstance(body['values'], dict)):
            raise ValueError()
        stamp = datetime.fromisoformat(body['observed_at'])
        if stamp.utcoffset() is None or not 0 <= (now-stamp).total_seconds() <= max_age_seconds:
            raise ValueError()
    except (KeyError, TypeError, ValueError, AttributeError, OverflowError):
        raise ItemDefaultsError('CURRENT_ITEM_DEFAULTS_REQUIRED') from None
    return deepcopy(body['values'])


def same_defaults(previous, current):
    """Fresh read timestamps may change; identities/context/defaults may not."""
    return ({k: v for k, v in previous['body'].items() if k != 'observed_at'} ==
            {k: v for k, v in current['body'].items() if k != 'observed_at'})
