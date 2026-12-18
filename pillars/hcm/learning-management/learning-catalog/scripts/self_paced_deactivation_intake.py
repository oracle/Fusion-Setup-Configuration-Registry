"""Discover deactivation facts first; ask only for an unresolved business choice.

The Profile Options skill supplies a current, same-user REST observation.
Core readers own lookup transport; Core Data Loader still owns final approval.
"""
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from urllib.parse import urlsplit, quote
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from catalog_access import fingerprint, validate_envelope, assess_access
import self_paced_deactivation as deactivation

SOURCE = 'self_paced_deactivation_intake.v2'
LEGACY_SOURCE = 'self_paced_deactivation_intake.v1'
CONTEXT = ('environment', 'host', 'principal', 'runbook_ref', 'object_key', 'object_id')
UI_SOURCE = 'fusion.regional-preferences.ui-read.v1'
PROFILE_SOURCE = 'fusion.profile-options.timezone-read.v1'
PROFILE = 'FND_TIMEZONE'
PROFILE_VALUES = '/fscmRestApi/resources/11.13.18.05/profileValues'
PROFILE_DEFINITION = '/fscmRestApi/resources/11.13.18.05/profileOptions/' + PROFILE


def profile_timezone(value):
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: a nonblank timezone profile value is required')
    zone = 'Etc/UTC' if value.upper() == 'UTC' else value
    try:
        ZoneInfo(zone)
    except (ValueError, ZoneInfoNotFoundError):
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: profile value is not a supported IANA timezone') from None
    return zone


def collect_preference(request, envelope, reads, *, now=None):
    """Core GETs only: effective session value, then exact configured user value.

    Empty effective results mean not exposed, not unset. No site/UTC fallback.
    Do not retain complete profile responses or another user's preferences.
    """
    from self_paced_state import require_reads
    require_reads(request, envelope, reads, now)
    if request.get('task') != 'manage-self-paced-learning' or request.get('operation') not in ('read', 'deactivate'):
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: use the authorized deactivation discovery route')
    context(request)
    definition = reads.get(PROFILE_DEFINITION)
    if not isinstance(definition, dict) or definition.get('ProfileOptionName') != PROFILE:
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: exact timezone profile definition required')
    page = reads.get(PROFILE_VALUES, {'finder': 'ProfileOptionNameFinder;ProfileOptionName=' + PROFILE,
        'limit': '2', 'offset': '0', 'fields': 'ProfileOptionName,ProfileOptionValue', 'onlyData': 'true'})
    if (not isinstance(page, dict) or page.get('hasMore') is not False
            or not isinstance(page.get('items'), list) or len(page['items']) > 1
            or page.get('count', len(page['items'])) != len(page['items']) or page.get('offset', 0) != 0
            or any(row.get('ProfileOptionName') != PROFILE for row in page['items'] if isinstance(row, dict))
            or any(not isinstance(row, dict) for row in page['items'])):
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: effective timezone response is incomplete or ambiguous')
    if page['items']:
        row = page['items'][0]
        basis, path = 'effective_session_profile', PROFILE_VALUES
    else:
        path = PROFILE_DEFINITION + '/child/userProfileOptionValues/' + quote(request['principal'], safe='')
        row = reads.get(path)
        if not isinstance(row, dict) or row.get('UserName') != request['principal']:
            raise ValueError('SPL-DEACTIVATION-PREFERENCES: exact current-user timezone profile required')
        basis = 'configured_user_profile'
    value = row.get('ProfileOptionValue')
    zone = profile_timezone(value)
    checked = now or datetime.now(timezone.utc)
    # Recheck after transport; a long read cannot renew expired authority.
    require_reads(request, envelope, reads, checked)
    result = {'source': PROFILE_SOURCE, 'profile': PROFILE, 'context': context(request),
        'checked_at': checked.isoformat(),
        'expires_at': min(checked + timedelta(minutes=15), datetime.fromisoformat(envelope['expires_at'])).isoformat(),
        'selected_value': value, 'selected_label': zone, 'timezone': zone,
        'basis': basis, 'evidence_ref': path}
    result['fingerprint'] = fingerprint(result)
    validate_preference(request, result, checked)
    return result


def refresh_preference(request, envelope, reads, *, now=None):
    """Re-read before approval; changed timezone requires a new preview."""
    previous = validate_request(request, now, for_submission=True)['preference']
    current = collect_preference(request, envelope, reads, now=now)
    if current['timezone'] != previous['timezone']:
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: timezone changed; rebuild and approve a fresh preview')
    return current


def context(request):
    if any(request.get(k) is None or isinstance(request.get(k), bool) for k in CONTEXT):
        raise ValueError('SPL-DEACTIVATION-DISCOVERY: exact target, principal and item identity required')
    values = {k: str(request[k]) for k in CONTEXT}
    if any(not value.strip() for value in values.values()):
        raise ValueError('SPL-DEACTIVATION-DISCOVERY: exact target, principal and item identity required')
    return values


def preference_observation(request, *, page_url, visible_username, selected_value,
                           selected_label, evidence_ref, now=None):
    """Historical receipt compatibility only; new preparation uses collect_preference.

    selected_value=None means a confirmed unset effective preference, including
    inherited defaults. A blank personal override alone is insufficient. Missing or
    failed reads must raise a diagnostic, never call this with a guessed null.
    Never persist page HTML, cookies, other preference values or a screenshot.
    """
    now = now or datetime.now(timezone.utc)
    page, target = urlsplit(page_url), urlsplit(request['host'])
    if (page.scheme != 'https' or (page.hostname, page.port or 443) != (target.hostname, target.port or 443)
            or page.username or page.password or visible_username != request['principal']
            or not evidence_ref or not isinstance(selected_label, str)
            or selected_value is None and selected_label.strip()):
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: current same-target/same-user preference observation required')
    zone = 'Etc/UTC' if selected_value is None else selected_value
    try:
        if not isinstance(zone, str) or not zone.strip(): raise ValueError()
        ZoneInfo(zone)
    except (TypeError, ValueError, ZoneInfoNotFoundError):
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: selected timezone code is unavailable or unsupported; resolve discovery without asking for a routine timezone entry') from None
    return {'source': UI_SOURCE, 'context': context(request), 'checked_at': now.isoformat(),
        'expires_at': (now+timedelta(minutes=15)).isoformat(),
        'selected_value': selected_value, 'selected_label': selected_label,
        'timezone': zone, 'basis': 'confirmed_unset_application_default' if selected_value is None else 'saved_fusion_preference',
        'evidence_ref': evidence_ref}


def validate_preference(request, observation, now=None):
    now = now or datetime.now(timezone.utc)
    try:
        start = datetime.fromisoformat(observation['checked_at'])
        end = datetime.fromisoformat(observation['expires_at'])
        if observation['source'] == PROFILE_SOURCE:
            basis = observation['basis']
            path = (PROFILE_VALUES if basis == 'effective_session_profile' else
                    PROFILE_DEFINITION + '/child/userProfileOptionValues/' + quote(request['principal'], safe=''))
            if (basis not in ('effective_session_profile', 'configured_user_profile')
                    or observation['profile'] != PROFILE or observation['context'] != context(request)
                    or observation['fingerprint'] != fingerprint({k:v for k,v in observation.items() if k != 'fingerprint'})
                    or not start <= now < end <= start+timedelta(minutes=15)
                    or observation['timezone'] != profile_timezone(observation['selected_value'])
                    or observation['selected_label'] != observation['timezone'] or observation['evidence_ref'] != path):
                raise ValueError()
            return observation['timezone']
        expected_zone = observation['selected_value'] if observation['selected_value'] is not None else 'Etc/UTC'
        if (observation['source'] != UI_SOURCE or observation['context'] != context(request)
                or not start <= now < end <= start+timedelta(minutes=15)
                or observation['timezone'] != expected_zone or not observation['evidence_ref']
                or observation['basis'] != ('confirmed_unset_application_default' if observation['selected_value'] is None else 'saved_fusion_preference')):
            raise ValueError()
        ZoneInfo(expected_zone)
    except (KeyError, TypeError, ValueError, ZoneInfoNotFoundError):
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: preference discovery is missing, stale or belongs to another account; refresh the declared read') from None
    return observation['timezone']


def collect_options(request, envelope, describe, reads, preference=None, *, now=None):
    from self_paced_state import require_reads
    fixed_now = now
    now = now or datetime.now(timezone.utc)
    if request.get('operation') != 'read' or not validate_envelope(request, envelope, now):
        raise ValueError('SPL-DEACTIVATION-DISCOVERY: use current authorized read preflight before business intake')
    require_reads(request, envelope, reads, now)
    if assess_access(request, envelope, now)['status'] != 'satisfied':
        raise ValueError('SPL-DEACTIVATION-DISCOVERY: current read authority required')
    if preference is None:
        preference = collect_preference(request, envelope, reads, now=fixed_now)
    if not isinstance(preference, dict) or preference.get('source') != PROFILE_SOURCE:
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: new preparation requires the Profile Options REST reader')
    now = fixed_now or datetime.now(timezone.utc)
    zone = validate_preference(request, preference, now)
    local_today = now.astimezone(ZoneInfo(zone)).date()
    reasons = deactivation.reason_options(describe, reads, local_today)
    # Duplicate meanings are displayed with their exact code for disambiguation.
    for row in reasons['choices']:
        row['label'] = (row['name'] + ' ['+row['code']+']' if sum(
            other['name'].casefold() == row['name'].casefold() for other in reasons['choices']) > 1 else row['name'])
    result = {'source': SOURCE, 'context': context(request), 'checked_at':now.isoformat(),
        'expires_at':min(datetime.fromisoformat(envelope['expires_at']), datetime.fromisoformat(preference['expires_at'])).isoformat(),
        'preference':deepcopy(preference), 'date':local_today.isoformat(), 'date_intent':'today',
        'timezone':zone, 'reasons':reasons}
    result['fingerprint'] = fingerprint(result)
    validate_options(request, result, now)
    return result


def validate_options(request, options, now=None):
    now = now or datetime.now(timezone.utc)
    try:
        start = datetime.fromisoformat(options['checked_at']); end = datetime.fromisoformat(options['expires_at'])
        zone = validate_preference(request, options['preference'], now)
        choices = options['reasons']['choices']
        if (options['source'] not in (SOURCE, LEGACY_SOURCE) or options['context'] != context(request)
                or (options['source'] == SOURCE and options['preference']['source'] != PROFILE_SOURCE)
                or options['fingerprint'] != fingerprint({k:v for k,v in options.items() if k != 'fingerprint'})
                or not start <= now < end <= start+timedelta(minutes=15)
                or end > datetime.fromisoformat(options['preference']['expires_at'])
                or options['timezone'] != zone or options['date_intent'] != 'today'
                or options['date'] != now.astimezone(ZoneInfo(zone)).date().isoformat()
                or not options['reasons']['lookup_type'] or not isinstance(choices, list) or not choices
                or any(not all(isinstance(row.get(k), str) and row[k].strip() for k in ('name','code','label')) for row in choices)
                or len({row['code'] for row in choices}) != len(choices)
                or len({row['label'] for row in choices}) != len(choices)):
            raise ValueError()
    except (KeyError, TypeError, ValueError):
        raise ValueError('SPL-DEACTIVATION-DISCOVERY: refresh current preference and reason choices before preparing a new preview') from None
    return options


def resolve_reason(request, options, selection, now=None):
    validate_options(request, options, now)
    if not isinstance(selection, str) or not selection.strip():
        raise ValueError('SPL-DEACTIVATION-REASON: choose a displayed reason')
    exact = [row for row in options['reasons']['choices'] if selection in (row['code'], row['label'])]
    matches = exact or [row for row in options['reasons']['choices'] if row['name'].casefold() == selection.strip().casefold()]
    if len(matches) != 1:
        raise ValueError('SPL-DEACTIVATION-REASON: select one of the current options; arbitrary reason text is not a code')
    return matches[0]['code']


def questions(request, options, *, supplied_reason=None, now=None):
    validate_options(request, options, now)
    if supplied_reason is not None:
        try:
            resolve_reason(request, options, supplied_reason, now)
            return []
        except ValueError:
            pass
    return [{'title':'Which reason should I use for deactivation? You can also add an optional comment.',
             'options':[row['label'] for row in options['reasons']['choices']]}]


def to_request(read_request, options, selection, *, row_id, comment=None, requested_date=None, now=None):
    validate_options(read_request, options, now)
    if options['source'] != SOURCE:
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: refresh historical discovery through the REST reader before new preparation')
    if requested_date is not None and requested_date != options['date']:
        raise ValueError('SPL-DEACTIVATION-DATE: retain the explicitly requested date; scheduling outside today needs its separate qualified route')
    reason = resolve_reason(read_request, options, selection, now)
    if isinstance(comment, str) and not comment.strip():
        comment = None
    result = {k:deepcopy(read_request[k]) for k in (*CONTEXT, 'task', 'cap_number')}
    result.update(operation='deactivate', row_id=row_id, execution_route='data_loader', artifact_sha256=None, scope={},
        deactivation_date_transport='calendar_date_utc_v2',
        inputs={'learningItemNumber':read_request['object_key'], **deactivation.prepare(options['date'], options['timezone'], reason, comment=comment, wire_format='calendar_date_utc_v2')},
        deactivation_intent={'date':options['date'], 'administrator_timezone':options['timezone']},
        deactivation_discovery=deepcopy(options))
    return result


def validate_request(request, now=None, *, for_submission=False):
    options = validate_options(request, request.get('deactivation_discovery', {}), now)
    if for_submission and options['source'] != SOURCE:
        raise ValueError('SPL-DEACTIVATION-PREFERENCES: new submissions require current Profile Options REST discovery')
    if (request.get('deactivation_intent') != {'date':options['date'], 'administrator_timezone':options['timezone']}
            or request.get('inputs', {}).get(deactivation.REASON) not in {row['code'] for row in options['reasons']['choices']}):
        raise ValueError('SPL-DEACTIVATION-DISCOVERY: resolved facts differ from the requested change')
    return options
