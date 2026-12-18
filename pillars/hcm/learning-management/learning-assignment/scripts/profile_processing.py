"""Continuous processing frequency preparation; Core owns all I/O and approval.

Current Describe/LOV observations come from the declared reference workflow.
Preparations stay private in memory. Frequency is a saved setting, never proof
of scheduler cadence, next run time, impersonation or future audience outcomes.
"""
from copy import deepcopy
from datetime import date
from urllib.parse import urlsplit

import profile_choices as lookups
import profile_configuration as configuration

FIELD = 'processingFrequency'
FIELDS = frozenset({FIELD, 'processingRule'})
CONTINUOUS = 'ORA_WLF_ASSGN_PRULE_AUTOMATIC'
DEFAULT = 'ORA_WLF_ASSGN_PRO_FREQ_DEFAULT'


def prepare_frequency(profile, *, origins, schema, describe, observation, context,
                      product_date, now, meaning=None, max_age_seconds=300):
    """Resolve a literal code or exact current meaning; default only on omission.

    Explicit blanks/invalid codes remain findings. The source-backed delivered
    Default is used only when the current writable schema and LOV admit it.
    Supplied effective tenant/default values already won ordinary precedence.
    The host must preserve original inputs when processing mode changes.
    """
    merged = deepcopy(profile); provenance = deepcopy(origins)
    errors = []; blockers = []; expected = {}; stamps = []
    def fail(code): blockers.append({'code': code, 'field': FIELD})
    try:
        configuration._age(now.isoformat(), now, min(max_age_seconds, 300))
        if type(product_date) is not date:
            raise ValueError()
        if any(not isinstance(context.get(k), str) or not context[k].strip()
               for k in ('origin', 'environment', 'principal', 'learning_item')):
            raise ValueError()
        origin = urlsplit(context['origin'])
        if origin.scheme != 'https' or not origin.hostname or origin.username or origin.password or origin.path or origin.query or origin.fragment:
            raise ValueError()
    except (ValueError, TypeError, AttributeError):
        fail('CURRENT_FREQUENCY_CONTEXT_REQUIRED')
    active = profile.get('processingRule') == CONTINUOUS
    if not active:
        if FIELD in profile or meaning is not None:
            errors.append({'code': 'FREQUENCY_REQUIRES_CONTINUOUS', 'field': FIELD})
    else:
        try:
            root = describe['Resources'][configuration.ROOT]
            attrs = [a for a in root['attributes'] if a.get('name') == FIELD]
            if (len(attrs) != 1 or attrs[0].get('updatable') is not True
                    or schema.discriminator != configuration.ROOT or schema.object_type != 'ADF_REST'
                    or FIELD not in schema.sections_by_discriminator[configuration.ROOT].attribute_names):
                raise ValueError()
            lookups.advertised_lookup(describe, FIELD, origin=context['origin'])
            configuration._age(observation['observed_at'], now, min(max_age_seconds, 300))
            if (observation.get('attribute') != FIELD or observation.get('origin') != context['origin']
                    or observation.get('lookup_type') != lookups.lookup_type(FIELD)
                    or observation.get('complete') is not True
                    or observation.get('product_date') != product_date.isoformat()
                    or not isinstance(observation.get('choices'), list) or not observation['choices']):
                raise ValueError()
            rows = observation['choices']
            codes = [r['code'] for r in rows]
            if (any(not isinstance(c, str) or not c.strip() for c in codes)
                    or len(set(codes)) != len(codes)
                    or any(not isinstance(r.get('meaning'), str) or not r['meaning'].strip() for r in rows)):
                raise ValueError()
            stamps.append(observation['observed_at'])
        except (KeyError, ValueError, TypeError, AttributeError):
            fail('CURRENT_FREQUENCY_SCHEMA_OR_CHOICES_REQUIRED')
        if not blockers:
            value = merged.get(FIELD, DEFAULT)
            if meaning is not None:
                try:
                    selected = lookups.code_for_meaning(observation, meaning, attribute=FIELD,
                        origin=context['origin'], product_date=product_date)
                    if FIELD in merged and merged[FIELD] != selected:
                        errors.append({'code': 'FREQUENCY_BUSINESS_NATIVE_CONFLICT', 'field': FIELD})
                    else:
                        value = selected
                        provenance[FIELD] = 'User-provided'
                except (ValueError, TypeError, KeyError, AttributeError):
                    errors.append({'code': 'FREQUENCY_CHOICE_REQUIRED', 'field': FIELD})
            if not isinstance(value, str) or value not in codes:
                errors.append({'code': 'FREQUENCY_CHOICE_REQUIRED', 'field': FIELD})
            if not errors:
                merged[FIELD] = value
                if FIELD not in provenance:
                    provenance[FIELD] = 'Inherited/defaulted: delivered' if meaning is None else 'User-provided'
                expected[FIELD] = value
    body = {'profile': merged, 'origins': provenance, 'expected': expected,
            'context': deepcopy(context), 'prepared_at': now.isoformat(),
            'product_date': product_date.isoformat(), 'choice_observed_at': stamps,
            'max_age_seconds': min(max_age_seconds, 300), 'timeline': None}
    return {'status': 'Needs input' if errors else 'Blocked' if blockers else 'Prepared',
            'issues': errors+blockers, 'warnings': [], 'body': body,
            'digest': configuration._digest(body), 'requires_core_capture_and_approval': True}


def bind_frequency_population(prepared, population, **kwargs):
    return configuration.bind_configuration_population(prepared, population, controlled_fields=FIELDS, **kwargs)


def validate_frequency_capture(prepared, records, **kwargs):
    return configuration.validate_configuration_capture(prepared, records, controlled_fields=FIELDS, **kwargs)


def reconcile_frequency(prepared, saved_profile, **kwargs):
    result = configuration.reconcile_configuration(prepared, saved_profile, controlled_fields=FIELDS, **kwargs)
    result['frequency_verified'] = result.pop('configuration_verified')
    result['status'] = 'VERIFIED_FREQUENCY' if result['frequency_verified'] else 'UNVERIFIED'
    result['future_processing_verified'] = False
    return result
