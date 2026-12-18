# Absence Plans Defaulting Rules

The omitted parent create Status defaults to Active by FSCR policy. This is a preparation default, not a claim about the Fusion UI or server default. Validate it through the current status lookup, preserve explicit values, and disclose it in the immutable preview. Maintenance and child association statuses retain their existing rules.

Defaulting guidance uses reviewed plan-creation captures and task-local field mappings, subject to the preparation-policy limits below.

## Defaulting Policy

The source captures document values the client sent in six successful plan creations. They are source-backed preparation candidates, not proven server defaults. Captured policy values are examples only, not permission to fill missing decisions. Except for Active setup status, the fixed Hours UOM and Assignment Processing Level for a new Compensatory plan, No rounding for a new Accrual plan, an explicitly confirmed creation date, and the documented whole-unit rounding-precision default, require supplied policy values or explicit confirmation of the named setting and value. General permission to use defaults is not confirmation of statutory, pay, eligibility, or other policy decisions. The matching plan type and current template/describe support establish technical applicability only. Core data-loader then validates the live loader contract and business values in its own source review and immutable-preview workflow. Never overwrite an explicit requester value.

The parent create `requestedStatus` is the independently retained, lookup-resolved original Status choice (Active only when the requester omits it). Preparation fills an absent `AbsencePlanStatusCode` from that binding and rejects a conflicting or blank value. Never replace a supplied Active choice with Pending while assembling entitlement bands or payments. The model retains `planStatusIntents` for exact final DAT verification; these are internal evidence and never DAT columns.

## DAT Default Application Contract

Build a normalized parent-value set after `refresh_absence_plans_dataloader_template` and `refresh_absence_plans_describe` have both passed. It must contain every requester value and every applicable omitted default from the tables below. Build the compact parent DAT only from that normalized set plus the required loader controls and derived `effectiveOf`.

For every applied default, add a Task Hook `changes` entry with `path`, `before`, `after`, and `reason`; use the business-facing field label in the reason. The `path` must identify the parent DAT field. A default result is not passed if an applicable default has no corresponding change entry.

Before preview, inspect the exact DAT member in the final ZIP. For each applied default, require one matching parent `METADATA` column and the same nonblank value in its `MERGE` row. Stop if a default is missing, blank, duplicated, changed, or replaces a requester value. Do not include a candidate that the current template or describe contract does not expose; retain that outcome as an explicit issue rather than claiming that all defaults were applied.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AbsencePlanStatusCode | Active | Create only: setup status is omitted and current metadata and ANC_SETUP_OBJ_STATUS lookup resolve Active uniquely; disclose it and include the resolved Active status in the immutable preview. Never apply to maintenance | No | resolve_absence_plan_common_lookup_name |
| LegislationCode | No create default | Require supplied or explicitly confirmed jurisdiction for creation; the read-only US discovery default remains unchanged | No | resolve_absence_plan_legislation |
| EffectiveStartDate / RangeStartDate | Current system date in YYYY-MM-DD format | A create request omits both values and the user explicitly confirms the proposed exact date | No; preserve a requester-supplied date |  |
| RoundingRule | ORA_ANC_RND_NONE (No rounding) | New Accrual (`A`) parent create only, when omitted. Preserve explicit values, reject blanks, resolve the exact option through the current named lookup and disclose the default. Do not add RoundingPrecision for No rounding. | No | resolve_absence_plan_common_lookup_name |
| RoundingPrecision | 0 | A requester selects Always round down, Always round up, or Standard rounding and omits Rounding Precision; `0` means whole plan-UOM units with no decimal places | No; preserve a requester-supplied precision | refresh_absence_plans_describe |
| AccrualDefinitionType | M | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| AccrualMethodCode | I | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No; an explicit method must be resolved and retained | resolve_absence_plan_default_profile |
| AccrualNegativeBalanceFlag | false | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| AccrualPostingCode | ORA_ANC_END | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| AnniversaryEventRule | HD | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| AccrualLimitProrateRule; AccrualLimitRule; CarryOverProrateRule; CeilingLimitProrateRule; EligibilityRolloverProrateLimitRule; GTRolloverProrateLimitRule; GTTransferLimitProrateRule; RolloverLimitProrateRule; TransferLimitProrateRule | N | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| CarryOverExpiredFlag; EligibilityRetainCarryoverBalanceFlag; EligibilityRolloverPositiveBalanceFlag; GTEnrollmentNegativeBalanceFlag; GTEnrollmentPositiveBalanceFlag; GTTransferPositiveBalanceFlag; PayAdvancesFlag | false | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| DisableEntitlementOverrideFlag | false | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| StatutoryFlag | false | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| GTRetainCarryoverBalanceFlag | true | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| BalanceTransferRule | ORA_ANC_GT_SAME_PLAN_ONLY | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| DisbursementIncrementFlatAmount; DonationIncrementFlatAmount; EligibilityRolloverPlanConversionRate; GTRolloverPlanConversionRate; RolloverPlanConversionRate | 1 | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| EligibilityRolloverLimitRule; GTRolloverLimitRule; RolloverLimitRule | ORA_ANC_NOT_APPLICABLE | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| EnrollmentEndRule; EntitlementEndRule | E | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| EnrollmentStartRule | E | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| EntitlementDefinitionType | M | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| EntitlementStartDate | ASD | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| ExpirationTermCode | ORA_ANC_EXP_NONE | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| GTTransferLimitRule; TransferLimitRule | ORA_ANC_UNLIMITED | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| OverlapCode; RollBackwardEndRule; RollForwardStartRule | S | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| PeriodUOM | D | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| AbsencePlanUOM | H (Hours) | New Compensatory (ORA_ANC_COMP) parent create only, when truly omitted and the current template/describe expose the field. This is a fixed UI setting; do not request a different choice. Disclose Hours in preview. Explicit unsupported or blank values fail. | No | resolve_absence_plan_common_lookup_name |
| ProcessingLevelCode | A (Assignment) | New Compensatory (ORA_ANC_COMP) parent create only, when truly omitted and the current template/describe expose the field. This is a fixed UI setting; disclose Assignment in preview. Explicit unsupported or blank values fail. Other plan types retain the supplied-policy or explicit-confirmation rule. | No | resolve_absence_plan_common_lookup_name |
| ProrationRule | N | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| RolloverLimitFlatAmount; TransferLimitFlatAmount | 0 | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| VestingPeriodUOM | C | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |
| ManagerBalanceDisplay; WorkerBalanceDisplay | ORA_ANC_DISPLAY | Only when the policy supplies this value or the user explicitly confirms this named setting and value, it applies to the selected plan type, and the current contract permits it | No | resolve_absence_plan_default_profile |

The plan-term guard is important: the source page distinguishes AbsencePlanPeriodType A from all other period types. For period type A, the captured UI rule excludes NOT_APPLICABLE; for every other period type it excludes ORA_ANC_MNTLY_ANN_DT. This period-type A is not the Accrual plan-type code A, and it is also distinct from Balance Frequency Source. A Calendar plan term and its calendar anchor do not choose Person primary frequency or a Repeating Period. Core data-loader must validate the final selected code in its current loader workflow.

`DisableEntitlementOverrideFlag` maps to the REST field titled **Disable payment percentage override**. `StatutoryFlag` maps to the REST field titled **Enable concurrent entitlement**. Include each in a compact DAT only for its explicit request or explicit confirmation of that named setting and value; never substitute one for the other.

The captured `AccrualMethodCode` value `I` is evidence only for Incremental. It is not a generic Accrual Method fallback and must not replace an explicit request such as Front-loaded. Resolve an explicit business label to a current target-contract-valid code, preserve that code in the compact DAT, and stop before preview when that mapping is unavailable.

## Conditional Rounding Precision

Resolve the selected Rounding Rule first. When it is Always round down
(`ORA_ANC_RND_DWN`), Always round up (`ORA_ANC_RND_UP`), or Standard rounding
(`ORA_ANC_RND_STND`), `RoundingPrecision` is conditionally required. Preserve an explicit requester value. If it is omitted, apply `RoundingPrecision=0` as the
documented whole-unit default and disclose `Rounding Precision: Whole units (0
decimal places)` in the plain-language summary. Add the normal Task Hook change
entry and verify that both `RoundingRule` and `RoundingPrecision` occur once in
the same compact parent `METADATA` and `MERGE` row. Do not treat a template's
global optional flag as proof that the dependent value can be omitted. For No
rounding (`ORA_ANC_RND_NONE`), do not add a precision merely from this rule;
retain an explicitly supplied current-contract-valid value or omit it.

## Date-Effective Operation Mapping

Treat EffectiveStartDate as a normalized business input, not as a physical parent or child Data Loader attribute. Derive effectiveOf for the parent and every included supported child/DFF row. Never accept effectiveOf as a free-form input. A create may use the current system date for an omitted business effective start date only after explicit user confirmation; do not default a date, range, deletion scope, or destructive choice for a non-create operation.

| Requested operation | RestAction | effectiveOf | Required input |
|---|---|---|---|
| Create | POST | RangeStartDate=<EffectiveStartDate> | Explicit EffectiveStartDate or the explicitly user-confirmed current-system-date proposal when both EffectiveStartDate and RangeStartDate are omitted; omit physical EffectiveStartDate from the DAT |
| Update | PATCH | RangeMode=UPDATE;RangeStartDate=<EffectiveStartDate> | Exact current identity and explicit EffectiveStartDate business input |
| Correction | PATCH | RangeMode=CORRECTION;RangeStartDate=<EffectiveStartDate> | Exact current identity and explicit EffectiveStartDate business input |
| End date | PATCH | RangeMode=END_DATE;RangeEndDate=<EffectiveEndDate> | Exact current identity and explicit EffectiveEndDate business input |
| Delete changes | DELETE | RangeMode=DELETE_CHANGES;RangeStartDate=<EffectiveStartDate> | Exact current identity, explicit EffectiveStartDate business input, and explicit DELETE_CHANGES scope |
| ZAP | DELETE | RangeMode=ZAP | Exact current identity, explicit destructive intent, and immutable Data Loader approval |

Apply this mapping independently to the exact target section. ZAP requires explicit complete-deletion scope for the selected logical target: whole-plan scope only for `absencePlans`, or the selected logical child for a child section. Child ZAP never authorizes parent deletion. For child ZAP, validate the exact parent relationship and child identity at the recorded lookup as-of date without adding a ZAP range date. The current registered section inventory is `absencePlans`, `absencePlanDDFs`, `absencePlanDFFs`, `accrualBands`, `eligibilityProfiles`, `entitlementBands`, `entitlementBandDetails`, and `events`. A direct child-only operation normally uses the root `METADATA|absencePlans|RestAction` marker without a parent MERGE row and the child's own `RestAction` plus derived `effectiveOf`. A child-only create against an existing plan writes the exact returned parent AbsencePlanId and omits the generated local child identifier. A child non-create writes the child's exact returned identity and parent relationship. A same-archive parent-and-child create instead uses the parent create's normalized name-and-legislation relationship because no parent ID exists yet. For an `absencePlanDFFs` update or correction, include the exact existing `absencePlans` row as an identity-only CORRECTION carrier when a carrier-free archive has returned `PARENT key value is required for orphan REST child`: write only AbsencePlanId, correction effectiveOf at the exact target parent slice start, and RestAction, then write the DFF PATCH for that same plan and operation date. Do not copy parent business values or create a new parent effective row. Do not apply DELETE_CHANGES to `absencePlanDFFs`: live Data Loader evidence classifies that child resource as non-date-effective and rejects the date-range operation even when an identity-only parent carrier is supplied. When deletion of a parent plan's future slice is requested, target only the exact parent `absencePlans` row and let Fusion manage its flex child; verify both parent and DFF readback afterward. When the parent plan itself is end-dated or ZAP-deleted, likewise prepare only the exact `absencePlans` parent row: do not synthesize an `absencePlanDFFs` lifecycle row merely to keep the flex child aligned. After completion, verify the parent result and the DFF child result independently; live end-date and ZAP tests confirm that Fusion applies the parent's lifecycle to its flex child. For any standalone nested `entitlementBandDetails` operation, include its exact existing `entitlementBands` parent as an identity-only CORRECTION carrier when the carrier-free archive has returned `Not Found`: write only the band AbsencePlanId, EntitlementBandId, correction effectiveOf at the returned start of the exact parent-band slice selected at the operation date for a date-scoped action or the recorded lookup as-of date for ZAP, and RestAction. Then retain the detail row's originally requested create, update, correction, end-date, delete-changes, or ZAP controls independently; do not copy band business values or create a new band effective row. Never cascade a parent operation into child rows or convert an unsupported child operation into a different operation. Refresh the registered template and stop if the target section lacks the required operation controls. Create defaults apply only to create; update, correction, end date, delete changes, and ZAP preserve unspecified existing values and never receive create-profile defaults.

When a parent UPDATE establishes a new future effective row and direct children are also changed on that date, stage the parent update first. Wait for terminal success and read back the parent plus any auto-provisioned flex rows before preparing child changes. If a mixed batch already partially succeeded, never replay successful rows: use CORRECTION for an auto-provisioned DFF row that now starts on the target date, and retain UPDATE only for a child whose exact readback still shows no target-date row.

## Conditional Plan-Type Profiles

| Plan Type Code | Captured Examples Requiring Explicit Policy Decision | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| A | AbsencePlanPeriodType C; AbsencePlanUOM H; AccrualVestingCode N; CarryOverRule ORA_ANC_NO_CARRYOVER; CeilingLimitRule N; PayRateFactor 100; RateDateRule ORA_ANC_ABS; RoundingRule ORA_ANC_RND_NONE | No rounding is the documented create default above; all other values are examples only; include each field only when supplied or explicitly confirmed, applicable to the selected type, and current-contract-valid; never apply the profile as a bundle | No | resolve_absence_plan_default_profile |
| ORA_ANC_AGREE | AbsencePlanPeriodType AD; AbsencePlanUOM C; AccrualVestingCode ORA_ANC_NONE; CarryOverRule N; CeilingLimitRule ORA_ANC_NONE | Examples only; include each field only when supplied or explicitly confirmed, applicable to the selected type, and current-contract-valid; never apply the profile as a bundle | No | resolve_absence_plan_default_profile |
| ORA_ANC_COMP | AbsencePlanPeriodType C; AccrualVestingCode ORA_ANC_NONE; CarryOverRule N; CeilingLimitRule ORA_ANC_NONE; PayRateFactor 100; RateDateRule ORA_ANC_ABS | UOM H and Processing Level A are the fixed create settings documented above. All values in this captured-example column still require supplied or explicitly confirmed policy, applicability and current-contract validation; never apply the profile as a bundle. | No | resolve_absence_plan_default_profile |
| ORA_ANC_DON | AbsencePlanPeriodType C; AbsencePlanUOM H; AccrualVestingCode ORA_ANC_NONE; CarryOverRule N; CeilingLimitRule ORA_ANC_NONE; DonationType ORA_ANC_INDIVIDUAL | Examples only; include each field only when supplied or explicitly confirmed, applicable to the selected type, and current-contract-valid; never apply the profile as a bundle | No | resolve_absence_plan_default_profile |
| N | AbsencePlanPeriodType C; AbsencePlanUOM H; AccrualVestingCode ORA_ANC_NONE; CarryOverRule N; CeilingLimitRule ORA_ANC_NONE | Examples only; include each field only when supplied or explicitly confirmed, applicable to the selected type, and current-contract-valid; never apply the profile as a bundle | No | resolve_absence_plan_default_profile |
| Q | AbsencePlanPeriodType RB; AbsencePlanUOM H; AccrualVestingCode ORA_ANC_NONE; CarryOverRule N; CeilingLimitRule ORA_ANC_NONE; EnrollmentStartRule ASD; ManagerBalanceDisplay ORA_ANC_DONT_DISPLAY; WorkerBalanceDisplay ORA_ANC_DONT_DISPLAY; RollPeriodDurationAmount 345 | Examples only; include each field only when supplied or explicitly confirmed, applicable to the selected type, and current-contract-valid; never apply the profile as a bundle | No | resolve_absence_plan_default_profile |

## Fixed Compensatory Controls (Bug 40220992)

Compensatory plans use Hours (AbsencePlanUOM H) and Assignment
(ProcessingLevelCode A). The user-confirmed Compensatory UI disables both
controls; reviewed UI field/provider bindings corroborate create
values H/A and the disabled expressions. These two settings are a narrow
Compensatory exception to captured-policy defaulting, not a profile bundle.

Fill only truly omitted controls for parent create, record one
planDefaultIntents entry per applied value and copy it to Task Hook changes.
Preserve explicit H/A. Reject any conflicting or blank requester value or
planCreateDefaults value, even when an explicit valid row value would mask
an invalid policy default. Never silently change Days or another UOM to Hours,
or another Processing Level to Assignment. Explain the fixed setting before
Data Loader preparation; the messages are owned by ora_error_handling.md.

Do not apply these create defaults to maintenance. For a parent maintenance
row that supplies either control, obtain the existing type from the verified
plan identity and pass it as the offline input resolvedPlanTypeCode. This is
validation evidence, never a DAT column or an extra mutation attribute.
Unrelated identity-only maintenance receives neither context requirements
for these controls nor create defaults. Do not repair legacy Days plans
during an unrelated operation.

## Explicit Compensatory Policy Defaults (Bug 40213380)

When the requester supplies named settings and values with an instruction to
use them when omitted, those settings are supplied policy decisions. Do not ask
for confirmation of those same settings again. This differs from general
permission to use unspecified defaults or treating a captured payload as policy.

For an explicitly selected Compensatory plan create, pass these supplied policy
settings in the offline preparer's top-level `planCreateDefaults` object. It
accepts scalar policy attributes registered in the refreshed parent template;
it is not a REST payload. The normal parent `values` always take precedence,
including explicit `false`, zero, or a blank. A blank is never an omission;
an invalid explicit value must fail validation rather than be repaired.
The preparer rejects unknown or unregistered default fields before rendering,
and rejects this object for maintenance, other plan types, or mixed operations.

For the reported Compensatory case, the supplied no-ceiling setting is
`CeilingLimitRule=ORA_ANC_NONE`. Validate Ceiling through
`ORA_ANC_COMP_CEILING`, not the Accrual `ANC_CEIL_LMT` lookup. The Accrual
no-ceiling code `N` is rejected for Compensatory and Donation plans, including
when it is explicitly supplied; report the error and resolve the intended
selection instead of silently changing the source. Other explicit ceiling
choices still require the current type-specific lookup; offline validation
does not establish their live validity.

The regression fixture
`tests/fixtures/compensatory-policy-defaults.json` under the offering contains
the 60 supplied scalar policy settings for this bug, including the no-ceiling
setting. It is synthetic test input, not current target metadata or a default
profile to activate automatically. `AccrualPeriodFrequency=PM` may enter this
object only as a supplied named policy decision; it never substitutes for an
explicit repeating-period selection or its resolved relationship.

Keep the requested Plan Name, selected Plan Type, target-resolved Legislation
and Legislative Data Group, confirmed operation dates, independently resolved
`requestedStatus`, and resolved DFF context in their existing intake paths.
Never copy the example plan name, LDG ID, or `US` flex context into reusable
defaults. The preparer excludes identity, jurisdiction, status, dates, calendar
anchors and flexfield contexts from `planCreateDefaults`. Active remains the
existing omitted-status default; the supplied US jurisdiction still needs its
normal target resolution. Children retain their own preparation and validation.

Every applied default is retained in `planDefaultIntents` with `rowIndex`,
`path`, `before`, `after`, and a business-label `reason`. Copy these entries to
the defaulting Task Hook's `changes`; they are model evidence, never DAT
columns. Verify the exact DAT or final ZIP using the retained model. Verification
rejects a default that is missing, blank or changed even when both the model's
row and DAT were edited to match. Live template/describe freshness, applicable
lookups, policy traceability and the existing immutable `core.data-loader`
approval remain required; this offline preparation does not execute a load.

## Values That Must Not Be Defaulted From a Capture

| Field or Value | Why It Must Not Be Defaulted | Required Action |
|---|---|---|
| AbsencePlanName | No source profile establishes a name | Require an explicit nonblank name |
| AbsencePlanTypeCode | A policy description may support a proposal, but neither that proposal nor a current describe value is a customer decision | Retain an explicit code or map an exact user-selected matrix Plan Type Name to its listed code. When it is otherwise omitted, use resolve_absence_plan_type_intent to propose one matrix type and ask the user to confirm it. For a possible Qualification or No Entitlement decision, never default Q or N: require stated entitlement-policy direction or the exact answer to No entitlement policy was provided. Is this a Qualification plan or a No Entitlement plan? Set either code only after compatible selection or affirmative confirmation. When no policy description is supplied, or no, zero, multiple, or conflicting proposals result, ask the user to choose. Never default it from a capture, plan name, or current describe response. |
| EffectiveStartDate | The captures transport an effective start context differently from the REST describe input contract | Do not default from a capture. For a create that omits both EffectiveStartDate and RangeStartDate, use the current system date only after explicit user confirmation; otherwise preserve the requester-supplied date. |
| EffectiveEndDate | Fusion derives the terminal end-of-time date server-side on create; an explicit end date is business intent, not a physical DAT field | Do not ask for or synthesize a create end date. Preserve a supplied valid ISO end date in the normalized request and follow the supplied-create-end-date rule in ora_input_validation.md; never silently drop it or emit a physical EffectiveEndDate column. END_DATE requires the explicit business end date and derives RangeEndDate through the operation mapping above. |
| Unpopulated template attributes | The attribute is absent from both the requested values and applicable documented defaults | Omit it from the section METADATA header and MERGE row. Do not emit blank placeholder columns from the complete UCM template; retain only populated values and required nonblank loader control or relationship fields. |
| LegislativeDataGroupId 202 | The value is capture-environment-specific | Resolve a supplied target LDG ID or exact target LDG name within the resolved legislation; when omitted, discover authorized candidates and require selection if ambiguous. Never default the captured ID |
| DDF or DFF __FLEX_Context values including US and GB | Contexts and segments are deployment-specific | Resolve the current target context before including flexfield data |
| CalendarStartDay and CalendarStartMonth | They must not be defaulted from a capture, profile, or another plan | Require both explicit values when AbsencePlanTypeCode is `A` or `N` and AbsencePlanPeriodType is `C`; otherwise leave them unset unless the requester supplies them and the current contract validates them |
| Balance Frequency Source, Repeating Period, AccrualPeriodFrequency, and its resolved period relationship | A capture cannot establish the requested balance frequency or a portable repeating-period relationship. In particular, the captured `PM` value represents Person primary frequency; it is not a generic monthly or repeating default. | For a repeating request, resolve Balance Frequency Source = Repeating period and one existing exact Repeating Period with `resolve_absence_plan_repeating_period`. Retain its technical source code and relationship only after the current target contract validates them; never create a repeating period automatically. |
| Any field absent from the selected plan-type capture | Capture absence does not establish a requirement | Ask only when required or policy-relevant; otherwise omit an optional field. Validate supplied values against the current contract |
| An unprofiled plan type | The six captures do not establish a conditional profile for it | Do not default profile values; obtain current product guidance or explicit valid values |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AP.APPLY_DEFAULTS | step | 80 | apply_default | applied_or_not_needed->AP.ENFORCE_DESIGN;unresolved->AP.HANDLE_ISSUE | AP.REFRESH_DESCRIBE | stop | Apply every applicable omitted default, including Compensatory fixed H/A controls, to the normalized DAT value set after the current template and describe contract pass; reject conflicting supplied controls or policy defaults rather than overwriting them |

## Accrual Rounding Acceptance Evidence

Live matrix and formula Accrual plan creates both failed without a Rounding Rule. A direct REST diagnostic returned `You must enter the RoundingRule attribute.` Adding No rounding yielded successful REST creation and two successful Data Loader creates, with independent parent, matrix-band and formula readback. Apply this default only to new Accrual parents; do not infer rounding defaults for other types or rewrite maintenance rows. This evidence proves setup creation, not employee accrual calculation.
