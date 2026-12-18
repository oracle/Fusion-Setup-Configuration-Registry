# Reference Lookups

## Provider Delegation

Profile reads belong to core.fusion-api.apps-common.profile-options through
Codex directives. The UOM reference belongs to the documented read-only workflow
of core.fusion-api.rest-api-client. This task owns neither client nor credentials.
P below means each exact fixed profile code in the manifest, never arbitrary
user-controlled path text. Read both profiles for the preservation baseline.
The owning workflow must select these external reads before they run.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_invoice_uom_profile_schema | First read; refresh on schema drift or before create/update | Selected environment; fixed profile resource | Profile Options provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/describe | profileOptionLevels child with LevelName/EnabledFlag/UpdateableFlag; siteProfileOptionValues with LevelValue/ProfileOptionValue; advertised collection POST, item PATCH, Site key defaults and field write support | Confirm actual children and fields; retain selected POST/PATCH/write capability separately from user authorization | Schema-confirmed mapping and method/field capabilities | UOM_PROFILE_SCHEMA_UNAVAILABLE; stop on missing, ambiguous, incompatible or unreadable mapping |
| resolve_invoice_uom_profile_definitions | After schema confirmation; both P values; refresh before create/update and readback | Two fixed profile codes | Profile Options provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/{P} | ProfileOptionName, ApplicationShortName, StartDateActive, EndDateActive, SqlValidation if exposed, child links and any parent level aliases | Exact case-sensitive identity and ApplicationShortName=PJB; retain activation facts; validate returned links against configured HTTPS origin and exact fixed resource | Definition business baseline for both profiles | UOM_PROFILE_STATE_UNAVAILABLE; do not select another profile or infer absence from a failed read |
| resolve_invoice_uom_profile_levels | After definitions; both P values; refresh before create/update and readback | Fixed profiles; schema-confirmed profileOptionLevels child | Profile Options provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/{P}/child/profileOptionLevels | LevelName, EnabledFlag, UpdateableFlag, count, hasMore, limit, offset | Complete all pages; unique level identities and Y/N flags; exactly one SITE; retain Product/User evidence. Compare exposed parent aliases with child values; absence of aliases is allowed | Both level baselines and Site flags | UOM_PROFILE_STATE_UNAVAILABLE on missing/ambiguous/invalid/incomplete/conflicting evidence; never assume Y |
| resolve_invoice_uom_site_state | After levels; both P values; refresh before create/update and readback | Fixed profiles and key SITE | Profile Options provider GET /fscmRestApi/resources/11.13.18.05/profileOptions/{P}/child/siteProfileOptionValues; if exactly one SITE row, GET same path /SITE | LevelValue, ProfileOptionValue, item links, count, hasMore, limit, offset | Complete collection pagination; zero rows means configured absence, one must be exact SITE and agree with independent item read; reject multiple/wrong-key rows. Preserve exact raw value including null/blank observations | Presence/absence, exact stored code and existing identity for both profiles | Report unset for an absent unrequested profile or view; select create preview for confirmed requested absence plus explicit eligible code; UOM_PROFILE_STATE_UNAVAILABLE for ambiguity, mismatch, failed/incomplete reads; never infer absence from errors |
| resolve_invoice_uom_choices | After current-state classification; for changed supplied codes; refresh before their create/update | Selected environment and same session language; exact requested UOMCode | Core REST reader GET /fscmRestApi/resources/11.13.18.05/unitsOfMeasure with fields=UOMCode,UOM,Description,UOMClass,DisableDate,DerivedUnitParentCode and onlyData=true | UOMCode, UOM, Description, UOMClass, DisableDate, DerivedUnitParentCode plus pagination envelope | Complete all pages; require requested fields to be present even when null; retain only DisableDate=null and DerivedUnitParentCode=null; deduplicate identical repeated records by exact UOMCode, block conflicting duplicates. Match requested code case-sensitively. General label=Description; labor label=UOM; preserve empty labels with nonempty codes. No Hours/class/item/BU filter | One eligible exact code and its labels/class per changed profile; same reference set for both | UOM_REFERENCE_UNAVAILABLE for failed, incomplete, missing-field, conflicting-duplicate or unqualified reference evidence; UOM_CODE_NOT_ELIGIBLE only for proven no-match after complete target-qualified read; never create a UOM |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Target qualification | Before using REST no-match as authoritative, require retained same-target/session-language UI dropdown code/label parity evidence. Requalify on environment, language, service/schema or profile validation-query change; if qualification is absent or stale, return UOM_REFERENCE_UNAVAILABLE, not invalid input |
| Qualification boundary | A retained UI inspection qualifies this reference mapping; it does not prove write privilege, successful mutation, persistence or a downstream invoice result. UI inspection is development qualification, not an automated runtime fallback |
| Pagination | Follow supported offset/limit or validated same-origin next links until hasMore=false. Stop on non-progress, inconsistency, transport error or partial results. Do not forward credentials to another origin |
| Null eligibility | Any nonnull DisableDate is excluded, including future dates. Any nonnull DerivedUnitParentCode is excluded. Do not substitute an active-as-of-today interpretation |
| Exact no-op or view | Skip the UOM choices lookup when no requested code differs; report observed configuration without rewriting an obsolete value or claiming current eligibility |
| Operation selection | For either profile: confirmed zero rows plus explicit eligible requested code selects create; exactly one SITE row selects update when different or ALREADY_MATCHES when equal. A null existing value is not absence. Refresh before dispatch; drift invalidates approval, and write failure never switches POST/PATCH automatically |
| Reference failure ownership | A failed or incomplete reader is an implementation problem, never proof that the customer's code is invalid |
| Independent readback | Rerun definition, level and Site-state reads after each accepted create or update; verify requested code and preservation of both profiles' business baselines, allowing server-managed audit changes |
| Mutation authorization | GET success, level flags and advertised POST/PATCH do not prove privilege. Delegate authorization to the common Profile Options workflow without adding a privilege lookup, attestation or probe write |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJBUOM.READ_SCHEMA | step | 2 | reference_lookup | resolved->PJBUOM.READ_DEFINITIONS;failure->PJBUOM.HANDLE_ERROR | PJBUOM.VALIDATE_INPUT | stop | Execute resolve_invoice_uom_profile_schema |
| PJBUOM.READ_DEFINITIONS | step | 3 | reference_lookup | resolved->PJBUOM.READ_LEVELS;failure->PJBUOM.HANDLE_ERROR | PJBUOM.READ_SCHEMA | stop | Execute resolve_invoice_uom_profile_definitions |
| PJBUOM.READ_LEVELS | step | 4 | reference_lookup | resolved->PJBUOM.READ_SITE_STATE;failure->PJBUOM.HANDLE_ERROR | PJBUOM.READ_DEFINITIONS | stop | Execute resolve_invoice_uom_profile_levels |
| PJBUOM.READ_SITE_STATE | step | 5 | reference_lookup | resolved->PJBUOM.READ_UOM_CHOICES;failure->PJBUOM.HANDLE_ERROR | PJBUOM.READ_LEVELS | stop | Execute resolve_invoice_uom_site_state |
| PJBUOM.READ_UOM_CHOICES | step | 6 | reference_lookup | resolved->PJBUOM.CHECK_DEPENDENCIES;failure->PJBUOM.HANDLE_ERROR | PJBUOM.READ_SITE_STATE | stop | Execute resolve_invoice_uom_choices for changed codes; skipped with resolved outcome for view or exact no-op |
