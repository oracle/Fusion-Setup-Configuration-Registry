# Enrollment Authorizations Reference Lookups

## Conditional Read-Only Checks

For each included `benefitLegalDisclaimers` row, check only the names actually
supplied. Use `core.fusion-api.rest-api-client` against the selected environment
only when the active project workflow selects read-only reference validation.
Send `REST-Framework-Version: 9`. These checks validate names without changing
the supplied values, selecting HDL IDs, or authorizing a load.

Send each supplied name as the `q=Name` equality predicate. URL-encode the
complete query parameter and escape apostrophes using the endpoint's
documented query syntax. When that exact row has a supplied, validated
`StartDate`, send it as the endpoint's `effectiveDate` parameter in
`YYYY-MM-DD`; do not borrow a parent or sibling date or substitute today's
date. Compare every returned `Name` again for exact equality, including case.
Read all result pages before deciding zero (`invalid`), one (`valid`), or
multiple distinct exact matches (`ambiguous`). Do not select the first
candidate or overwrite a supplied name.

If a name is absent, skip its lookup without an error. An HTTP 403 records
`unverified_forbidden` for only the affected row and field: do not fail field
validation, mark the value invalid, or stop the other lookup. It does not
prove the name valid; obtain access or another workflow-approved authoritative
verification before live load. A 401 may use the selected client's permitted
one-time cached-token refresh; classify a remaining denial as auth/authz.
Classify other request failures separately, without turning them into no
matches. If no read-only lookup route is active, record a workflow blocker;
do not call REST directly or silently mark a name valid.

Oracle REST contracts: [benefitProgramsLOV](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-benefitprogramslov-get.html) and [benefitPlansLOV](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-benefitplanslov-get.html).

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_program_name | A row supplies ProgramName | benefitLegalDisclaimers.ProgramName; that row's validated StartDate when supplied | GET /hcmRestApi/resources/11.13.18.05/benefitProgramsLOV?q=Name='<ProgramName>' | Name, ProgramId | Require one distinct exact Name match across all pages; use the row's supplied StartDate as effectiveDate | Validation status; preserve ProgramName; retain ProgramId only as overlap context | Zero is invalid, multiple distinct exact matches ambiguous, 403 unverified_forbidden |
| resolve_plan_name | A row supplies PlanName | benefitLegalDisclaimers.PlanName; that row's validated StartDate when supplied | GET /hcmRestApi/resources/11.13.18.05/benefitPlansLOV?q=Name='<PlanName>' | Name, PlanId | Require one distinct exact Name match across all pages; use the row's supplied StartDate as effectiveDate | Validation status; preserve PlanName; retain PlanId only as overlap context | Zero is invalid, multiple distinct exact matches ambiguous, 403 unverified_forbidden |
| resolve_disclaimer_overlaps | Create or edit after association resolution; refresh after Apply changes an association or interval | Verified ProgramId or PlanId from the exact selected LOV result or workflow-approved current record; resulting dates; exact edit identity | GET /hcmRestApi/resources/11.13.18.05/benefitLegalDisclaimers?q=ProgramId=<resolved ProgramId> or GET /hcmRestApi/resources/11.13.18.05/benefitLegalDisclaimers?q=PlanId=<resolved PlanId> | ProgramId, PlanId, StartDate, EndDate, and current-contract record identity | Query each resolved association separately; read all pages, compare returned association IDs exactly, exclude only the exact edited record, and compare resulting intervals using the owning design rules | Sanitized overlap evidence and completeness status only; preserve loader names and values | Zero complete matches means no existing conflict; evaluate all matches. Missing IDs, denied access, malformed responses, or incomplete pages mean unverified, never no overlap |

For this advisory check, retain the unique LOV result's ProgramId or PlanId as
lookup context only. If it is unavailable, report unresolved context; do not
derive it from a name or invent an ID. If both associations exist, query both.
Resolve a changed name again and never reuse its previous association ID.
For edit, use workflow-approved current-record evidence for unchanged dates
and associations; missing evidence means unverified rather than guessed values.

Use the selected read-only client, environment, header, query encoding,
pagination, and permitted one-time read authentication refresh described above.
No workflow-selected read route means no call. Advisory overlap failures produce
an unverified warning with the safe failure class and next action; this warning
can be explicitly accepted under the design contract. Independent identity,
name-verification, and workflow/access gates remain in force. These lookups
never authorize a write or populate loader IDs.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENROLL_AUTH.LOOKUP_PROGRAM | decision | 12 | reference_lookup | matched->ENROLL_AUTH.LOOKUP_PLAN;skipped->ENROLL_AUTH.LOOKUP_PLAN;forbidden->ENROLL_AUTH.LOOKUP_PLAN;invalid->ENROLL_AUTH.HANDLE_ISSUE | ENROLL_AUTH.VALIDATE_REQUEST | continue | Validate supplied benefitLegalDisclaimers.ProgramName against benefitProgramsLOV Name; 403 records unverified_forbidden |
| ENROLL_AUTH.LOOKUP_PLAN | decision | 14 | reference_lookup | matched->ENROLL_AUTH.LOOKUP_OVERLAPS;skipped->ENROLL_AUTH.LOOKUP_OVERLAPS;forbidden->ENROLL_AUTH.LOOKUP_OVERLAPS;invalid->ENROLL_AUTH.HANDLE_ISSUE | ENROLL_AUTH.LOOKUP_PROGRAM | continue | Validate supplied benefitLegalDisclaimers.PlanName against benefitPlansLOV Name; 403 records unverified_forbidden |
| ENROLL_AUTH.LOOKUP_OVERLAPS | decision | 16 | reference_lookup | checked->ENROLL_AUTH.REVIEW_PRACTICES;unverified->ENROLL_AUTH.REVIEW_PRACTICES;skipped->ENROLL_AUTH.REVIEW_PRACTICES | ENROLL_AUTH.LOOKUP_PLAN | continue | Run resolve_disclaimer_overlaps for Create or edit using resolved ProgramId or PlanId; skip Delete or read and disclose unavailable advisory evidence |
| ENROLL_AUTH.REFRESH_OVERLAPS | decision | 21 | reference_lookup | checked->ENROLL_AUTH.FINAL_WARNINGS;unverified->ENROLL_AUTH.FINAL_WARNINGS;unchanged->ENROLL_AUTH.FINAL_WARNINGS;skipped->ENROLL_AUTH.FINAL_WARNINGS | ENROLL_AUTH.RECHECK_REFERENCES | continue | Refresh changed or stale evidence after Apply through resolve_disclaimer_overlaps; retain unchanged evidence only while context remains current |
| ENROLL_AUTH.RECHECK_REFERENCES | decision | 20 | reference_lookup | matched->ENROLL_AUTH.REFRESH_OVERLAPS;unchanged->ENROLL_AUTH.REFRESH_OVERLAPS;forbidden->ENROLL_AUTH.REFRESH_OVERLAPS;invalid->ENROLL_AUTH.HANDLE_ISSUE | ENROLL_AUTH.RECHECK_DECISION | continue | Recheck affected ProgramName and PlanName via resolve_program_name and resolve_plan_name after Apply changes associations or StartDate effective context; retain nonfailing unverified_forbidden status, clear removed association context, and skip calls when no relevant values changed |
