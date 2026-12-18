"""Catalog-owned Event title primitives and Assignment compatibility engine.

No login, HTTP client, persistence or mutation. The selected Profiles reference
step owns current Describe, target/principal binding and Core transport. A
resolved identity still needs the Event eligibility and assignment checks.
"""
from copy import deepcopy
from datetime import datetime, timezone
import re
import time
from urllib.parse import urljoin, urlsplit, unquote

# Owner identity representations; not assignment or recommendation eligibility.
EVENT_DELIVERY_TYPES = frozenset({'ORA_IN_PERSON', 'ORA_WEBINAR', 'ORA_ELEARNING'})


def positive_id(value):
    text = str(value)
    return (not isinstance(value, bool) and text.isascii() and text.isdecimal()
            and len(text) <= 18 and int(text) > 0)

ROOT = 'learningEvents'
FIELDS = ('learningItemId', 'learningItemNumber', 'learningItemTitle',
          'learningItemType', 'learningItemCategory', 'learningItemStatus',
          'eventStartDate', 'eventEndDate', 'eventTimezone')
PAGE_SIZE = 100


class EventLookupError(ValueError):
    def __init__(self, code, message, failure_class='catalog_mismatch'):
        self.code, self.failure_class = code, failure_class
        super().__init__(message)  # Sanitized: no title, URL, payload or identity.


def _fail(code, message, failure_class='catalog_mismatch'):
    raise EventLookupError(code, message, failure_class)


def title_query(title):
    if (not isinstance(title, str) or not title.strip() or len(title) > 250
            or '\\' in title or any(ord(c) < 32 or ord(c) == 127 for c in title)):
        _fail('EVENT_TITLE_INPUT', 'Supply an exact title without backslashes or control characters, or use the Event number.', 'input_validation')
    # ADF REST Framework 2+ single-quoted literals escape an apostrophe by
    # doubling it. Core URL-encodes the query parameter; never concatenate URLs.
    return "learningItemTitle='" + title.replace("'", "''") + "'"


def event_identity(item, *, allow_parent_type=False):
    if (not isinstance(item, dict) or not positive_id(item.get('learningItemId'))
            or not isinstance(item.get('learningItemNumber'), str)
            or not item['learningItemNumber'].strip() or len(item['learningItemNumber']) > 30
            or any(ord(c) < 32 or ord(c) == 127 for c in item['learningItemNumber'])
            or not isinstance(item.get('learningItemTitle'), str)
            or not isinstance(item.get('learningItemType'), str)
            or item['learningItemType'] not in (EVENT_DELIVERY_TYPES | {'ORA_EVENT'} if allow_parent_type else EVENT_DELIVERY_TYPES)
            or item.get('learningItemCategory') not in (None, 'ORA_EVENT')
            or (item['learningItemType'] == 'ORA_ELEARNING'
                and item.get('learningItemCategory') != 'ORA_EVENT')):
        _fail('EVENT_TITLE_IDENTITY', 'Require a complete Event owner identity; search-index and self-paced identities are insufficient.')
    return str(int(item['learningItemId'])), item['learningItemNumber']


def self_link(item, origin, path):
    context = item.get('@context', {})
    if not isinstance(context, dict):
        _fail('EVENT_TITLE_ITEM_LINK', 'Require valid Event item link metadata.')
    links, context_links = item.get('links', []), context.get('links', [])
    if not isinstance(links, list) or not isinstance(context_links, list):
        _fail('EVENT_TITLE_ITEM_LINK', 'Require valid Event item link metadata.')
    links = links + context_links
    matches = [link.get('href') for link in links
               if isinstance(link, dict) and link.get('rel') == 'self'] if isinstance(links, list) else []
    if len(matches) != 1 or not isinstance(matches[0], str):
        _fail('EVENT_TITLE_ITEM_LINK', 'Require one server-returned Event item self link.')
    raw = matches[0]
    try:
        url, trusted = urlsplit(urljoin(origin + '/', raw)), urlsplit(origin)
        same_origin = (url.hostname, url.port or 443) == (trusted.hostname, trusted.port or 443)
    except ValueError:
        _fail('EVENT_TITLE_ITEM_LINK', 'Require a valid same-origin Event item URL.')
    prefix = path + '/'
    tail = url.path[len(prefix):] if url.path.startswith(prefix) else ''
    decoded = unquote(tail)
    if (url.scheme != 'https' or url.username or url.password or url.query or url.fragment
            or not same_origin
            or not tail or '/' in decoded or decoded in ('.', '..')
            or '\\' in decoded or '%' in decoded or any(ord(c) < 32 for c in raw)):
        _fail('EVENT_TITLE_ITEM_LINK', 'The returned item link must remain beneath the selected same-origin Events resource.')
    return url.geturl()


def page_items(page, offset, *, page_size=100):
    """Validate a complete page envelope, preserving reported server capacity.

    The caller owns page count, aggregate budget, identity and terminal checks.
    This function never treats one page as a complete search.
    """
    if (not isinstance(page, dict) or not isinstance(page.get('items'), list)
            or type(page.get('offset')) is not int or page['offset'] != offset
            or type(page.get('count')) is not int or page['count'] != len(page['items'])
            or type(page.get('limit')) is not int or page['limit'] < 1
            or not 0 <= page['count'] <= min(page['limit'], page_size)
            or type(page.get('hasMore')) is not bool or page['hasMore'] and not page['count']):
        _fail('EVENT_TITLE_PAGINATION', 'Require complete consistent Event collection pages.')
    return page['items']


def resolve_event_title(title, describe, *, context, core_get, selected_number=None,
                        version='11.13.18.05', max_pages=20, clock=time.monotonic):
    """Discover all exact matches and independently reread a unique/selected Event.

    core_get(endpoint, query, timeout=<seconds>) MUST use the active workflow's
    Core REST client, Framework 9, configured target/principal and read-only GET.
    Its timeout must be enforced; errors propagate, never become no-match.
    context contains origin, environment and principal established by that host.
    Reinvoke with selected_number after a user selection: search is repeated so
    old candidates are not treated as current. Results stay private/in memory.
    """
    query = title_query(title)
    if (not isinstance(context, dict) or any(not isinstance(context.get(k), str)
            or not context[k].strip() for k in ('origin', 'environment', 'principal'))
            or not callable(core_get) or type(max_pages) is not int or not 1 <= max_pages <= 20
            or not isinstance(version, str) or not re.fullmatch(r'\d+(?:\.\d+){3}', version)):
        _fail('EVENT_TITLE_CONTEXT', 'Require the current Core target/principal context and bounded reader.', 'input_validation')
    origin = context['origin']
    try:
        trusted = urlsplit(origin)
        trusted.port  # Validate port syntax before any Core request.
    except ValueError:
        _fail('EVENT_TITLE_CONTEXT', 'Require the exact configured HTTPS origin.', 'input_validation')
    if (trusted.scheme != 'https' or not trusted.hostname or trusted.username or trusted.password
            or trusted.path or trusted.query or trusted.fragment):
        _fail('EVENT_TITLE_CONTEXT', 'Require the exact configured HTTPS origin.', 'input_validation')
    try:
        root = describe['Resources'][ROOT]
        attrs = [a for a in root['attributes'] if a.get('name') == 'learningItemTitle']
        if (len(attrs) != 1 or attrs[0].get('queryable') is not True
                or not any(a.get('method') == 'GET' and not a.get('header')
                           for a in root['collection']['actions'])):
            raise ValueError()
    except (KeyError, TypeError, AttributeError, ValueError):
        _fail('EVENT_TITLE_METADATA', 'Current Events Describe must advertise queryable title and collection GET.')
    if selected_number is not None and (not isinstance(selected_number, str) or not selected_number.strip()):
        _fail('EVENT_TITLE_SELECTION', 'Select an exact number from the current Event candidates.', 'input_validation')
    path = '/hcmRestApi/resources/' + version + '/' + ROOT
    endpoint = origin + path
    started = clock()

    def remaining():
        left = 60 - (clock() - started)
        if left <= 0:
            _fail('EVENT_TITLE_TIMEOUT', 'Event lookup exceeded its time budget; resume with a fresh read.', 'process_timeout')
        return min(left, 15)

    def get(href, parameters):
        result = core_get(href, parameters, timeout=remaining())
        remaining()
        return result

    def pages(parameters):
        rows, ids, numbers, offset = [], set(), set(), 0
        for _ in range(max_pages):
            page = get(endpoint, {**parameters, 'limit': str(PAGE_SIZE), 'offset': str(offset)})
            page_items(page, offset, page_size=PAGE_SIZE)
            for row in page['items']:
                ident, number = event_identity(row)
                if ident in ids or number in numbers:
                    _fail('EVENT_TITLE_PAGINATION', 'Repeated Event identities make the collection inconclusive.')
                ids.add(ident); numbers.add(number); rows.append(deepcopy(row))
            if not page['hasMore']:
                return rows
            offset += page['count']
        _fail('EVENT_TITLE_PAGE_LIMIT', 'Event results exceed the page budget; refine the title or use an exact number.')

    matches = pages({'q': query})
    if any(row['learningItemTitle'] != title for row in matches):
        _fail('EVENT_TITLE_QUERY_MISMATCH', 'Title filtering returned non-exact results; do not select a similar Event.')
    result = {'status': 'not_found', 'complete': True, 'context': deepcopy(context),
              'candidates': [{k: row[k] for k in FIELDS if k in row} for row in matches],
              'observed_at': datetime.now(timezone.utc).isoformat(),
              'assignment_eligibility_verified': False}
    if selected_number is not None:
        chosen = [row for row in matches if row['learningItemNumber'] == selected_number]
        if len(chosen) != 1:
            _fail('EVENT_TITLE_SELECTION_CHANGED', 'The selected Event is absent from the fresh exact-title results; select again.')
    else:
        chosen = matches
    if not chosen:
        # Only no match visible to this principal: never global nonexistence,
        # authorization to create an Event, or a reason to broaden access.
        return result
    if len(chosen) != 1:
        result['status'] = 'needs_selection'
        return result
    candidate = chosen[0]
    ident, number = event_identity(candidate)
    # The Events owner's PrimaryKey finder uses the numeric ID. Comparing the
    # returned number as well avoids serializing custom numbers as finder code.
    exact = pages({'finder': 'PrimaryKey;learningItemId=' + ident})
    if len(exact) != 1 or event_identity(exact[0]) != (ident, number) or exact[0]['learningItemTitle'] != title:
        _fail('EVENT_TITLE_IDENTITY_CHANGED', 'The selected Event changed or could not be independently resolved.')
    item = get(self_link(exact[0], origin, path), {})
    if event_identity(item) != (ident, number) or item['learningItemTitle'] != title:
        _fail('EVENT_TITLE_IDENTITY_CHANGED', 'The current Event item does not match the selected title and identity.')
    result.update(status='resolved_identity', item=deepcopy(item))
    return result
