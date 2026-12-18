"""Source-backed Course access effects and controlled UI acceptance checks."""
from catalog_access import fingerprint
from course_cap_replacement import FIELD

CODE = 'CRS-PRIVATE-CAP-QUALIFICATION'
REQUEST_KEYS = {'environment', 'host', 'principal', 'runbook_ref', 'task', 'operation',
                'row_id', 'scope', 'inputs', 'object_key', 'object_id', 'cap_number',
                'cap_name', 'cap_intent', 'replacement_cap_intent', 'artifact_sha256',
                'execution_route', 'effective_date_intent', 'effectiveDateIntent'}


def private(course):
    return isinstance(course, dict) and course.get('learningItemVisibility') == 'PRIVATE'


def audience_intent(request):
    # Inspect intent independently of optional scope hints, including unknown
    # audience spellings that otherwise could be silently discarded upstream.
    inputs = request.get('inputs')
    keys = set(request) | (set(inputs) if isinstance(inputs, dict) else set())
    if any('audience' in k.lower() for k in keys):
        return True
    return 'visibility' in keys  # Unnormalized intent is never silently discarded.


def narrow(request, course):
    if not private(course):
        return
    inputs = request.get('inputs')
    if (request.get('operation') != 'update' or request.get('execution_route', 'data_loader') != 'data_loader'
            or not isinstance(inputs, dict) or not {FIELD, 'learningItemVisibility'} & inputs.keys()
            or set(inputs) - {FIELD, 'learningItemVisibility', 'learningItemNumber', 'effectiveDateIntent'}
            or set(request) - REQUEST_KEYS or audience_intent(request)):
        raise ValueError('CRS-PRIVATE-CAP-ONLY: Private courses accept CAP/visibility updates and identity/date controls; separate other changes')


def metadata(schema, registration, describe):
    return fingerprint({'registration': registration, 'describe': describe,
        'business_object_id': str(schema.business_object_id), 'attributes': schema.attributes,
        'sections': {k: list(v.attribute_names) for k, v in schema.sections_by_discriminator.items()}})


def qualification(request, fact, now=None):
    """Reviewed operation contract, not an assertion of runtime audience equality.

    CAP PATCH creates/retains administration relationships. Visibility PUBLIC
    deactivates audiences. Qualification compares learner records separately;
    it must not demand identical hashes of all administration and learner rows.
    """
    course = fact.get('course', {})
    narrow(request, course)
    if not fact.get('private_metadata_fingerprint'):
        raise ValueError(CODE + ': retain exact target metadata for controlled acceptance')
    return {'contract': 'course-access-effects.v1',
            'metadata_fingerprint': fact['private_metadata_fingerprint'],
            'audience_preservation': 'source_backed_expectation',
            'independently_verified_per_execution': False,
            'effects': effects(request, course)}


def effects(request, course):
    inputs = request.get('inputs', {})
    visibility = inputs.get('learningItemVisibility', course.get('learningItemVisibility'))
    public_transition = ('learningItemVisibility' in inputs and visibility == 'PUBLIC')
    return {'visibility_before': course.get('learningItemVisibility'), 'visibility_after': visibility,
            'learner_audiences': 'deactivate_related_audiences' if public_transition else 'preserve_existing_configuration',
            'administration_relationships': 'associate_destination_cap' if FIELD in inputs else 'observe_separately',
            'verification': 'Course fields checked per execution; audience effects require separate UI observation'}


def verify_audience_effects(before, after, expected):
    """Controlled acceptance from complete UI observations, separate from CAP rows.

    Callers retain target/date/time/provenance with these normalized observations.
    An empty list is a positively observed empty audience list, never a default.
    """
    if not isinstance(before, list) or not isinstance(after, list):
        raise ValueError('Complete before/after learner audience observations required')
    def index(rows):
        result = {}
        for row in rows:
            if (not isinstance(row, dict) or not row.get('id') or row['id'] in result
                    or not isinstance(row.get('active'), bool) or 'configuration' not in row):
                raise ValueError('Ambiguous or incomplete learner audience observation')
            result[row['id']] = row
        return result
    old, new = index(before), index(after)
    if expected == 'preserve_existing_configuration':
        return old == new
    if expected != 'deactivate_related_audiences' or old.keys() != new.keys():
        return False
    return all(not new[k]['active'] and new[k]['configuration'] == old[k]['configuration'] for k in old)


def assess(request, fact, now=None):
    course = (fact or {}).get('course')
    if not isinstance(course, dict) or course.get('learningItemVisibility') not in ('PUBLIC', 'PRIVATE'):
        raise ValueError(CODE + ': fresh observed Course visibility is unresolved')
    if not private(course):
        return None
    narrow(request, course)
    qualified = qualification(request, fact, now)
    if fact.get('private_cap_qualification') != qualified:
        raise ValueError(CODE + ': retained approval evidence differs from the applicable qualification')
    return qualified
