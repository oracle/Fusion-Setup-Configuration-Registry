"""Exact read-only Event parent/activity identities; no mutation workflow imports."""
from urllib.parse import urlsplit, unquote
from community_create_resolver import VERSION
ROOT = f'/hcmRestApi/resources/{VERSION}/learningEvents'

def activity_link(row):
    # Accept Framework v9 and legacy links, deduplicate identical links,
    # and require the exact unfiltered parent activities collection.
    try:
        links=row.get('links',[])+row.get('@context',{}).get('links',[])
        found={v.get('href') for v in links if isinstance(v,dict) and v.get('rel')=='child' and v.get('name')=='activities'}
        if len(found)!=1 or not isinstance(next(iter(found)),str):
            raise ValueError('One exact owner activities link required')
        href=next(iter(found))
        parsed=urlsplit(href)
        number=row.get('learningItemNumber')
        if (not isinstance(number,str) or not number
                or unquote(parsed.path)!=ROOT+'/'+number+'/child/activities'
                or parsed.query or parsed.fragment):
            raise ValueError('Activities link does not identify the exact unfiltered parent')
        return href
    except (ValueError, TypeError, AttributeError) as error:
        raise ValueError('EVT-READBACK: one owner-scoped activities link is required') from error


def read_event(reads, number):
    rows = reads.pages(ROOT, {'finder': 'findByLearningItemNumber;learningItemNumber=' + number})
    if len(rows) != 1 or rows[0].get('learningItemNumber') != number:
        raise ValueError('EVT-IDENTITY: one exact persisted Event is required')
    row = rows[0]
    return row, reads.pages(activity_link(row))
