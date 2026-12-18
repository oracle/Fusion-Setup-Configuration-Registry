# Matching controls

The six controls apply only to automatic resource profiles. Uncurated role skills,
uncurated resource skills and required role skills apply only to Current role gaps
and Career of interest gaps. Curated outcomes, resource catalog search and skill
synonyms also apply to Skills being developed and Manager-assigned skills.
Popular/trending categories never acquire gap semantics in a mixed profile.
Blank means resolve the individual verified default; explicit No remains No.
For an inapplicable control, omitted or blank input creates no question or default
requirement. Explicit Yes or No requires correction; never silently drop it.
In mixed profiles, identify only the applicable recommenders for each control.
Generate conversational questions from the freshly assessed `matchingReview`
output using the [business intake contract](business-intake.md#matching-questions-in-conversational-intake).
Resolve applicable defaults before asking; Describe attribute availability does
not establish recommender applicability.

For maintenance of developing/manager-assigned skill profiles, unchanged saved
No defaults for the three role-only controls are preserved and do not block an
otherwise valid matching or selection edit. They are omitted only from the
temporary creation-validation projection. Explicit edits still require
applicability. A saved Yes is not automatically cleared or exempted from
validation of matching/selection changes;
unrelated metadata updates preserve it. Reassess old previews and default evidence
against the current applicability rules before execution.

| Resource | Profile skill/gap matching | Outcome-only Yes | Catalog-search Yes |
|---|---|---|---|
| Learning Items | Locally mapped | Locally mapped | Locally mapped |
| Journeys | Locally mapped | Locally mapped | Locally mapped |
| Learning Topics | Locally mapped | Blocked | Blocked |
| Official Communities | Locally mapped | Unqualified; blocked | Blocked |

The narrowly qualified configuration exception is a profile whose only
recommender is **Skills being developed**. For that exact recommender set,
Learning Topics and Official Communities may retain explicit Yes for Curated
outcomes and Search resource catalog, including mixed selections with Journeys
and Learning Items. Skill synonyms retains its existing applicability. This
permits saving profile-level settings; it does not establish that each consumer
implements the requested effect. The table's restrictions remain in force for
all other or mixed recommender sets, including Current role gaps. Do not extend
this exception to Manager-assigned skills without separate qualification.

For a mixed resource selection outside that exception, an unsupported positive switch blocks the unit.
Request correction or an explicitly chosen split; never drop a switch or a
resource automatically. No/blank does not assert the unsupported positive effect.
The existing Journey manager-popularity restriction remains independent.

## Captured prerequisite evidence

For any mapped gap profile, provide `matchingPrerequisites` alongside `matching`
in the reference evidence. It contains `environment`, `context`,
`unitFingerprint`, timezone-aware `capturedAt`, nonblank `sourceReference`,
`profileOptionName: ORA_HRT_SKILLS_ENRICHMENT_ENABLED`, and `siteValues` containing
the captured site collection. Require exactly one `LevelValue: SITE` row with
`ProfileOptionValue: Y`, offset zero, count one and `hasMore: false`.
Evidence must match the input and context and be no more than five minutes old.
User-effective values cannot replace the site read used by recommendation ESS.
Local mapping validates supplied evidence, not its authenticity; the selected
workflow must obtain and refresh it through Core before preview.

Disabled/unknown Skills Enrichment, missing evidence, incomplete pagination,
wrong target or changed input blocks qualification. Do not enable global settings
or create skill data. `recommendation_matching.qualify_site` returns no execution
permission and explicitly leaves actual matching unverified.

## Configuration readback

For routine creation, verify the requested controls and resource selections
through the supported profile/child REST readbacks, and retain normal processing
status and declared bounded result reads under the
[common execution flow](../SKILL.md#common-execution-and-completion).

The local proposal keeps creation prerequisites in `requiredBeforeExecution`
and receipt-bound saved-setting/processing checks in `requiredAfterCreation`.
`optionalMatchingBehaviorChecks` retains the deeper verification guidance below
for a separately requested scope; it is not a creation or routine completion gate.
These sections do not grant execution permission or replace Core approval.

## Separately requested matching-behavior verification

The following qualifies detailed matching behavior when explicitly requested.
It is not an additional prerequisite or completion gate for routine creation.

Before processing, independently establish the recipient's applicable gap,
curation, requiredness/proficiency, matching resource skill relations, access and
existing engagement. A synonym test also needs an authoritative synonym relation
and an unattained or lower-rated synonym gap; similar names are insufficient.
Compare both expected inclusions and exclusions after processing. Verify each
resource type separately and preserve empty, inaccessible and unknown outcomes.

Catalog search is a separate matching path. In the inspected implementation its
results bypass outcome-only and uncurated-resource filtering; do not claim that
an outcome-only profile with catalog search enabled contains exclusively outcome
matches. Capture provenance and evaluate each path separately. Profile readback,
ESS success, or a learner/item delta without provenance cannot prove all switches.

Oracle's current cumulative [Grow setup guidance](https://docs.oracle.com/en/cloud/saas/human-resources/fauat/set-up-swim-lane-data-using-recommendation-profiles.html)
lists all four resource types for gap categories. The current
[Learning and Development readiness page](https://docs.oracle.com/en/cloud/saas/readiness/hcm.html)
identifies update 26D. The local restrictions also reflect inspected consumer
capabilities; documentation alone does not establish the deployed contract.


## Saved-list current-role phase

An explicit native saved list retains selection-access checks before submission;
its effective membership and relation-type-2 category coverage are processing
observations. This does not change matching applicability or metadata checks.
Strict advance-population assurances retain their separate gates. See
[the assurance contract](saved-list-assurance.md).
