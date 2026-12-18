"""Assess controlled Course access acceptance; reads local observations, never writes Fusion."""
import argparse
from datetime import datetime
import json
from pathlib import Path

from catalog_access import binding, fingerprint
from course_private_cap import effects, verify_audience_effects


def timestamp(value):
    dt = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if dt.tzinfo is None:
        raise ValueError('Timezone-aware observation time required')
    return dt


def assess(request, baseline, submission, readback, before, after):
    """UI observations are trusted operator evidence, not an automatic UI attestation."""
    from course_field_readback import validate_submission
    from course_read_context import context
    result = {'outcome': 'UNVERIFIED', 'errors': [], 'automaticRetry': False,
              'learner_audiences': 'unverified', 'administration_relationships': 'observed_separately'}
    try:
        validate_submission(request, baseline, submission)
        if (readback.get('outcome') != 'VERIFIED' or readback.get('identity_verification', {}).get('id') != str(request['object_id'])
                or readback.get('binding') != binding(request) or readback.get('submission_fingerprint') != fingerprint(submission)):
            raise ValueError('Successful independent Course readback required')
        for obs in (before, after):
            if (obs.get('source') != 'course-ui-read-only' or obs.get('binding') != binding(request)
                    or obs.get('effective_date_context') != context(request)
                    or obs.get('complete') is not True or not obs.get('evidence_ref')
                    or not isinstance(obs.get('administration_relationships'), list)):
                raise ValueError('Complete same-Course/environment/date UI observations required')
        if not (timestamp(before['observed_at']) <= timestamp(submission['accepted_at']) <= timestamp(after['observed_at'])):
            raise ValueError('UI observations must bracket this submission')
        if after.get('submission_fingerprint') != fingerprint(submission):
            raise ValueError('Audience readback must bind this exact receipt')
        expected = effects(request, baseline['course'])
        if not verify_audience_effects(before.get('learner_audiences'), after.get('learner_audiences'), expected['learner_audiences']):
            raise ValueError('Learner audience configuration differs from expected effects')
        if expected['administration_relationships'] == 'associate_destination_cap':
            cap = request['inputs']['learningItemCatalogProfileNumber']
            if not any(r.get('cap_number') == cap for r in after['administration_relationships']):
                raise ValueError('Destination CAP administration relationship not observed')
        result.update(outcome='VERIFIED', learner_audiences='verified', expected_effects=expected,
                      evidence_refs=[before['evidence_ref'], after['evidence_ref']])
    except (ValueError, KeyError, TypeError, AttributeError) as exc:
        result['errors'].append(str(exc))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ('request', 'baseline', 'submission', 'readback', 'before', 'after'):
        parser.add_argument('--'+name, required=True, type=Path)
    args = parser.parse_args()
    result = assess(**{k: json.loads(v.read_text()) for k, v in vars(args).items()})
    print(json.dumps(result, indent=2))
    return 0 if result['outcome'] == 'VERIFIED' else 2


if __name__ == '__main__':
    raise SystemExit(main())
