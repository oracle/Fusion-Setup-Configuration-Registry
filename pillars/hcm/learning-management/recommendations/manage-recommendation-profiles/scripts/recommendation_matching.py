"""Local matching restrictions and captured site-prerequisite qualification.

No network, settings changes, execution approval or Fusion matching simulation.
Supplied evidence is not independently fetched or authenticated by this module.
"""
from datetime import datetime, timezone
import hashlib
import json

import recommendation_variants as V

FIELDS = {
    'uncuratedRoleSkills': 'incUncuratedRoleSuggestions',
    'uncuratedResourceSkills': 'incUncuratedResourcesSuggestions',
    'curatedOutcomes': 'incResourcesWithOutcomesOnly',
    'requiredRoleSkills': 'incRequiredRoleSkillsAndQualsOnly',
    'searchResourceCatalog': 'searchResourcesFromObjectCatalog',
    'skillSynonyms': 'incResourcesMatchingSkillSynonyms',
}
ROLE_GAPS = {'Career of interest gaps', 'Current role gaps'}
SKILL_GAPS = ROLE_GAPS | {'Skills being developed', 'Manager-assigned skills'}
ROLE_SWITCHES = {'uncuratedRoleSkills', 'uncuratedResourceSkills', 'requiredRoleSkills'}
SKILLS_OPTION = 'ORA_HRT_SKILLS_ENRICHMENT_ENABLED'


def issues(profile, categories, codes):
    """Check concrete Y/N payloads, including callers bypassing business intake."""
    errors = []
    present = {k: profile[f] for k, f in FIELDS.items() if f in profile}
    if present and not codes <= set(V.RESOURCE_CODES.values()):
        errors.append('Matching switches require qualified resource recommender codes')
    for switch in present:
        applicable = ROLE_GAPS if switch in ROLE_SWITCHES else SKILL_GAPS
        if not codes & {V.RESOURCE_CODES[name] for name in applicable}:
            errors.append(switch + ': explicit switch is inapplicable to these recommenders')
    # A profile-level setting is not a promise that every resource consumer
    # implements its effect. Qualify only the reported developing-skills scope.
    developing_configuration = codes == {V.RESOURCE_CODES['Skills being developed']}
    if categories & {'LEARNING_TOPICS', 'OFFICIAL_COMMUNITIES'} and not developing_configuration:
        if present.get('curatedOutcomes') == 'Y':
            errors.append('Outcome-only matching is not qualified for Learning Topics or Official Communities; '
                          'correct the selection or split profiles without silently omitting the switch')
        if present.get('searchResourceCatalog') == 'Y':
            errors.append('Learning Topics and Official Communities have no qualified catalog-search processor; '
                          'correct the selection or split profiles')
    return errors


def _require(condition, message):
    if not condition:
        raise ValueError(message)


def qualify_site(evidence, *, environment, context, fingerprint, now=None):
    """Require a fresh, complete SITE read; user effective values cannot replace it."""
    _require(isinstance(evidence, dict) and set(evidence) == {
        'environment', 'context', 'unitFingerprint', 'capturedAt', 'sourceReference',
        'profileOptionName', 'siteValues'}, 'Bounded matching prerequisite evidence required')
    _require(evidence['environment'] == environment and evidence['context'] == context
             and evidence['unitFingerprint'] == fingerprint,
             'Matching prerequisite evidence belongs to another target, context or input')
    _require(isinstance(evidence['sourceReference'], str) and evidence['sourceReference'].strip(),
             'Matching prerequisite source reference required')
    _require(evidence['profileOptionName'] == SKILLS_OPTION, 'Wrong skills prerequisite option')
    captured = datetime.fromisoformat(evidence['capturedAt'].replace('Z', '+00:00'))
    _require(captured.tzinfo is not None, 'Matching capture time needs a timezone')
    checked = datetime.fromisoformat(now.replace('Z', '+00:00')) if now else datetime.now(timezone.utc)
    _require(checked.tzinfo is not None and 0 <= (checked - captured).total_seconds() <= 300,
             'Matching prerequisite evidence is stale or from the future')
    page = evidence['siteValues']
    _require(isinstance(page, dict) and isinstance(page.get('items'), list)
             and type(page.get('offset')) is int and page['offset'] == 0
             and type(page.get('count')) is int and page['count'] == 1
             and len(page['items']) == 1 and page.get('hasMore') is False,
             'Expected exactly one complete site-level skills value')
    row = page['items'][0]
    _require(isinstance(row, dict) and row.get('LevelValue') == 'SITE',
             'User or product values cannot substitute for the ESS site prerequisite')
    _require(row.get('ProfileOptionValue') == 'Y',
             'Skills Enrichment must be enabled at SITE to qualify the matching filter semantics; '
             'do not change global settings implicitly')
    return {'status': 'qualified_from_supplied_evidence', 'siteSkillsEnrichment': 'Y',
            'capturedAt': evidence['capturedAt'],
            'evidenceDigest': hashlib.sha256(json.dumps(evidence, sort_keys=True,
                                                       separators=(',', ':')).encode()).hexdigest(),
            'actualMatchingVerified': False, 'liveReady': False}


def required_checks(profile):
    """Prerequisites for the common profile-creation workflow."""
    return ['Refresh the site-level Skills Enrichment prerequisite before Core preview; '
            'validate matching-control applicability, resource restrictions and default evidence.']


def behavior_checks(profile):
    """Guidance only for separately requested matching-behavior verification."""
    checks = ['Independently establish curated/uncurated skill gaps, proficiency and resource relations '
              'for the separately requested matching-behavior verification.',
              'Verify actual included and excluded resources, recipient access and existing engagement; '
              'profile persistence and ESS success do not prove matching results.']
    if profile.get(FIELDS['skillSynonyms']) == 'Y':
        checks.append('Verify an authoritative synonym relationship and an unattained or lower-rated '
                      'synonym gap; similar titles do not establish synonyms.')
    if profile.get(FIELDS['searchResourceCatalog']) == 'Y':
        checks.append('Catalog-search matches are a separate path: outcome-only and uncurated-resource '
                      'filters do not constrain that path in the inspected contract. Verify it separately.')
    return checks
