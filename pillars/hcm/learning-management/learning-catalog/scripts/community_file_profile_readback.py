"""Read a Community CSV through its exact generated Assignment Profile.

Some targets expose the saved file through the profile criterion while the
Community criterion's attachment collection is empty. This is read-only and
never creates an Assignment Profile or substitutes a different audience.
"""
from urllib.parse import unquote

import community_hierarchy_membership as Q

require, M = Q.require, Q.M
TYPE = 'ORA_DEST_PERSON_FILE'


def collection(reads, parent, criterion, *, factory=None):
    require(criterion.get('membershipCriteriaType') == TYPE,
            'Profile attachment readback applies only to a native file criterion.')
    role = [name for name, value in Q.C.G.CRITERIA_TYPES.items()
            if value == criterion.get('membershipType')]
    require(len(role) == 1, 'Resolve the exact Community membership role.')
    for key in ('membershipCriteriaId', 'membershipCriteriaTypeId'):
        require(Q.C.positive_id(str(criterion.get(key, ''))),
                'Generated criterion and destination identities are required.')
    reader = (factory or Q.Reads)(reads.project, task=reads.task)
    require(all(getattr(reader, key) == getattr(reads, key)
                for key in ('host', 'environment', 'runbook_ref', 'task')),
            'Profile attachment reader belongs to another target or Run Book.')
    describe = M.O.R.resource(reader.get(Q.ROOT + '/describe'), 'learningAssignmentProfiles')
    node = describe.get('children', {}).get('learningAssignmentProfileCriteria', {}).get(
        'children', {}).get('personAttachment', {})
    attrs = M.O.R.attributes(node)
    require(any(a.get('method') == 'GET' for a in node.get('collection', {}).get('actions', []))
            and all(k in attrs for k in ('AttachedDocumentId', 'FileName', 'DatatypeCode')),
            'Profile person-attachment GET metadata is unavailable.', 'catalog mismatch')
    matches = []
    for profile in Q.profiles(reader, parent, role[0]):
        criteria = Q.child(reader, profile, 'learningAssignmentProfileCriteria',
                           'assignmentProfileCriteriaId', Q.MAX_PROFILES)
        exact = [c for c in criteria if str(c.get('assignmentProfileCriteriaId')) ==
                 str(criterion['membershipCriteriaId'])]
        if not exact:
            continue
        require(len(criteria) == len(exact) == 1,
                'The selected profile has an ambiguous or mixed file audience.')
        source = exact[0]
        require(str(profile.get('learningItemId')) == str(parent['learningItemId'])
                and profile.get('assignmentType') == criterion['membershipType']
                and str(source.get('assignmentProfileId')) == str(profile['assignmentProfileId'])
                and source.get('assignmentProfileCriteriaType') == TYPE
                and str(source.get('assignmentProfileCriteriaTypeId')) == str(criterion['membershipCriteriaTypeId'])
                and all(profile.get(k) == criterion.get(k) for k in ('processingRule', 'withdrawOnProcessing')),
                'Profile file criterion, destination or evaluation settings differ.')
        matches.append((profile, source))
    require(len(matches) <= 1, 'Multiple profiles match the exact file criterion.')
    if not matches:
        return None
    profile, source = matches[0]
    item = M.V.safe_path(M.O.returned_link(profile, 'self'), reader.host, Q.ROOT, item=True)
    criterion_path = M.V.safe_path(M.O.returned_link(source, 'self'), reader.host,
        unquote(item) + '/child/learningAssignmentProfileCriteria', item=True)
    path = M.V.safe_path(M.O.returned_link(source, 'child', 'personAttachment'), reader.host,
                        unquote(criterion_path) + '/child/personAttachment')
    rows = reader.pages(path)
    require(isinstance(rows, list) and all(isinstance(r, dict) for r in rows),
            'Incomplete profile attachment collection.')
    return reader, path, rows
