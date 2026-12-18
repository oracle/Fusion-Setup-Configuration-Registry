# Benefit Groups Reference Lookups

## Conditional Legal Employer Check

Run this read-only check for each included `benefitGroups` row that supplies
`LegalEmployer`, only when the active project workflow selects reference
validation through `core.fusion-api.rest-api-client`. Use the selected
environment and `REST-Framework-Version: 9`. A row that supplies only
`LegalEntityId` does not trigger this name lookup; do not infer a name from its
ID. The lookup validates the supplied name without changing it or authorizing
an HDL load.

Send the supplied name in the `q=Name` equality predicate. URL-encode the
complete query parameter and escape apostrophes using the endpoint's
documented query syntax. Compare each returned `Name` again for exact
equality, including case. Follow all response pages before deciding whether
there are zero, one, or multiple distinct matches. Zero is `invalid`; multiple
distinct matches are `ambiguous`; one exact match is `valid`. Do not select the
first candidate or replace the supplied value with an ID.

An HTTP 403 records `unverified_forbidden` for only the affected row and
field. It does not fail field validation, mark the name invalid, or stop
independent checks. It also does not prove the name valid: resolve access or
use another workflow-approved authoritative check before live load. A 401 may
use the selected client's permitted one-time cached-token refresh; classify
a remaining denial as auth/authz. Classify other request failures separately,
without treating them as zero matches. If no read-only workflow route is
active, record a workflow blocker; do not call REST directly or silently mark
the name valid.

Oracle REST contract: [legalEmployersLov](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-legalemployerslov-get.html).

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_legal_employer | An included row supplies LegalEmployer | benefitGroups.LegalEmployer | GET /hcmRestApi/resources/11.13.18.05/legalEmployersLov?q=Name='<LegalEmployer>' | Name | Require one distinct exact Name match across all pages, including case | Validation status only; preserve LegalEmployer | Zero is invalid, multiple distinct exact matches ambiguous, 403 unverified_forbidden |
| resolve_benefit_group_name | Create, or edit explicitly changes BenefitGroupName; check supported candidate proposals and refresh affected final evidence after Apply | Resulting or proposed BenefitGroupName; current record validated against the original user key for Update; selected environment | GET /hcmRestApi/resources/11.13.18.05/benefitGroups?q=BenefitGroupName='<BenefitGroupName>' | BenefitGroupName, BenefitGroupId | Read all pages and compare returned BenefitGroupName exactly with the checked name; exclude only the current record after validating that it satisfies the original user key, without requiring a separate exact record identity; include all other matches | Sanitized conflict references, checked name, environment, completeness and unique, duplicate, or unverified status; never overwrite input | Zero complete exact matches means no application conflict; one or more other exact matches means duplicate, an advisory warning; unverified current-record user key, denied access, malformed response, or incomplete pages means unverified, never unique |

Use `core.fusion-api.rest-api-client` only at the active workflow's selected
read-only name-check step, against the selected environment with
`REST-Framework-Version: 9`. Escape apostrophes using the endpoint's query
syntax and URL-encode the complete query parameter. Follow all response pages
before concluding that a name is absent. Do not restrict uniqueness to a legal
employer or infer any business scope. Preserve the submitted name and loader
user key; this lookup only supplies advisory evidence. Input-row comparisons
are owned by the design rules, not by this live resolver.

Check each distinct applicable resulting name and each supported candidate
proposal. Validate that the current record satisfies the original user key using
workflow-approved current-record evidence; exclude it only when that key is
verified and unambiguous. No separate exact record identity is required. If current evidence is
unavailable, disclose unverified context rather than assuming a user-key match.
After Apply, query changed names again and refresh stale evidence before final
review; reuse unchanged current evidence only for the same environment, name,
and validated current-record user key. A failed advisory lookup records an unverified warning and
safe error classification, allowing the design decision/acknowledgement flow.
Use only the selected client's bounded read-only retry/refresh policy. No
workflow-selected read route means no call and a workflow blocker, never a
direct REST or browser fallback. This check authorizes no mutation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_GRP.LOOKUP_LEGAL_EMPLOYER | decision | 35 | reference_lookup | matched->BEN_GRP.ENFORCE_DESIGN;skipped->BEN_GRP.ENFORCE_DESIGN;forbidden->BEN_GRP.ENFORCE_DESIGN;invalid->BEN_GRP.HANDLE_ISSUE | BEN_GRP.CHECK_READINESS | continue | Validate each supplied benefitGroups.LegalEmployer against legalEmployersLov Name; 403 records unverified_forbidden |
| BEN_GRP.LOOKUP_NAME | decision | 41 | reference_lookup | checked->BEN_GRP.REVIEW_NAME;unverified->BEN_GRP.REVIEW_NAME;skipped->BEN_GRP.REVIEW_NAME | BEN_GRP.ENFORCE_DESIGN | continue | Run resolve_benefit_group_name for Create or explicit BenefitGroupName rename and supported proposals; skip other operations; disclose unavailable advisory evidence |
| BEN_GRP.REFRESH_NAME | decision | 45 | reference_lookup | checked->BEN_GRP.FINAL_WARNINGS;unverified->BEN_GRP.FINAL_WARNINGS;unchanged->BEN_GRP.FINAL_WARNINGS;skipped->BEN_GRP.FINAL_WARNINGS | BEN_GRP.RECHECK_DECISION | continue | Recheck resolve_benefit_group_name after Apply changes the name or context or evidence is stale; retain unchanged evidence only while current; skip inapplicable operations |
