# Financial Plan Types coverage and manual options

Account for every requested field before choosing the execution path. Do not
interpret “use defaults” as permission to discard a requested unsupported option.
Do not ask for a set assignment when none was requested. On update, omitted
assignments and other omitted fields remain unchanged.

| Identified gap | Current disposition |
|---|---|
| Unexplained create assumptions | StartDate, supplied EndDate and header default overrides require recorded origins. Workflow and approved-budget designations are separate. Preparation and captured validation enforce the same check and return a header-origin summary. |
| Mandatory set assignment | Removed. Create without an assignment is supported; validate any explicitly supplied set through the set reader. |
| Forecast summary association restricted to cost | Cost, revenue and combined Forecast options support it at project/all-task planning. Reject enabling it at other planning levels or on a Budget. |
| Multicurrency planning-currency conversion | Independent RateSch, Pc and Pfc cost/revenue values are supported for applicable sides. Pc/Pfc retain their define-here/defer-to-project rules. |
| Open Commitments | GenInclOpencommFlag is supported for cost-capable Forecasts. |
| Retain manually added lines | GenRetManLineFlag is supported for Budgets/Forecasts using an eligible existing financial source; it does not implement plan-version recreation. |
| Revenue Generation Method | RevClassificationMethod is supported for revenue-capable options, using the qualified target PJO_REV_CLASSIFICATION_METHOD choices. |
| Resource-assignment default | Single-currency standard-default creates are held/not_ready pending qualified native mapping. The native create service rejects assignment Y with multicurrency N (PJO-2205503), although UI-created stored values include Y and a revenue-side blank. Neither is an import recipe. Do not invent N/null/omission or a setter workaround. Explicit supported choices remain subject to the create dependency. Updates preserve unchanged historical values. |
| Nondefault rate derivation | Class/calendar/side values can be resolved, but automated nondefault persistence remains unqualified. Use the manual guidance route for requests requiring these choices. Currency-conversion fixed dates are separately supported. |
| Export Options | Arbitrary display/measure customization requires manual guidance. The task's exact fixed customer-selected N profile is a bounded automated exception: nonsponsored multicurrency/None Forecast COST_ONLY excludes Raw Cost Total/Burdened Cost Total/Quantity Total, or Budget separate excludes Revenue Total/Revenue Effective Rate on REVENUE; exact Resource Class/retention/option state and typed action scope are mandatory. Read SKILL.md's fixed-profile section before classifying those exact business choices as unsupported. Caller Excel rows/flag settings remain rejected. |
| Raw cost total selection | A second bounded selection supports excludeRawCostTotal exactly COST together with initializeStandardExportOptions exactly COST for a new nonsponsored multicurrency Budget COST_ONLY/COST, Project accounting calendar, resolved profile and otherwise standard header/options. It derives the child internally; other measures/branches/actions and updates remain held. See native-capability-contracts.md. |
| Additional Information | Native option Attribute storage exists and inspect_planning_options_dff_metadata documents a separately selected independent configured-metadata reader. Missing metadata, a uniquely resolved configured segment and unqualified native value-loading/deployment applicability are different states. The latter remains held even after successful metadata inspection; do not imply that metadata alone enables imports or discard a requested extension. A segment named Approval Required is separate from workflow and automatic approval. |
| Duplicate | Remains an unsupported native operation with its own precise qualification diagnostic. Source reset and child-copy semantics differ from create initialization; readable source state is not permission to reconstruct a create or bypass native summary/Excel guards. This is distinct from supported create rejecting an existing duplicate name. |
| Sponsored financial plan types | Supported sponsored Budget create and sparse edits use the same FSM preparation, runtime validation and core approval contract, with Award calendar on every option. The standard single-currency assignment mapping is held for sponsored and nonsponsored creates; amount-mode support is not a blanket all-eight-combinations guarantee. Historical import evidence cannot waive current guards. No selectable period profile, Forecast or sponsorship transition. Default-award replacement and budgetary controls remain manual. |
| Budgetary controls | A new nonsponsored Cost Only Budget supports explicit enablement. An already-enabled plan with no control rows supports the initial Absolute Project and Project–Top Task pair with user-selected default conversion rates. Other control budget segments, levels, tolerances and rate type changes require manual guidance. |
| Advanced operations | Default designation/replacement, BU/rate schedules, RBS, nonfinancial generation sources/resource status, enhanced actuals flags, existing protected header/context transitions, rename/delete/unlink/clear and added-language relationships require manual guidance or further route qualification. |

## Choice presentation

Use the reference readers and mappings in ora_reference_lookups.md. Present
localized target meanings together with their codes, narrowed by the selected
class, amount mode, calendar and option side. For example, the shared plan-class
lookup can contain choices outside this task's FINANCIAL_PLAN scope: distinguish
those from choices supported by this task instead of offering them as imports.
Do not guess that a requested rate type exists or that a set is COMMON. Missing
or inaccessible reference evidence is unresolved; it does not prove that a
business value is invalid. Ambiguous meanings require selection by code.

## Separate cost/revenue UI-save caution

For COST_AND_REV_SEP, native FSM can retain different reporting scales
(FactorByCode), reporting currency roles (CurrencyType) and planning-currency
lists (TxnCurrencyCode) for COST and REVENUE. In observed Fusion UI behavior,
saving this type copies those cost-side settings to revenue, even without
business-field edits. This is a native/UI lifecycle difference.

During setup review, compare those three settings using the final prepared
configuration. For sparse updates, include retained values from the qualified
baseline and the intended changes; an omitted field is not a difference. Compare
planning-currency code sets independently of row order or display labels.

Only when at least one setting differs, show a concise caution before the
existing import approval. Identify the affected record and the differing cost
and revenue values. Explain that the native values will be imported as requested,
but a later Fusion UI Save can replace the revenue choices with the cost choices.
In a bulk request, identify only affected records. Omit the caution when these
settings match or the amount mode is not COST_AND_REV_SEP.

This instruction-driven caution is informational. Preserve the requested native
values and existing readiness rules; it creates no validation hold, manual-route
requirement or additional approval. Show it separately from core's unchanged
preview. Other cost/revenue fields, including independent conversion attributes,
are outside this caution.

## Revenue-only generation-source support boundary

A selected FINANCIAL_PLAN source with PlanOptionCode=REVENUE_ONLY can qualify
under the existing native reference rules. Native FSM persistence of such a
source and its requested CURRENT_WORKING version has been verified. In the
observed Fusion UI, the enabled Source Plan Type selector excludes the saved
revenue-only source and displays blank. Native reference persistence and UI
selection/display are therefore different capabilities.

Actual project/version generation from this source combination has not been
qualified. Successful setup import establishes the saved reference only; do not
claim downstream generation success or full production qualification for this
optional path. Qualifying downstream use requires a supported workflow and
verification that the intended target receives the known source revenue values.
Keep that qualification separate from the existing setup-import readiness.

Use the qualified financial-task baseline to identify the selected source's
PlanOptionCode. Only when that source is REVENUE_ONLY, show a concise caution
before the existing import approval. Identify the affected target and source;
explain that the native reference can be retained, the UI selector can omit it
and display blank, and downstream generation remains unqualified. Evaluate the
source's amount mode, not the target's. A revenue-only target alone does not
trigger this caution. In a bulk request, identify only affected records.

This is an instruction-driven disclosure of native-only saved-reference support,
not a blanket source ban or a finding that generation is invalid. Preserve the
requested source and version, existing reference checks, readiness rules and
core preview. Add no substitution, qualification hold, manual-route requirement
or extra approval solely because of this UI difference. Omit the caution for
other source modes and when no financial source is selected. This selected-source
case is distinct from an omitted Generation Source remaining blank on import.

## Declared manual guidance route

For a request outside the automated contract, retain the entire requested change,
target, task identity and existing/new record identity, and hand guidance to
shared.common.manual-tasks. Read that skill before the handoff. It provides human
instructions and does not authorize this skill to drive the browser or submit a
different import. Do not start an automated partial create and leave the user
to discover missing fields later.

The implementer uses Setup and Maintenance → Manage Financial Plan Types and the
appropriate nonsponsored/sponsored record. Supply guidance for the requested
section, using current target choices:

- Rate derivation: Plan Settings, compatible Calendar Type, Cost/Bill/combined
  Rate Derivation Date Type and its dependent date. Recheck profile/manual-spread
  availability after changing the calendar.
- Export customization: Export Options, display controls and Available/Selected
  Measures. Distinguish cost and revenue sections in separate mode.
- Flexfields: Additional Information, selected context and actual configured
  segment names, data types, required values and LOVs. Never invent a segment
  mapping or reuse another environment's labels as metadata.
- Default designation: Budget/Forecast options; review the current default and
  affected scope before the implementer changes the designation.
- Budgetary Control Settings beyond the supported initial Absolute Project and
  Project–Top Task pair: Budget Options and the dependent settings tab.
  Capture the actual control dimensions and rate choices.
- Rate schedules: Rate Settings, selected business unit and applicable schedule
  details. A conversion rate type is not a planning-rate schedule.
- Advanced generation: Generation Options, source kind, actual eligible source,
  version and dependent options. Do not confuse Project Plan Type sources with
  Financial Plan Type sources or source-plan versions with setup records.

Retain unsupported/unknown details as unresolved; request only necessary business
choices. Use the manual skill's task documentation/product-guidance/current-docs
rules rather than fabricating instructions for unresearched fields. Record
completion only after the implementer confirms the saved result and supplies the
required evidence. “Guidance provided” is not configuration success. Any remaining setting-specific qualification hold requires evidence for that
exact setting; sponsored status alone does not create a hold, and caller-supplied
pass flags do not override validation.
