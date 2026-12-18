"""Read-only course discovery for Event intake; results never authorize linkage."""
import time
from copy import deepcopy

from community_create_resolver import resource
from course_child_eligibility import COURSES

FIELDS = ('learningItemId', 'learningItemNumber', 'learningItemTitle',
          'learningItemType', 'learningItemStatus')

COURSE_QUESTION = ('Which course would you like to link? Enter the course name '
                   'or part of its name, or say "List all courses". '
                   'I\'ll show 10 courses per page.')


def dialogue_page(candidates, page=1):
    """Display one page of a complete retained discovery result; no new reads."""
    if not isinstance(candidates, list):
        raise ValueError('Supply the complete course discovery results')
    pages = max(1, (len(candidates) + 9) // 10)
    if type(page) is not int or not 1 <= page <= pages:
        raise ValueError('Course page is out of range')
    start = (page - 1) * 10
    choices = [{'selection': start + i + 1, **deepcopy(row)}
               for i, row in enumerate(candidates[start:start + 10])]
    navigation = []
    if page > 1:
        navigation.append('Previous')
    if page < pages:
        navigation.append('Next')
    question = ('Choose a course by its displayed selection number or course number. '
                'You can also enter another name or part of a name, or say "List all courses".')
    if not candidates:
        question = ('No matching active courses were found. Enter another course name '
                    'or part of a name, or say "List all courses".')
    return {'page': page, 'pages': pages, 'total': len(candidates),
            'choices': choices, 'navigation': navigation, 'question': question}


def discover(reads, text=None, *, clock=time.monotonic):
    """List accessible Active courses, optionally matching a title substring.

    Use the Course owner's GET reader. Filtering locally avoids inventing a
    server-side contains query. Fail on incomplete pages instead of calling a
    truncated listing all available courses. Exact owner validation still follows
    the user's selection, including current access and linkage qualification.
    """
    if text is not None and (not isinstance(text, str) or not text.strip()):
        raise ValueError('Supply part of a course name, or omit it to list courses')
    description = resource(reads.get(COURSES + '/describe'), 'learningCourses')
    if not any(a.get('method') == 'GET' and not a.get('header')
               for a in description.get('collection', {}).get('actions', [])):
        raise ValueError('Current Course metadata does not advertise collection GET')
    started, offset, seen, matches = clock(), 0, set(), []
    needle = text.strip().casefold() if text is not None else None
    for _ in range(20):
        if clock() - started >= 30:
            raise ValueError('Course discovery timed out; listing is incomplete')
        page = reads.get(COURSES, {'fields': ','.join(FIELDS), 'onlyData': 'true',
                                  'limit': '100', 'offset': str(offset)})
        if clock() - started >= 30:
            raise ValueError('Course discovery timed out; listing is incomplete')
        if (not isinstance(page, dict) or not isinstance(page.get('items'), list)
                or type(page.get('hasMore')) is not bool
                or type(page.get('offset')) is not int or page['offset'] != offset
                or type(page.get('count')) is not int or page['count'] != len(page['items'])
                or type(page.get('limit')) is not int or page['limit'] != 100
                or not 0 <= page['count'] <= 100
                or page['hasMore'] and not page['count']):
            raise ValueError('Course discovery returned incomplete paging metadata')
        for row in page['items']:
            if (not isinstance(row, dict) or any(row.get(k) in (None, '') for k in FIELDS)
                    or not isinstance(row['learningItemTitle'], str)
                    or row['learningItemType'] != 'ORA_COURSE'):
                raise ValueError('Course discovery returned incomplete course identity')
            identity = (str(row['learningItemId']), str(row['learningItemNumber']))
            if any(identity[i] == previous[i] for previous in seen for i in (0, 1)):
                raise ValueError('Course discovery repeated a course; refresh the listing')
            seen.add(identity)
            if row['learningItemStatus'] == 'ORA_ACTIVE' and (
                    needle is None or needle in row['learningItemTitle'].casefold()):
                matches.append({k: row[k] for k in FIELDS})
        offset += page['count']
        if not page['hasMore']:
            return matches
    raise ValueError('Course discovery page limit reached; listing is incomplete')
