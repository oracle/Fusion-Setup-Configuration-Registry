"""Bounded section-delete assessment and live capture checks; no execution."""
import re
from catalog_access import contract, validate_envelope, fingerprint


def applies(request):
    return (request.get('task') == 'manage-learning-paths'
            and request.get('operation') == 'delete_section'
            and request.get('execution_route') == 'data_loader')


def assessable(request, evidence, loader, now=None):
    """Disclose unverified child grants only for a verified all-items operator.

    This is not a new delivered DELETE grant. Fusion enforces the operation.
    Supplied audits/denials never fall back to this bounded assessment.
    """
    if (not applies(request) or not validate_envelope(request, evidence, now)
            or evidence.get('knownDenial', False) is not False
            or 'access_audit' in evidence or evidence.get('object_access')
            or evidence.get('read_failures') or evidence.get('identity_failure')
            or loader.get('status') != 'assessed' or loader.get('grantsVerified') is not False):
        return False
    return all_items_operator(request, evidence, now)


def all_items_operator(request, evidence, now=None):
    """Current all-items read scope, never evidence of a child write grant."""
    if (not validate_envelope(request, evidence, now)
            or evidence.get('knownDenial', False) is not False
            or 'access_audit' in evidence or evidence.get('object_access')
            or evidence.get('read_failures') or evidence.get('identity_failure')):
        return False
    scim = evidence.get('scim', {})
    if (evidence.get('identity') != {'userName': request['principal'], 'source': 'verified_oauth_subject'}
            or scim.get('resource') != '/hcmRestApi/scim/Users'
            or scim.get('userName') != request['principal'] or scim.get('active') is not True
            or scim.get('complete') is not True or not isinstance(scim.get('roles'), list)):
        return False
    policy = contract(request['task'])
    return any(g['role'] in scim['roles'] and 'read' in g['operations']
               and g['privilege'] in policy['all_items_privileges']
               for g in policy['delivered_roles'])


def validate_capture(request, records):
    """One exact child DELETE; Core may omit the empty root from its capture."""
    try:
        path = request['inputs']['learning_path']['learningItemNumber']
        section = request['inputs']['section']['activitySectionNumber']
        if not all(isinstance(x, str) and re.fullmatch(r'[A-Za-z0-9_.-]+', x) for x in (path, section)):
            return False
        if request.get('object_key') != path or not isinstance(records, list) or len(records) != 1:
            return False
        if request.get('capture_fingerprint') != fingerprint(records):
            return False
        sections = records[0]['sections']
        if (len(sections) not in (1, 2)
                or {s['discriminator'] for s in sections} not in (
                    {'activitySections'}, {'learningPaths', 'activitySections'})
                or len({s['discriminator'] for s in sections}) != len(sections)):
            return False
        root = next((s for s in sections if s['discriminator'] == 'learningPaths'), None)
        child = next(s for s in sections if s['discriminator'] == 'activitySections')
        expected = {'learningItemNumber': path, 'activitySectionNumber': section,
                    'effectiveOf': 'RangeMode=DELETE_CHANGES', 'RestAction': 'DELETE'}
        return ((root is None or (root['headers'] == ['learningItemNumber'] and root['rows'] == []))
                and len(child['headers']) == 4 and set(child['headers']) == set(expected)
                and len(child['rows']) == 1 and len(child['rows'][0]) == 4
                and dict(zip(child['headers'], child['rows'][0])) == expected)
    except (KeyError, TypeError, ValueError, StopIteration):
        return False
