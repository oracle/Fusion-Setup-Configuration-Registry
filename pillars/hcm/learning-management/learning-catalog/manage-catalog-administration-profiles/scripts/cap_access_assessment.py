"""Evaluate attributed CAP persona evidence; never execute checks or grant access.

Input must be sanitized observations from an authorized verification workflow.
This is a local evidence assessment, not authentication or permission preflight.
"""
from datetime import datetime, timezone
from urllib.parse import urlsplit

PERSONAS = {'implementer', 'contributor', 'noncontributor_admin', 'override_admin', 'learner'}
CHECKS = {'view_content', 'manage_content', 'select_person', 'load_data', 'enroll'}


def _origin(value):
    if not isinstance(value, str) or any(ord(c) <= 32 for c in value):
        raise ValueError('Explicit HTTPS target required')
    parsed = urlsplit(value)
    port = parsed.port  # Reject nonnumeric/out-of-range ports even in local evidence.
    if (parsed.scheme != 'https' or not parsed.hostname or parsed.username or parsed.password
            or parsed.path not in ('', '/') or parsed.query or parsed.fragment):
        raise ValueError('Explicit HTTPS origin required')
    host = parsed.hostname.lower()
    if ':' in host:
        host = '[' + host + ']'
    return 'https://' + host + (':' + str(port) if port not in (None, 443) else '')


def _reference(value):
    return (isinstance(value, str) and bool(value.strip()) and len(value) <= 512
            and not any(ord(c) < 32 for c in value))


def assess(cases, *, target, now=None, max_age_seconds=3600):
    """Compare explicit policy expectations with independent persona observations.

    No inferred allow/deny matrix: callers must cite the qualified policy per case.
    Missing, stale and cross-persona evidence cannot become a passing test.
    """
    target = _origin(target)
    now = now or datetime.now(timezone.utc)
    if now.tzinfo is None or type(max_age_seconds) is not int or not 1 <= max_age_seconds <= 86400:
        raise ValueError('Timezone-aware clock and bounded evidence age required')
    if not isinstance(cases, list) or not 1 <= len(cases) <= 100:
        raise ValueError('One to100 explicit persona cases required')
    results, ids = [], set()
    for case in cases:
        if not isinstance(case, dict):
            raise ValueError('Invalid persona case')
        cid = case.get('case_id')
        if not _reference(cid) or len(cid) > 80 or cid in ids:
            raise ValueError('Unique short case IDs required')
        ids.add(cid)
        if case.get('persona') not in PERSONAS or case.get('operation') not in CHECKS:
            raise ValueError('Unsupported persona or access check')
        if not _reference(case.get('persona_ref')):
            raise ValueError('Pseudonymous exact test-identity reference required')
        expected = case.get('expected')
        if not _reference(case.get('scope_ref')):
            raise ValueError('Exact profile/content scope reference required')
        if expected not in ('allowed', 'denied') or not _reference(case.get('policy_source')):
            raise ValueError('Explicit expected result and policy source required')
        evidence = case.get('observation')
        status, reason = 'pending', 'No observed persona result'
        if evidence is not None:
            if not isinstance(evidence, dict):
                raise ValueError('Invalid observation')
            if _origin(evidence.get('target')) != target:
                raise ValueError('Observation target mismatch')
            if evidence.get('persona') != case['persona'] or evidence.get('operation') != case['operation']:
                raise ValueError('Observation persona/operation mismatch')
            if evidence.get('persona_ref') != case['persona_ref']:
                raise ValueError('Observation test-identity mismatch')
            if evidence.get('scope_ref') != case['scope_ref']:
                raise ValueError('Observation profile/content scope mismatch')
            if evidence.get('identity_verified') is not True or not _reference(evidence.get('source')):
                reason = 'Independent identity and observation provenance required'
            else:
                try:
                    when = datetime.fromisoformat(evidence['observed_at'].replace('Z', '+00:00'))
                    age = (now - when).total_seconds()
                except (KeyError, TypeError, ValueError, AttributeError):
                    raise ValueError('Timezone-aware observation timestamp required') from None
                if not 0 <= age <= max_age_seconds:
                    reason = 'Observation expired or future-dated'
                elif evidence.get('basis') != 'observed_action':
                    reason = 'Actual scoped action evidence required; hints, membership and roles are not access tests'
                elif evidence.get('result') in ('allowed', 'denied'):
                    status = 'pass' if evidence['result'] == expected else 'fail'
                    reason = 'Attributed observation matches expectation' if status == 'pass' else 'Observed access differs from expectation'
                elif evidence.get('result') not in ('pending', 'unverified', 'error'):
                    raise ValueError('Unsupported observation result')
        attribution = {k: case[k] for k in ('persona_ref', 'scope_ref', 'policy_source')}
        if evidence and _reference(evidence.get('source')):
            attribution['observation_source'] = evidence['source']
            if isinstance(evidence.get('observed_at'), str):
                attribution['observed_at'] = evidence['observed_at']
            if evidence.get('result') in ('allowed','denied','pending','unverified','error'):
                attribution['observed_result'] = evidence['result']
            if evidence.get('basis') in ('observed_action', 'permission_hint', 'role_assignment', 'membership'):
                attribution['basis'] = evidence['basis']
        results.append({'case_id': cid, 'persona': case['persona'], 'operation': case['operation'],
                        'expected': expected, 'status': status, 'reason': reason,
                        'attribution': attribution})
    counts = {state: sum(r['status'] == state for r in results) for state in ('pass','fail','pending')}
    return {'status': 'fail' if counts['fail'] else 'pending' if counts['pending'] else 'pass',
            'target': target, 'cases': results, 'counts': counts,
            'evidence_origin': 'caller_attributed_not_independently_executed',
            'write_eligible': False, 'role_grant_executor': False,
            'limitations': ['Membership and role names alone do not establish effective access',
                            'CAP visibility does not establish learner enrollment',
                            'Assessment is not a substitute for operation readiness or approval']}


def assess_suite(cases, *, required_case_ids, target, now=None, max_age_seconds=3600):
    """Assess a predeclared matrix without allowing omitted cases to disappear.

    The caller supplies the qualified test plan's IDs, not a universal inferred
    allow/deny policy. This remains an offline comparison, never a live executor.
    """
    if (not isinstance(required_case_ids, list) or not 1 <= len(required_case_ids) <= 100
            or any(not _reference(cid) or len(cid) > 80 for cid in required_case_ids)
            or len(set(required_case_ids)) != len(required_case_ids)):
        raise ValueError('Unique bounded required case IDs from the test plan required')
    result = assess(cases, target=target, now=now, max_age_seconds=max_age_seconds)
    present = {case['case_id'] for case in result['cases']}
    if present - set(required_case_ids):
        raise ValueError('Observed cases outside the declared test matrix')
    missing = [cid for cid in required_case_ids if cid not in present]
    result.update(required_case_ids=list(required_case_ids), missing_case_ids=missing,
                  coverage_complete=not missing, assessment_scope='declared_cases_only')
    if missing and result['status'] != 'fail':
        result['status'] = 'pending'
    result['suite_complete'] = not missing and result['status'] == 'pass'
    return result
