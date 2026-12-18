# Design Enforcement

Sources: Oracle, [Set Up Potential Assessment](https://docs.oracle.com/en/cloud/saas/talent-management/fatrr/set-up-potential-assessment.html#3-Set-Up-Potential-Assessment-1); HCM Tool Questionnaires task contract.

## Enforcement Order

1. Verify the resolved Talent Review subscriber boundary.
2. Resolve the fixed Potential Rating Questionnaire Template, then verify rating-model readiness.
3. Apply the scoped seeded-template response-format default only after exact active seeded TR identity resolution, with product-default provenance and no conflicting capability evidence. Resolve each requested response-type pair independently.
4. When questionnaire content is supplied, disclose known review-point coverage concerns as advisory; missing ranges, unverified coverage, or insufficient coverage do not block creation or handoff.
5. For every new assessment, resolve a missing owner to the current signed-in user's target PersonNumber or validate the explicitly supplied value. Bind it into the handoff and root/direct-question rows, then verify it survives downstream DAT generation, regardless of privacy or generic optional metadata.
6. Verify Active status for a new questionnaire and hand off only to HCM Tool Questionnaires.

## Design Rules

| Rule | Applies When | Severity | Required Lookup | Blocking | Recommendation | Fix |
|---|---|---|---|---|---|---|
| Talent Review subscriber resolves from code TR | Always | Error | resolve_talent_review_subscriber | Yes | Use only the canonical SubscriberName resolved in the current target. | Stop on zero, multiple, or incomplete target matches. |
| Potential Rating Questionnaire Template resolves exactly | Creating or updating a questionnaire | Error | resolve_potential_rating_questionnaire_template | Yes | Use the target QstnrTemplateCode returned for the fixed template display name. | Stop on zero, multiple, or incomplete target matches; never infer a template code. |
| Potential and Potential Assessment rating models are configured | Always | Error | | Yes | Preserve the required rating-model prerequisites in the approved questionnaire specification. | Correct the prerequisite configuration before handoff. |
| Questionnaire uses a Potential Rating Questionnaire Template | Creating or updating a questionnaire | Error | resolve_potential_rating_questionnaire_template | Yes | Use only the supported template representation. | Resolve its target code and pass it to the downstream template validator. |
| Validated OwnerPersonNumber survives handoff and DAT generation | Creating a Potential Assessment | Error | | Yes | Follow ../references/owner-handoff.md; use the target-validated explicit owner or exact authenticated-user PersonNumber even when non-private. | Resolve when omitted; reject an absent or mismatched handoff/root/direct-question owner. Regenerate through Questionnaires before a new immutable handoff; never patch a hashed DAT. |
| Seeded template capability default is scoped and disclosed | Questions use the exact active seeded Potential Rating Questionnaire Template in TR | Error | | Yes | An omitted capability flag may use the product default; never overwrite a target restriction or fabricate a passed lookup. | Follow ../references/seeded-template-capability-default.md and retain independent response-type and HDL validation. |
| Review-point coverage advisory | Sections or questions are supplied | Warning | | No | Report known mapping concerns or unavailable range evidence; do not claim verified coverage without evidence. | Continue with the supplied content without requiring more questions or confirmation. |
| New direct answer codes are distinct and preserved | Creating direct choice questions | Error | | Yes | Follow ../references/answer-code-handoff.md; generate omitted codes from complete portable parent identity and sequence, not reused bare counters. | Block duplicate/unsafe/overlength codes or a returned DAT mismatch; preserve explicit codes and regenerate through the unchanged serializer. |
| Questionnaire handoff uses the HCM Tool Questionnaires workflow | Always | Error | | Yes | Let Questionnaires own live HDL metadata, DAT serialization, immutable handoff, and Data Loader import. | Do not build an FSM ZIP or embed a DAT file. |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_talent_review_subscriber | Before every Potential Assessment questionnaire handoff | Exactly one canonical target SubscriberName for fixed SubscriberCode TR | ora_reference_lookups.md |
| resolve_potential_rating_questionnaire_template | Before every Potential Assessment questionnaire handoff | Exactly one target QstnrTemplateCode for the fixed template display name | ora_reference_lookups.md |
| resolve_authenticated_owner_person_number | When OwnerPersonNumber is omitted from a new Potential Assessment | Exactly one target PersonNumber for the authenticated username | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---:|---|---|---|---|---|
| POTENTIAL_ASSESSMENT.VERIFY_QUESTIONNAIRE_PREREQUISITES | decision | 6 | design_enforcement | pass->POTENTIAL_ASSESSMENT.PREPARE_QUESTIONNAIRE_HANDOFF;blocked->POTENTIAL_ASSESSMENT.BLOCKED | POTENTIAL_ASSESSMENT.RESOLVE_AUTHENTICATED_OWNER | stop | Enforce the Talent Review subscriber boundary, resolved template, populated validated create-time owner, required prerequisites, distinct new direct answer codes and no-association scope; review-point coverage is advisory and never blocks handoff. |
