# Billing Cycle Reference Lookups

Fusion is the authority for current state. These resolvers use declared core
or shared workflows; they are not task-local transports. Read failures never
prove absence. The rule graph must not create an export job, recursively invoke
a loader, refresh configuration or launch a browser as a lookup fallback.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.BC.LOOKUPS | step | 20 | reference_lookup | resolved->PJB.BC.DEPENDENCIES;issues->PJB.BC.ERROR | PJB.BC.INPUT | stop | Resolve applicable current state and choices; template-only review needs no setup-data read |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| read_billing_cycle_system_date | A create batch has at least one omitted StartDateActive, before defaulting and preview | Current execution system clock and its configured IANA timezone; selected project execution context | Capture one zoned instant from the actual system clock, retain its numeric UTC offset and IANA timezone, and derive its local ISO calendar date. Use that single batch snapshot for all omitted create dates. No Fusion read, lookup code, exported fixture date, guessed timezone or private framework helper supplies this value | system_date_snapshot with captured_at, timezone, utc_offset, calendar_date, clock_source and batch binding; invalid/missing timezone or unavailable clock blocks defaulting | No clock or unambiguous configured IANA timezone blocks only affected omitted-date creates; ask for an explicit business date or resolve system context. Never default explicit blank/null or any omitted update date |
| read_billing_cycle_seed_catalog | Every create and update, before identity eligibility | All eight exact English Names in Oracle Seeded Billing Cycle Names below; source-series and verification date retained with this package | Compare proposed create Name or exact update identity against every catalogue Name using a seed key: NFKC-normalize, trim and case-fold both values. This seed key is separate from the case-preserving custom key used by read_billing_cycle_collision_inventory. A seed-key match is a known seed-name collision even if exported; any known seeded-origin or renamed-seed evidence also blocks update. Never classify from Type, dates, numeric IDs or suffixes | known_seed_name_collision or not_in_seed_catalog; matched source Name/line, comparison kind and provenance; catalogue_valid and known_seeded_origin findings. This is a name policy, not a live database seed flag | Any exact/normalized seed-name match blocks create and update for the whole artifact. No match is only not in this snapshot; update eligibility additionally requires the exact fresh exported baseline. Missing, malformed, duplicate, stale-for-context or provenance-free catalogue blocks; stale-for-context requires concrete conflicting seed evidence, not merely a newer release or changed environment under the forward-compatibility policy |
| read_billing_cycle_collision_inventory | Every create and final preapproval freshness check | Validated read_billing_cycle_seed_catalog plus read_billing_cycle_baseline from the same selected target; complete populated unfiltered parent/translation members, completed process, capture time and ZIP hash | Build the accepted inventory from all eight catalogue Names, every exported parent Name and every exported translated Name. Apply read_billing_cycle_seed_catalog to each proposed Name. For custom parent, translated and batch Names use a custom key: NFKC-normalize and trim without case-folding. Compare each proposed custom key against every exported parent/translated custom key and all other proposed Names. Exact duplicates and equal custom keys block; names differing only by letter case are distinct and do not collide. Normalization is comparison-only: preserve the original Name bytes in native values and exact parent links; never trim, case-convert or substitute an identity. Require catalogue validity, exact task/target, complete export schema/joins and freshness; preserve provenance and comparison kind for each match. These are skill comparison policies, not a universal database collation claim | coverage_policy_verified, policy seed_catalog_plus_unfiltered_fsm_export, per-row collision/ambiguity and absence_verified_under_policy, source/capture/hash evidence. Neither output is independent global seeded-status or all-release coverage proof | Any seed-key match, exact duplicate or equal custom key in exported parents, translations or the proposed batch blocks create for the whole artifact. A case-only custom-name difference is not a collision. Missing, failed, filtered, malformed, ambiguous or stale evidence blocks; neither export-zero alone nor prefix/random suffix/receipt/approval can substitute |

## Oracle Seeded Billing Cycle Names

This is the complete eight-name English list in the reviewed
BillingCycleSD.xml (source path: fusionapps/prj/pjf/db/data/PjfAllSetup/BillingCycleSD.xml)
source snapshot. Its minimum validity baseline is Oracle Fusion 26D
(11.13.26.10.0); the same eight English names are established in source series
FUSIONAPPS_11.13.26.10.0_LINUX.X64,
FUSIONAPPS_11.13.27.01.0_LINUX.X64 and
FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64. These labels record source provenance,
not a runtime release allowlist. Source verification dates are 2026-11-23
(26.10/27.01) and 2026-11-24 (development series).

The authoring policy treats this maintained list as stable for 26D and later
releases unless concrete contrary seed evidence is identified. A newer release
or changed environment alone must not create a seed-release blocker or ask end
users to verify delivered source. The skill maintainers own investigation and
reviewed catalogue updates when conflicting/additional seed definitions become
known. This is a forward-compatibility policy, not independent verification of
every future release or a live target seed flag. It does not waive current
lookup availability, native schema, export completeness, identity, collision,
approval or operation-specific qualification checks. Translated names and renamed
seeded records remain outside any exhaustive coverage claim.

| Oracle Seeded Name | Source Line |
|---|---|
| Immediate | 74 |
| Daily | 109 |
| Weekly | 144 |
| Biweekly | 179 |
| Semimonthly | 214 |
| End of the month | 249 |
| Fifteenth of the month | 284 |
| Quarterly | 319 |

| Catalogue Condition | What Happens |
|---|---|
| Name matches catalogue and is absent from FSM export | Report known Oracle seed-name collision and reject create and update; export omission does not override the catalogue |
| Name is returned by FSM export | Reject create. For explicit update, a catalogue match or known seeded-origin evidence blocks; otherwise require the exact unique fresh parent and supported delta. Export presence alone never overrides seed protection |
| Name matches neither catalogue nor export | For create, the combined resolver may establish absence_verified_under_policy only after all seed/export/translation/batch and freshness checks pass. For update, missing exported identity blocks. Do not call this a live seed flag or independent proof of all-release absence |
| Selected target is 26D or later, including a future release or changed environment, with no concrete contrary seed evidence | Treat the maintained seed list as valid under the forward-compatibility policy. Do not block solely on release/environment change, require a per-release source receipt or ask end users to verify seeded definitions. Continue all normal current-target checks |
| Concrete evidence of additional/changed seeded definitions, renamed seeded origin or corrupt catalogue | Block the affected proposal and route source investigation and reviewed catalogue maintenance to skill maintainers. Never guess names, disregard known seeded origin or silently change source rows |
| Selected target predates 26D or its release cannot be established | The stated minimum-validity policy does not establish coverage; obtain applicable compatibility evidence through the owning workflow before relying on this catalogue |
| Customer-facing choices | These names are protected identities, not a Type/interval/weekday choice list. Continue resolving those choices through read_billing_cycle_choices |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| read_billing_cycle_choices | Preparing or qualifying a create, changed Type or changed interval/weekday selection | Selected environment and language; exact LookupType PJF_BILLING_CYCLE_TYPE, ORA_PJF_BILLING_CYCLE_INTERVAL or PJF_WEEK_DAYS | GET /fscmRestApi/resources/11.13.18.05/standardLookups/{LookupType}/child/lookupCodes through core.fusion-api.apps-common.lookups and its documented core REST workflow; pass limit and offset as query arguments | LookupCode, Meaning, EnabledFlag, StartDateActive, EndDateActive; returned paging links/hasMore | Require the exact selected type's complete relevant pages and unique code. For billing-cycle type/interval enforce EnabledFlag=Y. Retain start/end bounds as source facts; do not evaluate them against an invented application date or client clock. Current date effectiveness is established only by verify_billing_cycle_active_choice. Preserve weekday ordering and Sunday=1; do not substitute labels for codes | Current candidate code/meaning, effective-date facts and target-bound read evidence; candidate resolution alone is not active-choice verification | Zero matching requested codes, duplicate identity, incomplete paging or unsupported schema blocks. Stop on 401/403 through the owning auth/privilege workflow; no category switch to bypass denial |
| verify_billing_cycle_active_choice | After candidate resolution, before final preapproval validation for each selected Type, interval or weekday choice | Same selected environment/profile and exact LookupType/candidate LookupCode returned by read_billing_cycle_choices; applicable BOSS scope | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/standardLookupCodes/$views/lookupLOV through core.fusion-api.rest-api-client scripts/boss-rest_client.py; pass lookupType, $limit and $offset as repeated --query arguments. Omit activeDate and currentValue on every page; no request body | lookupType, lookupCode, meaning; items and hasMore | Fusion supplies the view's documented current-date default and filters enabled/effective choices on the server. Retrieve complete pages using $limit/$offset and require exactly one item matching both exact lookupType and candidate lookupCode. An absent candidate is inactive/unavailable, never an invitation to bypass the view. Do not infer a numeric application date from the result or send currentValue, which could force inclusion | active_choice_verified, exact matched code/meaning, server_date_policy default_activeDate, omitted override parameters and target-bound request/page evidence; no numeric application date is required | Missing boss_scope, authorization failure, unavailable view, malformed/incomplete pages, zero or multiple exact matches blocks the affected proposal. Stop through the owner; never substitute OS date, HTTP Date, export timestamp, source-code date, manual UI or an unfiltered collection as active-choice proof |
| read_billing_cycle_baseline | Pre-import collision/identity and before-state checks; separately after terminal completion for actual readback, never both phases within one pre-import Task Hook evaluation | Selected environment and language, exact reviewed Name, a completed same-task setup-data export ProcessId newly acquired by shared.setup-export.task-level-export for the current execution run after target/operation binding and before validation; for readback a separate new process acquired after terminal import completion; exact task ownership, release, completeness, capture/run binding and export time | GET /fscmRestApi/resources/11.13.18.05/setupTaskCSVExports/PJB_MANAGE_BILLING_CYCLES/child/SetupTaskCSVExportProcess/{ProcessId}/child/SetupTaskCSVExportProcessResult/{ProcessId}/enclosure/FileContent through shared.setup-export.task-level-export's documented result-download workflow | Original ASM metadata and both native parent/translation members; Name, Description, Type, dates, all five slots, preserved attributes; Language, SourceLang and translated texts where exported | Validate original task/environment/status and complete current relevant record scope before matching exact Name/current language. Zero means not found within this export only; it never independently proves global absence. One identifies a returned cycle; multiple block. Return exactly matched US/US row, parent-to-English Name/Description equality, every affected Language/SourceLang pair, whether any row has SourceLang other than US, and any text mismatch with US. An update requires exactly one parent with the unchanged exact Name, matched case-sensitively; never substitute a case-only alternative when that exact Name is missing. Join translations by the exact parent-link Name. Use the custom key from read_billing_cycle_collision_inventory to block conflicting parent/translated identities on other parents; a case-only difference on another parent is not ambiguity. Return description_change_safe only when each affected row has SourceLang US, a unique US/US row agrees with parent text, and source-linked text equals US; other language layouts block Description updates unless separately qualified. Nontext updates preserve translation rows and verify them independently. Seed eligibility remains a separate catalogue/design check. A blank template cannot establish absence | Current-state baseline, exact matching Name and target identity when returned, language rows, preserved-state assertions and requested-operation/preservation evidence | Failed, incomplete, stale or wrong-task export is unresolved, not absent. Missing readback target or ambiguous Name/language blocks. Native omission and translated-field preservation need separate current-target qualification; template success is not acceptance |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Baseline acquisition needed | Every create/update execution run requires the outer owning workflow to start and complete a new unfiltered populated export through shared.setup-export.task-level-export after target/operation binding and before collision/update checks and preview. Execution intent includes this baseline-read scope. Bind ProcessId, run/capture time and ZIP hash. Reject cached/prior-run ZIPs even if recent. One export serves all rows in the same unchanged batch; resume of preparation, a newly prepared execution run, target change or intervening/uncertain writes require a new export before approval. Continuing an intact approved-preflight submission is not a new preparation run: do not repeat duplicate/reference checks, acquire another baseline or rerun Task Hook at submission. Known competing changes invalidate the reviewed proposal and require fresh preparation and approval. Readback uses another new export started after terminal import completion; never reuse the pre-import ZIP. This lookup reads the identified result; no export POST inside the rule graph |
| Authentication or credentials | Use the owning workflow and managed external profile cache. Never store tokens, credentials or a cache in the task or project |
| Export completeness | Require exact task/target, completed populated package, zero explicit task criteria, current capture/hash and complete parent/translation members before inspecting returned rows. This establishes only exported-scope coverage; unmodified seeds may be excluded. This export alone never establishes absence. Use read_billing_cycle_collision_inventory to combine the accepted source seed list with every exported parent/translation and batch key; retain the policy scope explicitly |
| Seeded/custom update eligibility | Reject a seed-catalogue/normalized match or any known seeded-origin evidence, even if present in export. Otherwise one exact fresh exported identity is eligible under the maintained seed-name policy, subject to supported fields and language qualification. No creation receipt is required. Missing/ambiguous update identity blocks; never create automatically |
| Readback qualification | Use the owning task-export workflow to read every returned parent and translation for the exact created or updated cycle after its terminal load result. Compare supplied values and every returned Language/SourceLang pair; a missing or ambiguous target or incomplete package fails verification. Verify language initialization through independent readback rather than assuming generated language rows. Independent translation maintenance/preservation is outside English-only scope. Do not treat language rows on unrelated cycles as requested changes; retain them in before/after preservation comparisons. Installed-language completeness and general propagation remain unqualified. Description updates require the applicable safe source-language baseline before submission and exact returned parent/translation text after it. Nontext updates require unchanged text/language rows. Operational handoff requires the design gate's applicable operation-specific evidence; a bounded test retains normal loader approval. No undeclared UI automation |

## Active Choice Authority

The public Oracle 26D [enabled standard lookup view](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-standardlookupcodes-views-lookuplov-get.html)
provides a server-default active date. Use the declared GET with lookupType and
omit both date and current-value overrides. This is an eligibility check, not a
current-date discovery API. Read the core BOSS routing instructions before the
call; use its boss_scope and external managed cache, preserving the selected
properties/profile. Pass dollar-prefixed query keys as literal CLI arguments.
Do not use the standard ADF client for this path or enable a missing lookup/view.
A missing numeric application date alone does not block a verified server-filtered
choice. Missing server-filtered evidence does block. Keep this independent of
the system-clock policy used to fill an omitted create From Date.
