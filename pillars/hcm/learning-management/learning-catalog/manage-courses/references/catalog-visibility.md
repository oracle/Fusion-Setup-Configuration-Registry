# Course catalog visibility

Collect **Catalog Visibility -> Scope** as **Open** or **Private**. With Private
selected, offer **Learning Items That Can Override the Selected Visibility** with
independent **Specialization** and **Community** choices. Accept either, both or
neither. Preserve previously accepted choices across Course and activity handoffs;
include missing choices in the existing intake review.

## Normalize before readiness

Use `catalog_create_intake.normalize(request)` and retain its returned request
before collecting request-bound foundations or preparing a workbook/native source.
The Course adapter reuses the Catalog's pure visibility-choice mapping; it does
not select the Self-Paced Learning audience workflow.

| Business input | Course parent field | Value |
| --- | --- | --- |
| Scope = Open | `learningItemVisibility` | `PUBLIC` |
| Scope = Private | `learningItemVisibility` | `PRIVATE` |
| Specialization selected / unselected | `learningItemLearningPathOverridesVisibility` | `Y` / `N` |
| Community selected / unselected | `learningItemCommunityOverridesVisibility` | `Y` / `N` |

For example, these Course `inputs` select Private with both overrides:

```json
{
  "learningItemTitle": "Example Course",
  "learningItemStatus": "ORA_DRAFT",
  "learningItemCatalogProfileNumber": "CAP1",
  "catalog_visibility": "Private",
  "visibility_overrides": ["Specialization", "Community"]
}
```

Intake proposes `learningItemType=ORA_COURSE` and replaces the business visibility
inputs with the three mapped parent fields. CAP1 is an illustrative reference;
the actual selected CAP and all other prerequisites still require owner checks.

Supported Scope aliases are `catalog_visibility`, `Scope`,
`Catalog Visibility -> Scope`, and `Catalog Visibility`. The latter can also be
an object containing exactly `{"Scope": "Private"}` or `{"Scope": "Open"}`.
Legacy Public wording maps to `PUBLIC`; exact wire values `PUBLIC` and `PRIVATE`
remain supported. Do not change omitted scope or accept unresolved wire codes.

`visibility_overrides` and the full UI label
`Learning Items That Can Override the Selected Visibility` accept a list or
semicolon-separated choices. Explicit `None` or an empty list sends both flags as
`N`; an omitted selection adds no flags. A single explicit selection sends `Y`
for that choice and `N` for the other. Independent technical `Y`/`N` fields and
the aliases `Specialization can override visibility` and
`Community can override visibility` remain supported without filling omitted flags.
Conflicting aliases, technical/business conflicts, duplicate or unknown selections,
blank selections and invalid flags raise `CRS-VISIBILITY` input-validation errors.
No choice may be discarded or silently replaced by a default.

## Preparation, approval and verification

Parent-only generated/custom-number creation already accepted the two technical
flags. Combined generated-number Course creation now accepts those same optional
parent flags with eligible existing SPLs or one Event; other expanded fields keep
their existing separate preparation route. Overrides are Course parent scalars,
not activity rows or audience associations.

Require a unique writable field in the current Course Describe and an exact
current loader column for each submitted field. Missing, ambiguous or read-only
metadata blocks preparation; do not substitute a different endpoint or bypass a
gate. Keep Draft-first status, title/number guards, CAP access, identity, activity
eligibility, captured-input comparison and Core's single exact approval.

Core's captured rows and final preview must carry the exact selected visibility
and flags. Changed or dropped fields prevent approval. After successful processing,
independent Course readback must compare visibility and every supplied override,
including explicit `N`. Missing or changed values prevent `VERIFIED`. Omitted flags
have no invented expected values. Keep receipts and diagnostics; never replay a
parent create to repair an uncertain outcome.

Private scope and these override flags do not create a learner audience, enroll
learners, or associate the Course with a specialization or community. Explicit
Course audience additions use [the separate audience-only workflow](private-audiences.md); removals and replacement remain unsupported. This change does not
claim to verify learner access through a containing item.

## Evidence and acceptance limits

Reviewed 2026-10-23. Oracle's current
[Redwood Course Management guidance](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26a/lear-26a/26A-learning-wn-f42554.htm)
documents course catalog privacy and audience controls. The packaged sanitized
Course metadata must advertise the two writable override fields; public
Self-Paced Learning documentation alone cannot establish the Course write
contract. Fresh target registration and Describe remain authoritative. Verify
approved choices and preserved fields independently after the load. Target
completion and learner visibility require their own evidence.
