"""Selective refresh planning; existing template and DFF bindings are preserved."""
from datetime import datetime, timezone
from pathlib import Path

import foundation_assessment as foundation

def refresh_plan(context, assessment, root, *, now=None, affected=()):
    """Return only missing, expired, changed or explicitly affected observations."""
    foundation.identity(assessment, context)
    now = now or datetime.now(timezone.utc)
    cutoff = foundation.timestamp(context['observedAfter'])
    refresh = []
    for row in context['rows']:
        for req in row['requirements']:
            matches = [o for o in assessment['observations'] if o['dependency'] == req['dependency']
                       and o['scope'] == req['scope'] and row['rowId'] in o['rowIds']]
            reason = None
            if len(matches) != 1:
                reason = 'missing_or_duplicate'
            else:
                obs = matches[0]
                if obs['target'] != context['target'] or obs['dependency'] in affected:
                    reason = 'affected'
                else:
                    stamp = foundation.timestamp(obs['observedAt'])
                    if stamp < cutoff or stamp > now or (now - stamp).total_seconds() > 3600:
                        reason = 'expired'
                    else:
                        try:
                            foundation.verify_evidence(obs['evidenceRefs'], Path(root).resolve())
                        except (ValueError, OSError):
                            reason = 'evidence_changed'
            if reason:
                refresh.append({'rowId': row['rowId'], 'dependency': req['dependency'],
                                'scope': req['scope'], 'reason': reason})
    return refresh
