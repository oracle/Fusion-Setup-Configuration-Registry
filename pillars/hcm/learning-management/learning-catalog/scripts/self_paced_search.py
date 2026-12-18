"""Bounded specialist catalog discovery, never mutation identity or absence proof."""

import sys as _learning_sys
from pathlib import Path as _LearningPath
_learning_sys.path.insert(0, str(_LearningPath(__file__).resolve().parents[2] / 'learning-management-common/scripts'))
import learning_security

from copy import deepcopy
import json
import socket
import time
from urllib.parse import urlsplit

from catalog_access import validate_envelope
from community_create_resolver import REPO, ResolutionError, module
from course_child_eligibility import item_id, number

ENDPOINT = '/hcmRestApi/indexSearch/learningItemSearches'
FINDER = 'manageLearningCatalog'
SOURCE = 'self_paced_search.collect'
PAGE_SIZE, MAX_PAGES, SECONDS = 25, 20, 60
FIELDS = ('learningItemId', 'learningItemNumber', 'learningItemTitle', 'learningItemType',
          'learningItemSubType', 'learningItemTypev2', 'learningItemStatus')
CONTROLS = {'draft_match', 'active_match', 'missing_title', 'ambiguity', 'pagination'}


def search_request(title, offset=0):
    if (not isinstance(title, str) or not title.strip() or len(title) > 1000
            or any(ord(c) < 32 for c in title) or type(offset) is not int
            or offset < 0 or offset >= PAGE_SIZE * MAX_PAGES or offset % PAGE_SIZE):
        raise ValueError('SPL-SEARCH: exact title and bounded offset required')
    return {'finder': {'name': FINDER}, 'securityFilters': {'type': 'SPECIALIST'},
            'query': title, 'searchFields': ['learningItemTitle', 'learningItemNumber'],
            'limit': PAGE_SIZE, 'offset': offset}


def search_page(reads, title, offset, timeout):
    """Fixed read-only POST through Core; reuse the selected reader's session/budget."""
    payload = search_request(title, offset)
    with reads.read_lock:
        if reads.session_failure:
            raise reads.session_failure
        auth = module('spl_search_auth', 'core/auth/fusion-oauth-authentication/scripts/fusion_auth.py')
        core = module('spl_search_rest', 'core/fusion-api/rest-api-client/scripts/rest_client_common.py')
        props = learning_security.checked_properties(auth.read_properties(getattr(reads, 'properties', None) or REPO / 'core/auth/fusionEnv.properties'))
        origin = urlsplit(reads.host)
        if (props.get('restBaseUrl', '').rstrip('/') != reads.host or props.get('environment') != reads.environment
                or origin.scheme != 'https' or not origin.hostname or origin.username or origin.password
                or origin.path or origin.query or origin.fragment or origin.port == 0):
            raise ResolutionError('SPL search differs from the selected Fusion target')
        transport = {'restBaseUrl': reads.host}
        url = reads.host + ENDPOINT
        auth.require_authorized_rest_url(transport, url)
        # Core owns enrolled endpoints and the external, profile-bound cache.
        # Never fall back to the retired repository cache or copy its contents.
        props = {**props, **auth.oauth_endpoints(props)}
        cache = auth.token_cache_path(props, getattr(reads, 'token_cache', None))
        token = auth.load_file_cached_access_token(cache, props)
        if not token:
            reads.session_failure = ResolutionError('Resume Core authentication for SPL search', 'auth/authz')
            raise reads.session_failure
        reads.count += 1
        if reads.count > 100:
            raise ResolutionError('Read budget exhausted; SPL search remains incomplete')
        try:
            raw, _, status = core.request_bytes(transport, url, method='POST', access_token=token,
                headers={'Accept': 'application/json', 'Content-Type': 'application/json',
                         'REST-Framework-Version': '9'},
                json_body=payload, timeout=min(25, timeout))
            if status != 200:
                raise ResolutionError('SPL search did not return HTTP 200', 'Fusion API')
            return json.loads(raw)
        except core.FusionHttpError as exc:
            error = ResolutionError('SPL search HTTP ' + str(exc.status_code),
                'auth/authz' if exc.status_code in (401, 403) else 'Fusion API')
            if exc.status_code in (401, 403):
                reads.session_failure = error
            raise error from None
        except (TimeoutError, socket.timeout):
            raise ResolutionError('SPL search timed out', 'process timeout') from None
        except (UnicodeError, json.JSONDecodeError):
            raise ResolutionError('SPL search returned invalid JSON', 'Fusion API') from None
        except RuntimeError:
            raise ResolutionError('SPL search transport unavailable', 'transport/environment') from None


def qualified(request, evidence, now=None):
    if (not validate_envelope(request, evidence, now) or evidence.get('source') != 'reviewed_owner_evaluation'
            or evidence.get('route') != ENDPOINT or evidence.get('finder') != FINDER
            or not evidence.get('report_reference')):
        return False
    checks = evidence.get('checks', {})
    return set(checks) == CONTROLS and all(isinstance(checks[k], dict)
        and checks[k].get('result') == 'pass' and checks[k].get('evidence_ref')
        and checks[k].get('mode') in (('live', 'offline') if k in ('ambiguity', 'pagination') else ('live',))
        for k in CONTROLS)


def collect(request, envelope, reads, title, qualification=None, now=None, *, probe=False,
            page_reader=search_page, clock=time.monotonic):
    """Collect bounded search results; fixture controls are optional diagnostics.

    Current target/principal access and complete pagination remain mandatory.
    Candidates still require authoritative public-item resolution before use.
    """
    from self_paced_state import require_reads
    result = {'source': SOURCE, 'route': ENDPOINT, 'finder': FINDER, 'status': 'unavailable',
              'complete': False, 'candidates': [], 'pages': [], 'absence_proven': False,
              'qualification': 'probe' if probe else 'unqualified'}
    try:
        require_reads(request, envelope, reads, now)
        search_request(title)
        result['fixtureControlsVerified'] = qualified(request, qualification, now)
        started, seen, total = clock(), set(), None
        for n in range(MAX_PAGES):
            remaining = SECONDS - (clock() - started)
            if remaining <= 0:
                raise ValueError('SPL-SEARCH: 60-second budget exhausted')
            offset = n * PAGE_SIZE
            page = page_reader(reads, title, offset, remaining)
            if clock() - started >= SECONDS:
                raise ValueError('SPL-SEARCH: 60-second budget exhausted')
            rows = page.get('items')
            count, more = page.get('count'), page.get('hasMore')
            reported_total = page.get('totalResults')
            if (not isinstance(rows, list) or type(count) is not int or count != len(rows)
                    or page.get('offset') != offset or type(page.get('offset')) is not int
                    or page.get('limit') != PAGE_SIZE or type(page.get('limit')) is not int
                    or type(more) is not bool or count > PAGE_SIZE or more and count != PAGE_SIZE
                    or type(reported_total) is not int or reported_total < offset + count
                    or total is not None and total != reported_total
                    or not more and reported_total != offset + count):
                raise ValueError('SPL-SEARCH: incomplete or inconsistent pagination')
            total = reported_total
            for row in rows:
                if not isinstance(row, dict):
                    raise ValueError('SPL-SEARCH: malformed candidate')
                key = item_id(row.get('learningItemId'))
                number(row.get('learningItemNumber'))
                if key in seen:
                    raise ValueError('SPL-SEARCH: repeated identity across pages')
                seen.add(key)
                # The minimal live request omits Typev2 in its response. Legacy
                # ORA_ELEARNING candidates remain provisional until public SPL
                # number/ID resolution; absence of a display-derived field is
                # never a reason to turn a real match into a false negative.
                spl_candidate = (row.get('learningItemTypev2') == 'ORA_SELF_PACED'
                    or row.get('learningItemTypev2') is None and row.get('learningItemType') == 'ORA_ELEARNING')
                if row.get('learningItemTitle') == title and spl_candidate:
                    result['candidates'].append({k: deepcopy(row.get(k)) for k in FIELDS})
            result['pages'].append({'offset': offset, 'count': count, 'limit': PAGE_SIZE,
                                    'hasMore': more, 'totalResults': total})
            if not more:
                # Legacy result label denotes complete validated search, not
                # passing fixture probes; those are reported separately above.
                result.update(complete=True, qualification='probe' if probe else 'qualified',
                    status='ambiguous' if len(result['candidates']) > 1 else 'matched' if result['candidates'] else 'no_index_match')
                return result
        raise ValueError('SPL-SEARCH: 20-page budget exhausted')
    except (ValueError, ResolutionError, KeyError, TypeError, AttributeError) as exc:
        result.update(status='unavailable', reason=str(exc), complete=False,
                      failure_class=getattr(exc, 'failure_class', 'catalog mismatch'),
                      reason_code=getattr(exc, 'code', 'owner_read_failed'))
        return result


def resolve(request, envelope, reads, title, qualification, selected_number=None, now=None):
    """Re-resolve a selected candidate through the authoritative public reader."""
    from self_paced_state import resolve as resolve_exact
    found = collect(request, envelope, reads, title, qualification, now)
    if not found['complete']:
        raise ValueError('SPL-SEARCH: title discovery is unavailable/inconclusive')
    candidates = found['candidates']
    if selected_number is not None:
        candidates = [r for r in candidates if r['learningItemNumber'] == number(selected_number)]
    if len(candidates) != 1:
        raise ValueError('SPL-SEARCH: select an exact number/ID from the candidates; no absence claim')
    row = candidates[0]
    item = resolve_exact(reads, row['learningItemNumber'], row['learningItemId'], title=title)
    if item.get('learningItemType') != row['learningItemSubType']:
        raise ValueError('SPL-SEARCH: indexed subtype differs from the public item')
    return item
