"""Source-backed vocabulary, not tenant availability or execution authority.

See references/variant-mapping.md for supported local payload combinations.
"""
RESOURCE_CATEGORIES = {
    'Learning Items': 'LEARNING_ITEMS', 'Learning Topics': 'LEARNING_TOPICS',
    'Journeys': 'JOURNEYS', 'Official Communities': 'OFFICIAL_COMMUNITIES',
    'Career Roles': 'CAREER_ROLES',
}
RESOURCE_CODES = {
    'Career of interest gaps': 'ORA_WLF_RECOM_CAREER_INTEREST',
    'Current role gaps': 'ORA_WLF_RECOM_CUR_JOB_GAP',
    'Skills being developed': 'ORA_WLF_RECOM_DEVLPNG_SKILLS',
    'Manager-assigned skills': 'ORA_WLF_RECOM_CORE_SKILL_GAP',
    'Popular with managers and peers': 'ORA_WLF_RECOM_MGR_PEERS',
    'Popular in careers of interest': 'ORA_WLF_RECOM_POPLR_CAREER_INT',
    'Popular in current role': 'ORA_WLF_RECOM_POPLR_JOB',
    'Trending with managers and peers': 'ORA_WLF_RECOM_TRND_MGR_PEERS',
    'Trending in careers of interest': 'ORA_WLF_RECOM_TRND_CAREER_INT',
    'Trending in current role': 'ORA_WLF_RECOM_TRND_CUR_ROLE',
}
CURRENT_ROLE_POPULARITY_CHOICES = frozenset({'Popular in current role', 'Trending in current role'})
CURRENT_ROLE_POPULARITY_CODES = frozenset(RESOURCE_CODES[name] for name in CURRENT_ROLE_POPULARITY_CHOICES)
OBJECTIVES = {
    'Career role recommendations': ('ORA_WLF_RECOM_BST_CAREER_ROLES', 'CAREER_ROLES'),
    'Skills popular in current role': ('ORA_WLF_RECOM_POPLR_JOB', 'SKILLS'),
    'Skills popular in careers of interest': ('ORA_WLF_RECOM_POPLR_CAREER_INT', 'SKILLS'),
    'Skills popular with manager and peers': ('ORA_WLF_RECOM_MGR_PEERS', 'SKILLS'),
    'Skills based on nonskill attributes on talent profile': ('ORA_WLF_RECOM_PROFILE_BASED', 'SKILLS'),
    'Skills similar to skills on talent profile': ('ORA_WLF_RECOM_SIMILAR_OBJECTS', 'SKILLS'),
    'Skills based on current role gaps': ('ORA_WLF_RECOM_CUR_JOB_GAP', 'SKILLS'),
    'Skills based on your project': ('ORA_WLF_RECOM_SKILL_BY_PROJECT', 'SKILLS'),
    'Skills based on code merges': ('ORA_WLF_RECOM_SKILL_BY_CD_MRG', 'SKILLS'),
    'Skills based on work tickets': ('ORA_WLF_RECOM_SKILL_BY_TICKET', 'SKILLS'),
    'Skills based on your work activity': ('ORA_WLF_RECOM_SKILL_WRK_ACTVTY', 'SKILLS'),
}
OBJECTIVE_CATEGORIES = dict(OBJECTIVES.values())
POPULAR_CODES = {code for name, code in RESOURCE_CODES.items() if name.startswith(('Popular', 'Trending'))}
MANAGER_CODES = {RESOURCE_CODES['Popular with managers and peers'], RESOURCE_CODES['Trending with managers and peers']}


def objective_checks(choices):
    """Pre-preview checks only; recipient outcomes are a separate phase."""
    checks = ['Verify current objective profile metadata, consumer/lookup support, permitted audience and configured features. '
              'Use references/objective-prerequisites.md; missing recipient outcome readers do not block creation.']
    if 'Career role recommendations' in choices:
        checks.append('Verify same-target successful Jobs summaries AND (Person Talent Profile OR Person summaries) '
                      'through the declared Core ESS history qualification before immediate processing.')
    if any('talent profile' in name for name in choices):
        checks.append('Verify same-target successful Skills summaries through the declared Core ESS history qualification '
                      'before immediate processing; no speculative matching-service health probe.')
    if any(OBJECTIVES.get(name, (None, None))[1] == 'SKILLS' for name in choices):
        checks.append('Verify the skill-suggestion SITE configuration through Core Profile Options without changing it.')
    external = [OBJECTIVES[name][0] for name in choices if name in OBJECTIVES and
                OBJECTIVES[name][0] in {'ORA_WLF_RECOM_SKILL_BY_PROJECT', 'ORA_WLF_RECOM_SKILL_BY_CD_MRG',
                                      'ORA_WLF_RECOM_SKILL_BY_TICKET', 'ORA_WLF_RECOM_SKILL_WRK_ACTVTY'}]
    if external:
        checks.append('Verify existing external skill recommendations for each category: ' + ', '.join(sorted(external)) +
                      '. Do not import source activity, enable connectors or submit prerequisite jobs implicitly.')
    if 'Skills based on work tickets' in choices:
        checks.append('Use the qualification-gated work-ticket input reader after REC-LOOKUPS identities; '
                      'require fresh selected-audience evidence again at REC-GATE. See references/work-ticket-input-readiness.md.')
    return checks


def objective_outcome_checks(choices):
    """Required reporting boundaries, not proof of recipient-level delivery."""
    checks = ['Verify saved objective/category/criteria and automatic processing through Core; retain failures, '
              'warnings, skipped processing and zero results. ESS success alone does not prove delivery.']
    if 'Career role recommendations' in choices:
        checks.append('Report active Job Profile eligibility, talent/job matching and career-interest engagement '
                      'as unverified unless supported outcome evidence establishes them; never substitute JobId.')
    if any('talent profile' in name for name in choices):
        checks.append('Report talent-profile inputs and semantic matching as unverified unless supported outcome evidence establishes them.')
    if any(name.startswith('Skills popular') for name in choices):
        checks.append('Report recipient popularity inputs and role/career/manager relationships as unverified '
                      'unless supported outcome evidence establishes them; preserve the separate current-role popularity gate.')
    if 'Skills based on current role gaps' in choices:
        checks.append('Report recipient skill gaps and effective job-profile relationships as unverified '
                      'unless supported outcome evidence establishes them.')
    return checks
