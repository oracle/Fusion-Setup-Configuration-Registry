"""Qualified read-only SPL projections; never changes intent or retained evidence.

Owner findings qualify the source/deployment and content association for language
projection comparisons. These findings are evidence, not grants. DFF row splits
use the ordinary preservation rule without a separate date qualification.
"""
from copy import deepcopy
from datetime import date, datetime, timezone, timedelta
import re

from catalog_access import binding, fingerprint, validate_envelope
from course_parent_readback import timestamp
import self_paced_fields as fields

LANGUAGE = 'content.sourceSupportedLanguages'
DFF_DATE = 'learningItemDFF.EffectiveStartDate'
LANGUAGE_CONTRACT = 'references/derived-readback-contract.md#language-projection'


def language_content(request, snapshot):
    """Use the operation's existing content contract, never loosen its identity."""
    if request.get('operation') == 'deactivate':
        from self_paced_existing_content import ready
        return ready(snapshot)
    import self_paced_state as state
    return state.content_ready(snapshot)


def language_finding(request, before, *, observed=None, submission=None, now=None):
    """Evaluate the shipped source contract against exact independent snapshots.

    Unsupported content/impact stays on the strict comparison path. Never renew
    a supplied finding or infer qualification from the duplicate string alone.
    """
    import self_paced_state as state
    if request.get('operation') not in ('update', 'activate', 'deactivate'):
        return None
    now = now or datetime.now(timezone.utc)
    snapshot = observed if observed is not None else before
    expires = min(now + timedelta(minutes=15), timestamp(snapshot['checked_at']) + timedelta(minutes=15))
    try:
        child = language_content(request, before)
        registration = before['loaderContract']['registration_contract']['fingerprint']
        evidence = {'binding': binding(request), 'checked_at': now.isoformat(), 'expires_at': expires.isoformat(),
            'provider': fields.PROVIDER, 'source': 'reviewed_owner_evaluation', 'qualification_contract': 1,
            'report_reference': LANGUAGE_CONTRACT, 'baseline_fingerprint': state.baseline_digest(before),
            'rules': {LANGUAGE: {'result': 'pass', 'evidence_ref': LANGUAGE_CONTRACT,
                'parent_id': str(before['parent']['learningItemId']), 'content_id': str(child['contentId']),
                'association': 'same_parent_content', 'checks': {
                    'source_contract': {'result': 'pass', 'evidence_ref': LANGUAGE_CONTRACT},
                    'deployment_contract': {'result': 'pass', 'evidence_ref': 'registration:' + registration},
                    'association_contract': {'result': 'pass', 'evidence_ref': 'snapshot:' + state.baseline_digest(snapshot)}}}}}
        if observed is not None:
            evidence.update(submission_fingerprint=fingerprint(submission),
                            observation_fingerprint=state.baseline_digest(observed))
        QualifiedEffects(request, before, evidence, now, observed=observed, submission=submission).language_projection(state.proposed(request))
        return evidence
    except (ValueError, KeyError, TypeError, AttributeError):
        return None


def dff_row_split(request, before, rows, current):
    """Allow only a dated row's start to advance; preserve all original evidence."""
    if request.get('operation') not in ('update', 'activate', 'deactivate') or not rows and not current:
        return rows, None
    if len(rows) != 1 or len(current) != 1:
        raise ValueError('SPL-DFF: one complete before/after row required')
    left, right = rows[0], current[0]
    parent_id = str(before['parent']['learningItemId'])
    try:
        values = (left['EffectiveStartDate'], left['EffectiveEndDate'], right['EffectiveStartDate'])
        if any(not isinstance(v, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', v) for v in values):
            raise ValueError('Invalid ISO calendar date')
        start, end, new_start = (date.fromisoformat(v) for v in values)
    except (KeyError, TypeError, ValueError):
        raise ValueError('SPL-DFF: valid row dates required') from None
    if (str(left.get('LearningItemId')) != parent_id or str(right.get('LearningItemId')) != parent_id
            or not left.get('LearningItemType') or right.get('LearningItemType') != left['LearningItemType']
            or not start <= new_start <= end or right.get('EffectiveEndDate') != left['EffectiveEndDate']):
        raise ValueError('SPL-DFF: identity, type or effective range changed')
    if left['EffectiveStartDate'] == right['EffectiveStartDate']:
        return rows, None
    expected = deepcopy(rows)
    expected[0]['EffectiveStartDate'] = right['EffectiveStartDate']
    return expected, {'field': DFF_DATE, 'before': left['EffectiveStartDate'], 'after': right['EffectiveStartDate'],
        'source': 'references/derived-readback-contract.md#dff-row-splits',
        'diagnostic': 'Expected DFF row split during main-item update; all other values compared unchanged'}


def observed_languages(value):
    """Allow multiplicity only in this derived output, never in scalar input."""
    if not isinstance(value, str):
        raise ValueError('SPL-DERIVED: missing content language projection')
    codes = [s.strip() for s in value.split(',')]
    if not codes or any(not re.fullmatch(r'[A-Za-z0-9_-]+', s) for s in codes):
        raise ValueError('SPL-DERIVED: malformed content language projection')
    return sorted(set(codes))


class QualifiedEffects:
    def __init__(self, request, before, evidence, now=None, *, observed=None, submission=None):
        import self_paced_state as state
        self.request, self.before, self.observed = request, before, observed
        self.evidence = evidence
        self.rules = evidence.get('rules', {}) if isinstance(evidence, dict) else {}
        if (not validate_envelope(request, evidence, now)
                or evidence.get('provider') != fields.PROVIDER
                or evidence.get('source') != 'reviewed_owner_evaluation'
                or evidence.get('qualification_contract') != 1
                or not evidence.get('report_reference')
                or evidence.get('baseline_fingerprint') != state.baseline_digest(before)
                or not isinstance(self.rules, dict) or not self.rules
                or not self.rules.keys() <= {LANGUAGE, DFF_DATE}
                or request['operation'] not in ('activate', 'update', 'deactivate')):
            raise ValueError('SPL-DERIVED: fresh exact baseline/source qualification required')
        if observed is not None:
            if (submission is None or evidence.get('submission_fingerprint') != fingerprint(submission)
                    or evidence.get('observation_fingerprint') != state.baseline_digest(observed)
                    or timestamp(evidence['checked_at']) < timestamp(observed['checked_at'])):
                raise ValueError('SPL-DERIVED: qualification must bind the accepted receipt and post-load observation')
        elif DFF_DATE in self.rules:
            raise ValueError('SPL-DERIVED: effective-row exception requires post-load evidence')
        for name, rule in self.rules.items():
            required = ('source_contract', 'deployment_contract',
                        'association_contract' if name == LANGUAGE else 'effective_date_contract')
            checks = rule.get('checks', {}) if isinstance(rule, dict) else {}
            if (not isinstance(rule, dict) or rule.get('result') != 'pass'
                    or not rule.get('evidence_ref') or not isinstance(checks, dict)
                    or any(not isinstance(checks.get(k), dict) or checks[k].get('result') != 'pass'
                           or not checks[k].get('evidence_ref') for k in required)):
                raise ValueError('SPL-DERIVED: incomplete qualified rule: ' + name)

    def language_projection(self, payload):
        import self_paced_state as state
        if LANGUAGE not in self.rules:
            return None
        rule = self.rules[LANGUAGE]
        before = language_content(self.request, self.before)
        parent = self.before['parent']
        if (str(rule.get('content_id')) != str(before['contentId'])
                or str(rule.get('parent_id')) != str(parent['learningItemId'])
                or rule.get('association') != 'same_parent_content'
                or observed_languages(before.get('sourceSupportedLanguages'))
                   != fields.languages(parent.get(fields.LANGUAGES))):
            raise ValueError('SPL-DERIVED: exact parent-matching preserved content association required')
        for snapshot in (self.before, self.observed):
            if snapshot is None:
                continue
            metrics = state.page_items(snapshot['collections']['metrics'])
            if self.request.get('operation') == 'deactivate':
                # The projection joins language/effective rows, independent of
                # learner usage. Its normalization is not processing proof.
                state.deactivation.impact_summary(snapshot)
            elif (len(metrics) != 1 or str(metrics[0].get('learningItemId')) != str(parent['learningItemId'])
                    or any(fields.number(metrics[0][k]) for k in state.METRICS)
                    or state.page_items(snapshot['collections']['whereUsed'])):
                raise ValueError('SPL-DERIVED: this qualified projection requires complete zero-impact evidence')
        expected = payload.get(fields.LANGUAGES, parent[fields.LANGUAGES])
        fields.languages(expected)  # Input/parent values retain duplicate rejection.
        result = {'field': LANGUAGE, 'before': before['sourceSupportedLanguages'], 'after': expected,
                  'source': rule['evidence_ref'], 'qualification': self.evidence['report_reference']}
        if self.observed is not None:
            current = language_content(self.request, self.observed)
            if (str(current['contentId']) != str(before['contentId'])
                    or str(self.observed['parent']['learningItemId']) != str(parent['learningItemId'])
                    or fields.languages(self.observed['parent'].get(fields.LANGUAGES)) != fields.languages(expected)
                    or observed_languages(current.get('sourceSupportedLanguages')) != fields.languages(expected)):
                raise ValueError('SPL-DERIVED: content identity or exact approved language set changed')
            result['after'] = current['sourceSupportedLanguages']
            result['diagnostic'] = 'Derived content language output compared as a set; raw multiplicity retained'
        return result

    def dff_expected(self, rows, current):
        """Compatibility entrypoint; row splits no longer need date attestations."""
        return dff_row_split(self.request, self.before, rows, current)
