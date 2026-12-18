"""Course-session readback at the approved calendar date; no write methods."""
from datetime import date
from urllib.parse import parse_qsl, urlsplit

import course_child_eligibility as children
import course_field_update as fields


def context(request):
    value = fields.effective_date(request)
    if value == 'current':
        return value
    if not isinstance(value, str) or date.fromisoformat(value).isoformat() != value:
        raise ValueError('Exact approved calendar date required for Course readback')
    return value


class DatedReads:
    """Keep finder, item and child reads in one explicit date context.

    The wrapped FoundationReads retains target/auth/path/budget enforcement.
    This is used only by versioned Course receipts; shared callers are unchanged.
    """
    def __init__(self, reads, effective_date):
        self.reads = reads
        self.effective_date = effective_date

    def __getattr__(self, name):
        if name in ('environment', 'host', 'runbook_ref'):
            return getattr(self.reads, name)
        raise AttributeError(name)

    def query(self, path, query):
        parsed = urlsplit(path)
        if not any(parsed.path == root or parsed.path.startswith(root + '/') for root in (children.COURSES, children.SPL, children.EVENTS)):
            raise ValueError('Dated readback is limited to the selected Course and its declared activity owners')
        values = [v for k, v in parse_qsl(parsed.query) if k == 'effectiveDate']
        if 'effectiveDate' in (query or {}):
            values.append(query['effectiveDate'])
        if any(v != self.effective_date for v in values):
            raise ValueError('Returned read context differs from the approved Course date')
        return {**(query or {}), 'effectiveDate': self.effective_date}

    def get(self, path, query=None):
        return self.reads.get(path, self.query(path, query))

    def pages(self, path, query=None):
        return self.reads.pages(path, self.query(path, query))


def for_submission(request, record, reads):
    from course_submission import SOURCE
    if (record.get('source') != SOURCE and not fields.cap_change.applies(request)) or context(request) == 'current':
        return reads
    return DatedReads(reads, context(request))
