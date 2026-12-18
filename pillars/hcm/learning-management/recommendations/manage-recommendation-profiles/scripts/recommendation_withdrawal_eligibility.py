"""Pure current-status eligibility; no reason selection or action authorization.

Use exact recommendation status codes. Display labels, numeric ranks and generic
terminal/nonterminal classifications cannot widen the New/Read allowlist.
"""
from types import MappingProxyType

STATUS_MEANINGS = MappingProxyType({
    'ORA_WLF_RECOM_STATUS_NEW': 'New',
    'ORA_WLF_RECOM_STATUS_READ': 'Read',
    'ORA_WLF_RECOM_STATUS_ENGAGED': 'Engaged',
    'ORA_WLF_RECOM_STATUS_NOT_INTR': 'Not Interested',
    'ORA_WLF_RECOM_STATUS_WITHDRAWN': 'Withdrawn',
    'ORA_WLF_RECOM_STATUS_IN_VIEW': 'InView',
    'ORA_WLF_RECOM_STATUS_VIEWED': 'Viewed',
})
ALLOWED = frozenset({'ORA_WLF_RECOM_STATUS_NEW', 'ORA_WLF_RECOM_STATUS_READ'})
WITHDRAWN = 'ORA_WLF_RECOM_STATUS_WITHDRAWN'


def assess(status_code):
    """Classify supplied status without treating the snapshot as live evidence."""
    meaning = STATUS_MEANINGS.get(status_code) if isinstance(status_code, str) else None
    if meaning is None:
        status, message = 'unrecognized', 'Unknown, missing or non-code status; no label translation permitted'
    elif status_code in ALLOWED:
        status, message = 'eligible', 'Exact New/Read code; reason, freshness and protected execution gates remain separate'
    elif status_code == WITHDRAWN:
        status, message = 'already_withdrawn', 'Already withdrawn; no further withdrawal action'
    else:
        status, message = 'ineligible', 'Only exact New/Read codes are eligible, regardless of other state classifications'
    return {'status': status, 'eligible': status == 'eligible', 'statusMeaning': meaning,
            'message': message, 'liveReady': False}
