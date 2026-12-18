"""Receipt-bound verification of Course additions and preserved membership."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib

from catalog_access import binding, fingerprint
import course_association_contract as contract
import course_child_eligibility as children
import course_parent_create as parent
import course_parent_readback as load_owner

SOURCE = 'course_association_readback'


def bind_submission(request, baseline, preflight, receipt, validated_at, artifact_bytes):
    from course_write_preflight import validate_final
    if (preflight.get('host') != request['host'] or preflight.get('environment') != request['environment']
            or preflight.get('runID') != request['runbook_ref'] or preflight.get('archiveSha256') != request.get('artifact_sha256')
            or preflight.get('taskRouted') is not True or preflight.get('mappingComplete') is not True
            or hashlib.sha256(artifact_bytes).hexdigest() != request.get('artifact_sha256')
            or validate_final(request, baseline, artifact_bytes, load_owner.timestamp(validated_at))):
        raise ValueError('Exact approved association artifact and baseline required')
    result = {'source': SOURCE, 'binding': binding(request), 'baseline_fingerprint': fingerprint(baseline),
              'receipt': deepcopy(receipt), 'validated_at': validated_at}
    validate_submission(request, baseline, result)
    return result


def validate_submission(request, baseline, submission):
    from course_submission import SOURCE as SESSION_SOURCE, validate
    if submission.get('source') == SESSION_SOURCE:
        receipt = validate(request, submission, baseline)
        if contract.assess(request, baseline['association_execution'], baseline['child_eligibility'],
                          load_owner.timestamp(submission['validated_at']))['status'] != 'satisfied':
            raise ValueError('Association business evidence did not pass at validation')
        return receipt
    if (submission.get('source') != SOURCE or submission.get('binding') != binding(request)
            or submission.get('baseline_fingerprint') != fingerprint(baseline)
            or contract.assess(request, baseline['association_execution'], baseline['child_eligibility'],
                load_owner.timestamp(submission['validated_at']))['status'] != 'satisfied'):
        raise ValueError('Association submission or baseline changed')
    receipt = submission['receipt']
    children.item_id(receipt.get('RequestId'))
    if (receipt.get('archiveSha256') != request.get('artifact_sha256')
            or any(not isinstance(receipt.get(k), str) or not receipt[k].strip() for k in ('ContentId', 'dataSetName'))):
        raise ValueError('Exact association load receipt required')
    return receipt


def collect(request, baseline, submission, load, evidence, reads, now=None):
    result = {'source': SOURCE, 'binding': binding(request), 'submission_fingerprint': fingerprint(submission),
              'load_fingerprint': fingerprint(load), 'checked_at': (now or datetime.now(timezone.utc)).isoformat(),
              'course': None, 'activities': None, 'errors': []}
    try:
        receipt = validate_submission(request, baseline, submission)
        status = load_owner.validate_load(request, receipt, load, submission['validated_at'])
        from course_submission import SOURCE as SESSION_SOURCE
        from course_load_result import validate
        if submission.get('source') == SESSION_SOURCE and status not in ('Accepted', 'In Progress', 'Not available yet'):
            validate(request, submission, load, now)
        if status in ('Accepted', 'In Progress'):
            return result
        parent.require_reads(request, evidence, reads, now)
        course = children.resolve(reads, children.COURSES, contract.proposed_rows(request)[0]['learningItemNumber'])
        result['course'] = {k: course.get(k) for k in ('learningItemId', 'learningItemNumber', 'learningItemType', 'learningItemStatus')}
        import course_field_update as fields
        result['activities'] = fields.page_items(fields.pages(reads, fields.child_href(course, 'activities')))
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        result['errors'].append(str(exc))
    return result


def assess(request, baseline, submission, load, observed):
    result = {'outcome': 'ISSUES', 'identity': 'unverified', 'membership': 'unverified', 'additions': [],
              'errors': [], 'automaticRetry': False, 'recovery': 'Resume readback for this receipt; never replay successful associations'}
    try:
        receipt = validate_submission(request, baseline, submission)
        status = load_owner.validate_load(request, receipt, load, submission['validated_at'])
        result['load_status'] = status
        if status in ('Accepted', 'In Progress'):
            result['outcome'] = 'IN_PROGRESS'
            return result
        if (observed.get('source') != SOURCE or observed.get('binding') != binding(request)
                or observed.get('submission_fingerprint') != fingerprint(submission)
                or observed.get('load_fingerprint') != fingerprint(load)
                or load_owner.timestamp(observed['checked_at']) < load_owner.timestamp(load['observedAt'])):
            raise ValueError('Association readback does not match the retained receipt')
        old = baseline['child_eligibility']['membership']
        course = observed.get('course', {})
        if (children.item_id(course.get('learningItemId')) != children.item_id(old['learningItemId'])
                or course.get('learningItemNumber') != old['learningItemNumber'] or course.get('learningItemType') != 'ORA_COURSE'
                or course.get('learningItemStatus') != old['learningItemStatus']):
            raise ValueError('Course identity or lifecycle changed during association')
        result['identity'] = 'verified'
        members = observed['activities']
        numbers = [children.number(r.get('activityNumber')) for r in members]
        if len(numbers) != len(set(numbers)):
            raise ValueError('Duplicate current membership')
        old_members = old['activities']
        if set(old['activityNumbers']) != {r['activityNumber'] for r in old_members}:
            raise ValueError('Complete original membership identities required')
        for member in old_members:
            actual = [r for r in members if r['activityNumber'] == member['activityNumber']]
            if (len(actual) != 1 or not {'learningItemId', 'learningItemType'} <= member.keys()
                    or any(actual[0].get(k) != v for k, v in member.items())):
                raise ValueError('Existing membership was removed, replaced or changed')
        additions = contract.proposed_rows(request)
        expected = set(old['activityNumbers']) | {r['activityNumber'] for r in additions}
        if set(numbers) - expected:
            raise ValueError('Unexpected unapproved activity appeared')
        result['membership'] = 'preserved'
        for row in additions:
            number = row['activityNumber']
            candidate = next(c for c in baseline['child_eligibility']['candidates'] if c['intent']['activityNumber'] == number)
            actual = [r for r in members if r['activityNumber'] == number]
            good = False
            if len(actual) == 1:
                try:
                    from course_submission import SOURCE as SESSION_SOURCE
                    validator = (children.validate_session_membership_identity
                                 if submission.get('source') == SESSION_SOURCE else children.validate_membership_identity)
                    validator(actual[0], candidate['identity'], candidate['intent']['kind'])
                    good = True
                except ValueError:
                    pass
            result['additions'].append({'activityNumber': number, 'status': 'verified' if good else 'unverified'})
        result['errors'].extend(observed.get('errors', []))
        # Child-only loads have one counted row per approved addition.
        counts = [load.get(k) for k in ('total', 'loaded', 'failed')]
        valid_counts = all(type(v) is int and v >= 0 or isinstance(v, str) and v.isascii() and v.isdecimal() for v in counts)
        confirmed = (status == 'Succeeded' and type(load.get('providerExitCode')) is int and load['providerExitCode'] == 0
                     and valid_counts and tuple(map(int, counts)) == (len(additions), len(additions), 0))
        from course_submission import SOURCE as SESSION_SOURCE
        from course_load_result import completed
        if submission.get('source') == SESSION_SOURCE:
            confirmed = completed(request, submission, load)
        if confirmed and not result['errors'] and all(r['status'] == 'verified' for r in result['additions']):
            result.update(outcome='VERIFIED', recovery=None)
        else:
            result['outcome'] = 'PARTIAL_OR_UNCONFIRMED'
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        result['errors'].append(str(exc))
    return result
