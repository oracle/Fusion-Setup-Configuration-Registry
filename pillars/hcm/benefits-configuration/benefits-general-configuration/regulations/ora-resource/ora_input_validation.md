# Benefit Regulations Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
| --- | --- | --- | --- | --- | --- |
| Requested operation | Create, Update, Correction, End date, ZAP, or Read/verify | Block before artifact preparation | Supply one supported operation | Every request | |
| HDL object route | `benefitRegulations` | Block before preflight | Use the task-mapped object only | Every request | |
| Current HDL sample | Current `benefitRegulations` Data Loader sample | Block artifact preparation | Retrieve the current sample through `core.data-loader` | Any mutation | |
| Date-effective context | Supplied or defaulted EffectiveStartDate normalized to YYYY-MM-DD for Create/Update/Correction/End date/ZAP, plus explicit EffectiveEndDate for End date or explicit destructive intent for ZAP | Block | Provide an unambiguous date or confirm its format, or provide destructive intent | Any mutation | |
| User key | User key accepted by the current section's HDL sample, satisfied by the current record under the User Key Validation Contract below | Block if missing, mismatched, or ambiguous | Resolve identity using only RegulationId when supplied, otherwise Name, as of EffectiveStartDate, then supply the sample-required key values | Parent regulation Update, Correction, End date, Delete (ZAP); child rows use the Child Row Identity Exemption | |
| Immutable load artifact | Preflighted DAT or ZIP derived from the current sample | Block upload or initiation | Rebuild and preflight the artifact | Any mutation | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
| --- | --- | --- | --- |
| Translation child action and effectiveOf | Apply ora_defaulting_rules.md before validation: always set RestAction=PATCH and effectiveOf exactly RangeMode=CORRECTION, replacing any supplied values. Verify this exact pair in prepared source and final DAT; reject extra range directives or inherited parent actions in the final artifact. Retain current sample field and relationship checks | Every included benefitRegulations.translations child row | |
| Translation LanguageName | Require a successful validation result for this field on each supplied translations child row before artifact preparation or loader handoff; an invalid or unverified result blocks. Preserve current HDL section and required-field checks | benefitRegulations.translations.LanguageName is supplied | validate_translation_language_names |
| Translation SourceLanguageName | Require a successful validation result independently of LanguageName on each supplied translations child row before artifact preparation or loader handoff; an invalid or unverified result blocks. Preserve current HDL section and required-field checks | benefitRegulations.translations.SourceLanguageName is supplied | validate_translation_language_names |
| DateEffectivity metadata | Ignore the DateEffectivity property regardless of value, including null or absence; do not block, request an override, or require warning acknowledgement for this property. Continue validating required section fields and supported operations | Every request | |
| Date format | Normalize unambiguous user-provided effective dates to YYYY-MM-DD using the Date Normalization Contract below before validation, lookup, effectiveOf derivation, or artifact preparation; reject invalid dates and clarify ambiguous dates | Any supplied effective date | |
| EffectiveEndDate default | Before validating or normalizing dates, ignore any supplied Create EffectiveEndDate and follow the notice-and-proceed rule in ora_defaulting_rules.md; do not reject its format or range. After section metadata confirms the field, always emit 4712-12-31 for Create. For Update or Correction preserve a supplied valid ISO EffectiveEndDate and emit 4712-12-31 when it is omitted. Require an explicit EffectiveEndDate for End date; do not apply the default to ZAP | A date-effective benefitRegulations row is prepared | |
| Per-section effective contract | Confirm effectiveOf availability and supported operation separately for every included section from the current sample; reject missing or ambiguous metadata and effectiveOf on a section that does not expose it | Every included DAT section | |
| Effective context | For parent rows derive `effectiveOf` from the operation; for translations always use exactly RangeMode=CORRECTION under the child defaults; require every date component in the final value to be valid `YYYY-MM-DD`; reject free-form or mismatched values | Any date-effective row | |
| End-date action | Require exact `RestAction=PATCH` paired with `effectiveOf=RangeMode=END_DATE;RangeEndDate=<normalized EffectiveEndDate>` in the prepared source and final DAT. Block `DELETE`, `UPDATE`, blank, or any other action for this operation; retain current-sample validation | Parent End date (`END_DATE`) | |
| EffectiveStartDate default | When the user omits `EffectiveStartDate`, default it to today's date in the user's timezone at intake as `YYYY-MM-DD`, without asking for confirmation. Preserve a supplied valid date. Apply the default before validation, name lookups, and effectiveOf derivation for Create, Update, Correction, End date, and Delete (ZAP). Show and persist the resolved date and reuse it on resume rather than silently recalculating today. Do not add a start-date field to a section that does not expose it. | Create, Update, Correction, End date, ZAP | |
| Unsupported operation | Reject DELETE_CHANGES before artifact preparation, even if the current sample exposes it | Every request | |
| Existing record | Require successful resolve_regulation_identity under ora_reference_lookups.md at the supplied or defaulted EffectiveStartDate, then validate the resolved record against the user key under the contract below | Update, Correction, End date, Delete (ZAP) | |
| ZAP | Require explicit destructive intent and current-sample support | ZAP | |
| DAT contract | Reject a filename, section, header, relationship, key, action, or attribute not accepted by the current sample | Any mutation | |
| Final artifact | Inspect the final immutable DAT member; require derived `effectiveOf` on every row whose section exposes it and verify it is absent from every section that does not expose it | Before preflight or approval | |
| CSV route | Reject CSV as a substitute route because catalog support is `N` | Every request proposing CSV | |

## Child Row Identity Exemption

For `benefitRegulations.regulatoryBodies` and `benefitRegulations.translations`
child rows, skip row identity lookup and current-record user-key evidence checks
for Update (update), Correction (correct), Delete (delete/ZAP), and End date
(end_date/END_DATE). Pass the user-supplied child values to `core.data-loader`
without resolving, replacing, or requiring verification of the existing child
row's identity. A child-only request does not trigger parent identity resolution;
retain supplied parent references required by the current HDL sample. If a parent
regulation row is also changed, resolve that parent's identity separately.
Retain current sample required-field, key-shape, relationship, date, language,
preflight, and approval checks. Translation Child Defaults still apply:
`RestAction=PATCH` and `effectiveOf=RangeMode=CORRECTION`.

## User Key Validation Contract

For parent regulation Update, Correction, End date, and Delete (ZAP), first resolve the existing
row under the Identity Resolution Contract in `ora_reference_lookups.md`.
Obtain user-key fields and required parent-key relationships from the current
section's HDL sample and validate the resolved record against those keys.
For a key-changing edit, use only RegulationId when supplied, otherwise the original Name, for identity
resolution; validate the proposed values separately against the sample.
Missing sample-required keys, a mismatch, unresolved identity, or unavailable
current-record evidence blocks preparation. Do not choose the first match.
Revalidate when keys, target environment, or effective date change, or when
evidence is stale on resume. Retain all operation and approval gates.

## Date Normalization Contract

| Situation | What Happens |
| --- | --- |
| Scope and order | Discard user-supplied Create EffectiveEndDate under ora_defaulting_rules.md before normalization. Normalize the remaining resolved EffectiveStartDate (supplied or defaulted under ora_defaulting_rules.md), EffectiveEndDate, and operation dates before validation, application lookups, effectiveOf derivation, or DAT generation. On Apply and resume, normalize changed dates again. Use the same normalized value consistently in lookups and artifacts. |
| Unambiguous input | Accept valid YYYY-MM-DD unchanged. Convert year-first dates with slash separators or unpadded month/day, such as 2026/10/5 or 2026-10-5, to 2026-10-05. Convert explicit month-name dates such as 15 October 2026 to 2026-10-15. Preserve the calendar date; pad month and day to two digits. |
| Numeric day/month input | Use a user-confirmed source date format when supplied. Without one, accept a numeric day/month date only if exactly one interpretation is a valid calendar date; otherwise ask the user to confirm the date or source format. For example, 05/06/2026 requires clarification rather than a guessed locale. Do not infer format from workstation locale or timezone. |
| Invalid or incomplete input | Reject impossible calendar dates, including invalid leap days, missing date components, and two-digit years. Request a complete valid date; never roll values into another month or guess a century. Required blank dates still follow the EffectiveStartDate default and explicit End date requirements. |
| Time-bearing input | Ask for the intended calendar date for timestamps, times, or timezone-bearing input. Do not silently truncate a time or shift the date across timezones. |
| Disclosure and final checks | Show original-to-normalized date mappings in the validation summary. Normalization changes representation only and does not select a new business date. Validate final dates, date relationships, parent current-record user-key validation and supplied or defaulted effective-date context, and current sample constraints. A changed effective date invalidates prior lookup/warning evidence, artifact preflight, and approval as applicable. Persist only sanitized evidence under the existing project policy. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BEN_REG.VALIDATE_REQUEST | decision | 10 | validate_input | valid->BEN_REG.APPLY_DEFAULTS;invalid->BEN_REG.HANDLE_ISSUE | none | stop | Ignore the DateEffectivity metadata property; ignore supplied Create EffectiveEndDate before validation and normalization under ora_defaulting_rules.md; normalize remaining unambiguous user dates to YYYY-MM-DD under Date Normalization Contract, clarify ambiguity, then validate operation, object, per-section contract, key inputs, and date context; apply parent identity resolution only to changed parent rows; skip regulatoryBodies and translations row identity checks and retain supplied child values under the Child Row Identity Exemption; apply Translation Child Defaults before validating included child rows and verify exact RestAction=PATCH with effectiveOf=RangeMode=CORRECTION only in the prepared source and final DAT; for parent End date (END_DATE), require exact RestAction=PATCH paired with the derived END_DATE effectiveOf in the prepared source and final DAT |
| BEN_REG.RECHECK_DECISION | decision | 44 | validate_input | valid->BEN_REG.RECHECK_TRANSLATION_LANGUAGES;invalid->BEN_REG.HANDLE_ISSUE | BEN_REG.REVIEW_NAME | stop | Stage only exact displayed selected Apply values; revalidate changed values, metadata, keys, parent current-record user-key validation, dates, and source integrity; Keep as configured and Skip preserve submitted values; duplicate names alone are advisory |
