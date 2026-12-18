"""Owner/catalog identities and qualified Community child routes.

The SPL owner returns its format as learningItemType; catalog rows return
ORA_ELEARNING plus that format as learningItemSubType. Never reinterpret a
catalog row as an owner read or reuse SPL creation rules for existing items.
"""
from copy import deepcopy
import re

from community_parent_proposal import require

TARGETS = {'manage-courses': ('learningCourses', 'ORA_COURSE'),
           'manage-self-paced-learning': ('learningSelfPacedItems', 'ORA_ELEARNING'),
           'manage-learning-paths': ('learningPaths', 'ORA_SPECIALIZATION'),
           'manage-topics': ('learningCommunities', 'ORA_COMMUNITY'),
           'manage-official-communities': ('learningCommunities', 'ORA_COMMUNITY'),
           'self-service-community': ('learningCommunities', 'ORA_COMMUNITY')}
# A target-only owner, not a new setup task or a Self-service creation route.
COMMUNITY_SUBTYPES = {'manage-topics': 'ORA_TOPIC_COMMUNITY',
                      'manage-official-communities': 'ORA_OFFICIAL_COMMUNITY',
                      'self-service-community': 'ORA_SELF_SERVICE_COMMUNITY'}
COMMUNITIES = frozenset(COMMUNITY_SUBTYPES)
TOPIC_COMMUNITIES = frozenset(('manage-official-communities', 'self-service-community'))
LEARNING = frozenset(('manage-courses', 'manage-self-paced-learning', 'manage-learning-paths'))
# Official parent Community-child routes, legacy content and Events retain
# their existing boundaries. This extension concerns Topic parents only.
CHILDREN = {'manage-official-communities': LEARNING, 'manage-topics': LEARNING | TOPIC_COMMUNITIES,
            'manage-categories': frozenset(('manage-topics', 'manage-official-communities'))}
STAGED_TARGETS = frozenset(('manage-self-paced-learning',)) | TOPIC_COMMUNITIES
CATALOG_TYPES = frozenset(('ORA_COURSE', 'ORA_SPECIALIZATION', 'ORA_ELEARNING',
                           'ORA_COMMUNITY', 'ORA_EVENT', 'ORA_TUTORIAL'))


def compatible(parent, owner):
    require(parent in CHILDREN and owner in CHILDREN[parent],
            'Category accepts Topic/Official; Topic accepts learning items and Official/Self-service Communities; Official accepts learning items.')


def read_task(owner):
    """Use the existing learningCommunities read privilege, never a new task.

    Self-service targets use the same REST resource/action as Official targets.
    Exact subtype, returned-item access and parent write checks stay separate.
    """
    require(owner in TARGETS or owner == 'manage-categories', 'Unsupported target owner.')
    return 'manage-official-communities' if owner == 'self-service-community' else owner


def spl_format(value):
    # The authoritative owner establishes the format, including configured
    # formats. A fixed create-time whitelist would reject existing valid items.
    require(isinstance(value, str) and bool(re.fullmatch(r'[A-Z][A-Z0-9_]{0,79}', value))
            and value not in CATALOG_TYPES, 'Missing or conflicting Self-paced Learning owner format.')
    return value


def validate_owner(owner, item):
    require(owner in TARGETS, 'Unsupported target owner.')
    kind, child = item.get('learningItemType'), item.get('learningItemSubType')
    if owner == 'manage-self-paced-learning':
        spl_format(kind)
        require(child in (None, kind), 'Conflicting Self-paced Learning owner subtype.')
    else:
        require(kind == TARGETS[owner][1], 'Unsupported target type for this owner.')
        if owner in COMMUNITIES:
            require(child == COMMUNITY_SUBTYPES[owner], 'Wrong target Community subtype.')
        else:
            require(child in (None, kind), 'Unsupported owner subtype.')


def catalog_identity(owner, item):
    validate_owner(owner, item)
    value = deepcopy(item)
    if owner == 'manage-self-paced-learning':
        value.update(learningItemType='ORA_ELEARNING', learningItemSubType=item['learningItemType'])
    return value


def owner_identity(owner, item):
    require(owner in TARGETS and item.get('learningItemType') == TARGETS[owner][1], 'Wrong target type.')
    value = deepcopy(item)
    if owner == 'manage-self-paced-learning':
        value['learningItemType'] = spl_format(value.pop('learningItemSubType', None))
    elif owner not in COMMUNITIES:
        require(value.get('learningItemSubType') in (None, TARGETS[owner][1]), 'Unsupported owner subtype.')
        value.pop('learningItemSubType', None)
    validate_owner(owner, value)
    return value
