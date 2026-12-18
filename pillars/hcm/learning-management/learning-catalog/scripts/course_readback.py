"""Independent Course verification for accepted live-session receipts."""
from copy import deepcopy
from datetime import datetime, timezone

from catalog_access import binding, fingerprint
import course_submission as submission
import course_load_result as result
import course_parent_readback as parent
import course_field_readback as fields
import course_association_readback as association
import course_combined_readback as combined
import course_parent_create as access
import course_child_eligibility as children
import course_field_update as field_contract
import course_read_context as read_context


def collect(request, facts, record, load, evidence, reads, now=None):
    base = submission.baseline(request, facts)
    submission.validate(request, record, base)
    selected = record['mode']
    if selected in ('create', 'update', 'association'):
        owner = {'create': parent, 'update': fields, 'association': association}[selected]
        return owner.collect(request, base, record, load, evidence, reads, now)
    observed = {'source': 'course_readback.collect', 'binding': binding(request),
                'submission_fingerprint': fingerprint(record), 'load_fingerprint': fingerprint(load),
                'checked_at': (now or datetime.now(timezone.utc)).isoformat(), 'errors': []}
    try:
        result.validate(request, record, load, now)
        if load['status'] in ('Accepted', 'In Progress', 'Not available yet'):
            return observed
        if selected == 'combined':
            observed['combined'] = combined.collect(request, evidence, reads, now)
        else:
            access.require_reads(request, evidence, reads, now)
            reads = read_context.for_submission(request, record, reads)
            observed['effective_date_context'] = read_context.context(request)
            item = children.resolve(reads, children.COURSES, request['object_key'])
            observed['course'] = {k: deepcopy(v) for k, v in item.items() if k != 'links'}
            observed['activities'] = field_contract.page_items(field_contract.pages(reads, field_contract.child_href(item, 'activities')))
            observed['owners'] = [children.identity(children.resolve(reads, o['resource'], o['identity']['learningItemNumber']),
                                    kind=o['kind'], for_add=False) for o in base['options']]
    except (ValueError, KeyError, TypeError, AttributeError):
        observed['errors'].append('Receipt-bound Course readback is incomplete')
    return observed


def _assess(request, facts, record, load, observed, now=None):
    answer = {'outcome': 'ISSUES', 'errors': [], 'automaticRetry': False}
    try:
        base = submission.baseline(request, facts)
        submission.validate(request, record, base)
        parent.validate_load(request, record['receipt'], load, record['accepted_at'])
        if load['status'] in ('Accepted', 'In Progress', 'Not available yet'):
            return {**answer, 'outcome': 'IN_PROGRESS'}
        result.validate(request, record, load, now)
        selected = record['mode']
        if selected in ('create', 'update', 'association'):
            owner = {'create': parent, 'update': fields, 'association': association}[selected]
            return owner.assess(request, base, record, load, observed)
        if (observed.get('source') != 'course_readback.collect' or observed.get('binding') != binding(request)
                or observed.get('submission_fingerprint') != fingerprint(record)
                or observed.get('load_fingerprint') != fingerprint(load)
                or parent.timestamp(observed['checked_at']) < parent.timestamp(load['observedAt']) or observed.get('errors')):
            raise ValueError('Readback does not match the accepted submission')
        complete = result.completed(request, record, load, now)
        if selected == 'combined':
            partial = result.reconciliation_candidate(request, record, load, now)
            report = combined.assess(request, facts['child_eligibility'], observed['combined'],
                                    load['status'] if complete or partial else 'Unconfirmed',
                                    session=True, batch_reconciliation=partial)
            if record.get('batch_context'):
                report['load_outcome'] = {'status': load['status'], 'confirmed': complete}
            return report
        before, after = base['preserved_fields'], observed['course']
        if observed.get('effective_date_context') != read_context.context(request):
            raise ValueError('Activation readback date context differs from the approved request')
        from course_baseline import validate as validate_baseline
        validate_baseline(before, base.get('preservation_contract'), field_contract.LEGACY_PRESERVE)
        if base.get('preservation_complete') is not True:
            raise ValueError('Complete activation preservation baseline required')
        if not complete or after.get('learningItemStatus') != 'ORA_ACTIVE':
            raise ValueError('Successful activation is not established')
        if any(k not in after or not fields.equal(k, v, after[k]) for k, v in before.items()
               if k != 'learningItemStatus'):
            raise ValueError('Activation changed Course identity or preserved fields')
        members = observed['activities']
        if len(members) != len(base['options']) or {m['activityNumber'] for m in members} != set(base['activityNumbers']):
            raise ValueError('Activation membership differs')
        for option in base['options']:
            expected = option['identity']
            matches = [m for m in members if m['activityNumber'] == expected['learningItemNumber']]
            if len(matches) != 1:
                raise ValueError('Activation member is missing or repeated')
            children.validate_session_membership_identity(matches[0], expected, option['kind'])
            if 'preservation_contract' in base and expected not in observed.get('owners', []):
                raise ValueError('Activation changed child identity/status or owner readback is missing')
        return {**answer, 'outcome': 'VERIFIED', 'identity': 'verified', 'status': 'ORA_ACTIVE', 'membership': 'preserved'}
    except (ValueError, KeyError, TypeError, AttributeError):
        answer['errors'].append('Course load, baseline or independent readback is incomplete; reconcile without replay')
        return answer


def assess(request, facts, record, load, observed, now=None):
    report = _assess(request, facts, record, load, observed, now)
    if record.get('batch_context'):
        report.update(binding=binding(request), submission_fingerprint=fingerprint(record))
    return report
