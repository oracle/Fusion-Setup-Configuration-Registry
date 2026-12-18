"""Receipt-bound specialist search verification; never discovers mutation identity."""
from datetime import datetime, timezone
import time

from catalog_access import binding, fingerprint
from course_parent_create import require_reads
from course_child_eligibility import item_id, number
from course_submission import validate
from self_paced_search import search_page, PAGE_SIZE, MAX_PAGES, SECONDS


def identity(verification):
    if verification.get('outcome') != 'VERIFIED' or verification.get('errors'):
        raise ValueError('CRS-SEARCH: independent Course creation verification required')
    value = verification.get('identity_resolution', verification.get('course', {}))
    if value.get('status') not in ('resolved', 'verified'):
        raise ValueError('CRS-SEARCH: authoritative created Course identity required')
    return {'id': item_id(value.get('id')), 'number': number(value.get('number'))}


def collect(request, submission, verification, envelope, reads, now=None, *,
            page_reader=search_page, clock=time.monotonic):
    validate(request, submission)
    expected = identity(verification)
    result = {'source': 'course_search.collect', 'binding': binding(request),
              'submission_fingerprint': fingerprint(submission),
              'verification_fingerprint': fingerprint(verification), 'identity': expected,
              'checked_at': (now or datetime.now(timezone.utc)).isoformat(),
              'expires_at': envelope.get('expires_at'),
              'status': 'unverified', 'complete': False, 'absence_proven': False,
              'pages': [], 'errors': []}
    try:
        require_reads(request, envelope, reads, now)
        title = request['inputs']['learningItemTitle']
        started, seen, total, matched = clock(), set(), None, False
        for index in range(MAX_PAGES):
            remaining = SECONDS - (clock() - started)
            if remaining <= 0:
                raise ValueError('Search deadline reached')
            offset = index * PAGE_SIZE
            page = page_reader(reads, title, offset, remaining)
            rows, count, more = page.get('items'), page.get('count'), page.get('hasMore')
            reported = page.get('totalResults')
            if (clock() - started >= SECONDS or not isinstance(rows, list)
                    or type(count) is not int or count != len(rows) or count > PAGE_SIZE
                    or type(page.get('offset')) is not int or page['offset'] != offset
                    or type(page.get('limit')) is not int or page['limit'] != PAGE_SIZE
                    or type(more) is not bool or more and count != PAGE_SIZE
                    or type(reported) is not int or reported < offset + count
                    or total is not None and reported != total
                    or not more and reported != offset + count):
                raise ValueError('Incomplete search pages')
            total = reported
            for row in rows:
                key, num = item_id(row.get('learningItemId')), number(row.get('learningItemNumber'))
                if key in seen:
                    raise ValueError('Repeated search identity')
                seen.add(key)
                if key == expected['id'] or num == expected['number']:
                    if key != expected['id'] or num != expected['number'] or row.get('learningItemTitle') != title:
                        raise ValueError('Conflicting indexed Course identity')
                    matched = True
            result['pages'].append({'offset': offset, 'count': count, 'hasMore': more})
            if not more:
                result.update(complete=True, status='searchable' if matched else 'search_pending')
                return result
        raise ValueError('Search page budget reached')
    except (ValueError, KeyError, TypeError, AttributeError):
        # Search failures never prove absence or authorize an indexing fallback.
        result['errors'].append('Specialist search is incomplete or unavailable; check access, filters and indexing configuration')
        return result
