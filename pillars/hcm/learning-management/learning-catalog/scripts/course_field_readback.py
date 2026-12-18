"""Independent readback of one approved sparse Course PATCH; never replay."""
from copy import deepcopy
from datetime import datetime, timezone
import hashlib

from catalog_access import binding, fingerprint
import course_field_update as fields
import course_parent_readback as load_owner
import course_parent_create as parent
import course_child_eligibility as children
import course_read_context as read_context

SOURCE = 'course_field_readback.collect'
SUBMISSION_SOURCE = 'course_field_readback.bind_submission'


def bind_submission(request, baseline, preflight, receipt, validated_at, artifact_bytes):
    from course_write_preflight import validate_final
    if (preflight.get('host') != request['host'] or preflight.get('environment') != request['environment']
            or preflight.get('runID') != request['runbook_ref'] or preflight.get('archiveSha256') != request.get('artifact_sha256')
            or preflight.get('taskRouted') is not True or preflight.get('mappingComplete') is not True
            or hashlib.sha256(artifact_bytes).hexdigest() != request.get('artifact_sha256')
            or validate_final(request, {'field_update_snapshot': baseline}, artifact_bytes, load_owner.timestamp(validated_at))):
        raise ValueError('Retain exact approved sparse PATCH artifact, target and baseline')
    submission = {'source': SUBMISSION_SOURCE, 'binding': binding(request), 'validated_at': validated_at,
                  'baseline_fingerprint': fingerprint(baseline), 'receipt': deepcopy(receipt),
                  'archive_sha256': request['artifact_sha256']}
    validate_submission(request, baseline, submission)
    return submission


def validate_submission(request, baseline, submission):
    from course_submission import SOURCE as SESSION_SOURCE, validate
    if submission.get('source') == SESSION_SOURCE:
        receipt = validate(request, submission, baseline)
        if fields.assess(request, baseline, load_owner.timestamp(submission['validated_at']))['status'] != 'satisfied':
            raise ValueError('Field business evidence did not pass at validation')
        return receipt
    fields.proposed(request, baseline.get('course'))
    if (submission.get('source') != SUBMISSION_SOURCE or submission.get('binding') != binding(request)
            or submission.get('baseline_fingerprint') != fingerprint(baseline)
            or submission.get('archive_sha256') != request.get('artifact_sha256')
            or fields.assess(request, baseline, load_owner.timestamp(submission['validated_at']))['status'] != 'satisfied'):
        raise ValueError('Submission, immutable artifact or baseline differs from the approved update')
    receipt = submission['receipt']
    children.item_id(receipt.get('RequestId'))
    if (receipt.get('archiveSha256') != request.get('artifact_sha256')
            or any(not isinstance(receipt.get(k), str) or not receipt[k].strip() for k in ('ContentId', 'dataSetName'))):
        raise ValueError('Accepted receipt must identify the exact approved archive and load')
    return receipt


def collect(request, baseline, submission, load, evidence, reads, now=None):
    observed = {'source': SOURCE, 'binding': binding(request), 'submission_fingerprint': fingerprint(submission),
                'load_fingerprint': fingerprint(load), 'checked_at': (now or datetime.now(timezone.utc)).isoformat(),
                'course': None, 'collections': {}, 'errors': []}
    try:
        receipt = validate_submission(request, baseline, submission)
        load_owner.validate_load(request, receipt, load, submission['validated_at'])
        from course_submission import SOURCE as SESSION_SOURCE
        from course_load_result import completed
        if submission.get('source') == SESSION_SOURCE and not completed(request, submission, load, now):
            return observed
        if submission.get('source') != SESSION_SOURCE and not load_owner.succeeded(load):
            return observed
        parent.require_reads(request, evidence, reads, now)
        reads = read_context.for_submission(request, submission, reads)
        if submission.get('source') == SESSION_SOURCE or fields.cap_change.applies(request):
            observed['effective_date_context'] = read_context.context(request)
        course = children.resolve(reads, children.COURSES, fields.proposed(request, baseline['course'])['learningItemNumber'])
        if children.item_id(course.get('learningItemId')) != children.item_id(request['object_id']):
            raise ValueError('Independent finder/item ID differs from approved Course')
        observed['course'] = {k: deepcopy(course[k]) for k in baseline['course'] if k in course}
        observed['derived_plain_text'] = course.get('learningItemDescription')
        for name in ('activities', 'whereUsed', 'changeRequests', 'metrics'):
            keys = ('learningItemId', *fields.METRICS) if name == 'metrics' else None
            observed['collections'][name] = fields.pages(reads, fields.child_href(course, name), keys)
    except (ValueError, fields.ResolutionError, KeyError, TypeError, AttributeError) as exc:
        observed['errors'].append(str(exc))
    return observed


def equal(field, expected, actual):
    if field in fields.checker.NUMERIC_FIELDS and expected is not None and actual is not None:
        try:
            return fields.checker.integer_value(expected) == fields.checker.integer_value(actual)
        except ValueError:
            return False
    return fields.extended.equivalent(field, expected, actual)


def assess(request, baseline, submission, load, observed):
    result = {'outcome': 'ISSUES', 'load_outcome': {'status': 'Unknown', 'confirmed': False},
              'identity_verification': {'status': 'unresolved'}, 'changed_field_verification': {'status': 'unverified', 'differences': []},
              'unchanged_field_verification': {'status': 'unverified', 'differences': []},
              'impact_verification': 'unverified', 'errors': [], 'automaticRetry': False,
              'recovery': 'Resume readback against the retained submission; never replay PATCH automatically'}
    try:
        payload = fields.proposed(request, baseline.get('course'))
        result['access_effects'] = fields.private_cap.effects(request, baseline.get('course', {}))
        receipt = validate_submission(request, baseline, submission)
        result.update(binding=binding(request), submission_fingerprint=fingerprint(submission))
        if fields.private_cap.private(baseline.get('course')):
            result['audience_preservation'] = deepcopy(baseline['private_cap_qualification'])
        status = load_owner.validate_load(request, receipt, load, submission['validated_at'])
        from course_submission import SOURCE as SESSION_SOURCE
        from course_load_result import completed
        if submission.get('source') == SESSION_SOURCE and not completed(request, submission, load):
            result['outcome'] = 'IN_PROGRESS' if status in ('Accepted', 'In Progress', 'Not available yet') else 'ISSUES'
            result['errors'].append('Complete receipt-bound loader processing and diagnostics are required')
            return result
        load_complete = (completed(request, submission, load) if submission.get('source') == SESSION_SOURCE
                         else load_owner.succeeded(load))
        result['load_outcome'] = {'status': status, 'confirmed': load_complete,
                                  **{k: load.get(k) for k in ('total', 'loaded', 'failed')}}
        if status in ('Accepted', 'In Progress'):
            result['outcome'] = 'IN_PROGRESS'
            return result
        if not load_complete:
            raise ValueError('Success for exactly one approved PATCH is not established')
        if (observed.get('source') != SOURCE or observed.get('binding') != binding(request)
                or observed.get('submission_fingerprint') != fingerprint(submission)
                or observed.get('load_fingerprint') != fingerprint(load)
                or load_owner.timestamp(observed['checked_at']) < load_owner.timestamp(load['observedAt'])):
            raise ValueError('Readback differs from the successful approved submission')
        result['errors'].extend(observed.get('errors', []))
        if ((submission.get('source') == SESSION_SOURCE or fields.cap_change.applies(request))
                and observed.get('effective_date_context') != read_context.context(request)):
            raise ValueError('Readback date context differs from the approved Course update')
        if submission.get('source') == SESSION_SOURCE or fields.cap_change.applies(request):
            result['effective_date_context'] = observed['effective_date_context']
        course = observed.get('course')
        if (not isinstance(course, dict) or course.get('learningItemNumber') != payload['learningItemNumber']
                or children.item_id(course.get('learningItemId')) != children.item_id(request['object_id'])):
            raise ValueError('Exact approved Course number and ID remain unresolved')
        result['identity_verification'] = {'status': 'verified', 'number': course['learningItemNumber'],
                                           'id': children.item_id(course['learningItemId'])}
        for name, expected in (
            ('changed_field_verification', {k: v for k, v in payload.items() if k in fields.FIELDS}),
            ('unchanged_field_verification', {k: v for k, v in baseline['course'].items() if k not in payload and k != 'learningItemId'})):
            diffs = [{'field': k, 'expected': v, 'observed': course.get(k), 'missing': k not in course}
                     for k, v in expected.items() if k not in course or not equal(k, v, course[k])]
            result[name] = {'status': 'mismatch' if diffs else 'verified', 'differences': diffs}
        result['derived_plain_text'] = {'status': 'observed_separately', 'value': observed.get('derived_plain_text'),
                                         'comparison': 'Never substitutes for either approved description'}
        for name in ('activities', 'whereUsed', 'changeRequests'):
            if fields.page_items(observed['collections'][name]) != fields.page_items(baseline['collections'][name]):
                raise ValueError('Unexpected post-update membership/usage change: ' + name)
        metrics = fields.page_items(observed['collections']['metrics'])
        if (len(metrics) != 1 or children.item_id(metrics[0].get('learningItemId')) != children.item_id(request['object_id'])
                or any(fields.checker.integer_value(metrics[0].get(k)) != fields.checker.integer_value(
                    fields.page_items(baseline['collections']['metrics'])[0].get(k)) for k in fields.METRICS)):
            raise ValueError('Post-update impact changed; obtain a fresh assessment without replay')
        result['impact_verification'] = fields.impact(request, payload, baseline['course'], baseline['collections'],
            baseline.get('owner_findings', {}), load_owner.timestamp(submission['validated_at']))
        if (not result['errors'] and result['changed_field_verification']['status'] == 'verified'
                and result['unchanged_field_verification']['status'] == 'verified'):
            result.update(outcome='VERIFIED', recovery=None)
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        result['errors'].append(str(exc))
    return result
