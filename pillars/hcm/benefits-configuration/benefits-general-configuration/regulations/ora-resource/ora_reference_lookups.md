# Benefit Regulations Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| resolve_regulation_identity | Parent regulation rows only: Update (update), Correction (correct), Delete (delete/ZAP), End date (end_date/END_DATE); repeat when identity inputs, environment, or start date change and refresh stale evidence on resume | Target environment, RegulationId when supplied, otherwise original Name, resolved EffectiveStartDate | GET /hcmRestApi/resources/latest/benefitRegulations with effectiveDate=<resolved start date in YYYY-MM-DD>; filter only on RegulationId when supplied, otherwise Name, using safely encoded exact equality | Name, RegulationId, effective-date fields and current HDL key fields needed for identity validation | Follow all pages and compare only supplied RegulationId exactly against RegulationId when present, otherwise supplied Name exactly against Name at the resolved start date; follow the Identity Resolution Contract below | Verified row identity, current sample-supported key values, effective-date context, completeness, sanitized evidence references; retain identifiers internally | No exact match, multiple matching rows, failed read, or incomplete pagination blocks artifact preparation and loader handoff; advisory warning acceptance cannot bypass identity resolution |
| validate_translation_language_names | Independently for every supplied benefitRegulations.translations.LanguageName and benefitRegulations.translations.SourceLanguageName; repeat on final values after revalidation and refresh stale evidence on resume | Target environment and the exact supplied value for each field of each translations child row | GET /fscmRestApi/resources/11.13.18.05/languagesLOV | Description | Follow all pages and compare each supplied value exactly against Description. Do not trim, case-fold, use partial matching, substitute a language code, or add an effectiveDate parameter. Each supplied field must have at least one exact match; an omitted field remains subject to current HDL sample requirements | Per-row, per-field validation result, match count, completeness, and sanitized evidence references; preserve the supplied names without filling or deriving other fields | Zero exact matches blocks validation for that field. Multiple exact matches satisfy value membership without choosing a record or deriving an identifier. Failed reads or incomplete pagination leave validation unverified and block handoff; warning acceptance cannot bypass this check |
| find_regulations_by_name | Create or edit explicitly changes Name; repeat for exact selected Apply values and final evidence | Target environment, exact candidate Name, resolved EffectiveStartDate (supplied or defaulted under ora_defaulting_rules.md), original validated user key when applicable | GET /hcmRestApi/resources/latest/benefitRegulations with q=Name='<escaped exact Name>' and effectiveDate=<resolved start date in YYYY-MM-DD> | Name and current documented user-key/effective-date fields needed to verify self-exclusion; retain any returned identifiers internally | Follow all pages; compare exact Name at the resolved start date; exclude an edited regulation only when current evidence verifies that it satisfies the original user key; if self-exclusion is unverified, retain the match as advisory unverified/conflict evidence while retaining the mandatory identity-resolution gate; do not trim, case-fold, choose a first match, or broaden to another date | Application conflict result, completeness, date, sanitized evidence references; no payload defaults or automatic identity selection | Zero other matches means no application conflict at that date, not universal uniqueness; one or many other exact matches mean advisory conflict. Failure, incomplete pagination, or unresolved evidence means uniqueness unverified; display a warning that can be explicitly accepted |

## Identity Resolution Contract

For parent regulation Update, Correction, Delete (ZAP), and End date, require at least one of
`Name` or `RegulationId` to identify the existing row. Use the resolved
`EffectiveStartDate` as `effectiveDate`, preserving a supplied date and applying
`ora_defaulting_rules.md` only when it is omitted. Normalize it before lookup.

- If only Name is supplied, match it exactly against the resource's Name field.
- If RegulationId is supplied, match it exactly against the resource's RegulationId field.
- If both are supplied, use only RegulationId to validate the row's identity.
  Do not filter by Name or require it to match the returned row for identity
  resolution. A differing Name does not create an identity conflict.
- Follow every result page and require exactly one matching row as of that date.
  Do not trim, case-fold, use partial matching, select a first match, fall back to
  another field or date, or treat an incomplete response as a resolved identity.
- For a rename, use RegulationId when supplied, otherwise the original identifying Name, keeping the
  proposed Name separate. Reuse the resolved identity to validate HDL keys and
  verify self-exclusion in advisory uniqueness checks.

This mandatory lookup is separate from `find_regulations_by_name`, which checks
advisory name uniqueness for Create or rename. A failed or ambiguous identity
lookup cannot be accepted as an advisory warning. Do not add REST-only fields
to a DAT section; populate only keys supported by its current HDL sample.

## Child Row Identity Exemption

Do not invoke resolve_regulation_identity for regulatoryBodies or translations
child rows on Update, Correction, Delete (ZAP), or End date. Follow the Child Row
Identity Exemption in ora_input_validation.md and pass supplied child values
through with the existing defaults and loader checks. For child-only requests,
RESOLVE_IDENTITY returns not_applicable without an identity lookup; parent
references alone do not make a parent row a mutation target.

## Lookup Execution Rules

| Situation | What Happens |
| --- | --- |
| Selected read-only route | Invoke core.fusion-api.rest-api-client using its standard Fusion REST adapter and authentication rules only at these lookup nodes, after target identity, privileges, required inputs, catalog support, and query checks. Preserve core.data-loader as the sole mutation route. No live call is made by authoring or plan validation. |
| Query safety | Escape Name query literals and validate RegulationId against the current resource field type; encode all query parameters through the client; never interpolate raw input into a URL. Use the resolved start date, applying ora_defaulting_rules.md before lookup when EffectiveStartDate is omitted. Never replace a supplied date or silently recalculate a persisted default. An unresolved required date or ambiguous target environment remains a mandatory input blocker. |
| Evidence and failure | Persist sanitized status, stage, failure class, environment, date, safe artifact references, and next action under the invoking project. Do not expose credentials, tokens, opaque IDs, or sensitive response payloads. For read failure follow ora_error_handling.md; never invent a success or use a fallback route. |
| Final check | RECHECK_NAME also rechecks exact resulting names within user input after Apply. If not applicable, perform no application call. Refresh time-sensitive evidence on resume and compare its substantive result with acknowledged evidence. |
| Translation language checks | Invoke validate_translation_language_names only through the selected read-only core client route. Validate both fields independently across all supplied child rows, even when one passes or neither parent Name nor dates change. With neither field supplied, make no language lookup call and retain current sample required-field checks. Reuse a complete response within the same target and validation pass; recheck changed final values and refresh stale evidence on resume. A translation lookup failure is mandatory, unlike advisory regulation-name uniqueness. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BEN_REG.RESOLVE_IDENTITY | decision | 32 | reference_lookup | matched->BEN_REG.LOOKUP_TRANSLATION_LANGUAGES;not_applicable->BEN_REG.LOOKUP_TRANSLATION_LANGUAGES;invalid->BEN_REG.HANDLE_ISSUE;unverified->BEN_REG.HANDLE_ISSUE | BEN_REG.CHECK_READINESS | stop | Execute resolve_regulation_identity only for changed parent regulation rows on Update/Correction/Delete (ZAP)/End date using exact supplied RegulationId when present, otherwise exact supplied Name as of resolved EffectiveStartDate; validate resolved current-record HDL keys and block unresolved identity before artifact preparation; regulatoryBodies and translations child rows skip identity checks and retain supplied values; child-only requests, Create, and Read/verify are not applicable |
| BEN_REG.LOOKUP_TRANSLATION_LANGUAGES | decision | 35 | reference_lookup | matched->BEN_REG.ENFORCE_DESIGN;not_applicable->BEN_REG.ENFORCE_DESIGN;invalid->BEN_REG.HANDLE_ISSUE;unverified->BEN_REG.HANDLE_ISSUE | BEN_REG.RESOLVE_IDENTITY | stop | Execute validate_translation_language_names for both supplied translation language-name fields on every child row; all applicable fields must pass before design checks |
| BEN_REG.LOOKUP_NAME | decision | 41 | reference_lookup | checked->BEN_REG.REVIEW_NAME;unverified->BEN_REG.REVIEW_NAME;not_applicable->BEN_REG.REVIEW_NAME | BEN_REG.ENFORCE_DESIGN | stop | Execute find_regulations_by_name for applicable submitted names; read failure yields advisory unverified evidence, never a silent pass |
| BEN_REG.RECHECK_TRANSLATION_LANGUAGES | decision | 45 | reference_lookup | matched->BEN_REG.RECHECK_NAME;not_applicable->BEN_REG.RECHECK_NAME;invalid->BEN_REG.HANDLE_ISSUE;unverified->BEN_REG.HANDLE_ISSUE | BEN_REG.RECHECK_DECISION | stop | Execute validate_translation_language_names on final child values after revalidation; preserve mandatory failure behavior regardless of the advisory Name recommendation decision |
| BEN_REG.RECHECK_NAME | decision | 46 | reference_lookup | checked->BEN_REG.FINAL_WARNINGS;unverified->BEN_REG.FINAL_WARNINGS;not_applicable->BEN_REG.FINAL_WARNINGS | BEN_REG.RECHECK_TRANSLATION_LANGUAGES | stop | Execute find_regulations_by_name for final values after revalidation and repeat input uniqueness; preserve failed or incomplete lookup evidence for final warning |
