# Manage Subledger Accounting Options Input Validation

Validate the proposed final state, not just isolated changed cells. Technical
field names identify the reviewed model; the target FSM specification determines
the actual import representation. Distinguish source-enforced rules from the
additional FSCR preflight checks stated below.

## Common Blank-Cell Policy for Every Attribute

Classify cell intent before validation or native source preparation. This policy
applies to every attribute across ledger, launch and event-class options, not
only transaction account definitions. Blank means an explicit clear request;
it is never silently converted to an omitted update, zero, false, "N", a default
or an inherited display value. CSV empty cells and quoted empty strings carry
the same empty-value intent. Do not trim a nonempty string into a clear.

| Input state | Intended final state and handling |
|---|---|
| Attribute omitted from the user's change / column absent | Preserve its captured stored value, including null; do not clear |
| Attribute explicitly supplied as blank / an empty CSV cell | Request clear. Retain the attribute's native column and serialize an empty cell; validate the cleared final state before preview |
| Unchanged blank copied from a baseline into a generated complete row | Preserve the existing null. Do not invent a new clear request or claim a changed field |
| Nonblank supplied value | Validate and set that exact value; do not replace it with a default |
| Blank identity key, audit/read-only field, required value or prohibited transition | Reject the invalid clear through the existing identity, updateability, required-field and business rules; do not drop the clear intent to manufacture a pass |

Apply the blank-as-clear contract uniformly; do not require a separate manual UI
check or prior live clear experiment for each optional attribute. Target field
support, mandatory/nullability constraints and final-state invariants still
apply. If a required contract fact is actually absent, report that technical gap
without a UI question. Never invent a null marker such as "#NULL" or remove the
column to represent a clear.

Validate related fields together after applying all requested changes. An
assigned TAD requires a complete code/type pair; an explicit request to remove
the assignment clears both columns. A one-sided blank that leaves a partial
pair is invalid. Required launch worker/unit values cannot be cleared. Optional
GL overrides, ErrorLimit and event overrides use this same policy, retaining
their existing dependency and inheritance rules. A null numeric value is not
subject to positive-number validation, but a non-null numeric value is.

Treat the user's change row as intent, not automatically as an upload-ready
native row. Before Data Loader preflight, apply that intent to the
captured baseline and prepare native update rows only for the requested exact
keys, with all required columns/values, preserving omitted values and native
package metadata. Do not include unchanged application-wide rows as updates. Do not
copy audit/read-only fields as proposed edits. After core preflight retains the final immutable ZIP, inspect that exact
archive and digest during Task Hook validation. Incomplete or changed data
requires source correction, fresh preflight and Task Hook validation/approval;
never merge or rewrite an already approved artifact.

Core's preview must distinguish unchanged nulls, requested clears and explicit
values. After an authorized import reaches terminal success, a separately
requested application-scoped export must verify actual stored clears and
preservation of other fields. For restore, capture original values and validate
the inverse change before the first mutation; check for concurrent changes
before applying it. Treat failed/missing readback as unresolved cleanup, not
proof that the blank cleared. This is this skill's FSM input policy and
verification requirement, not a claim about every Fusion API's null semantics.

## UI Component Coverage

User wording and screenshots are task input, not import rows. Accept the
business label for every control below and use the named resolver automatically.
Do not ask users for codes, numeric IDs or UI editability confirmation.
Accounting Options and System Options share these field contracts across
Accounting Hub and Payables; conditional controls depend on ledger/application.

| UI Component | Native Object and Field | Accepted Input and Validation | Resolver |
|---|---|---|---|
| Ledger | All option keys: LedgerName | Exact display name, or uniquely resolved user wording reconciled to canonical target name; a near match is a candidate, not automatic identity authority | resolve_options_context |
| Subledger Application | All option keys: ApplicationShortNameXLA | UI application name or canonical short name; reconcile every supplied identifier | resolve_options_context |
| General Ledger Journal Entry Summarization | XLA_LEDGER_OPTION.TransferToGlModeCode | Full UI choice or technical code; contextual transfer restrictions apply only when changed | resolve_option_domains |
| Reversal Method | XLA_LEDGER_OPTION.AcctReversalOptionCode | Full UI choice or code | resolve_option_domains |
| Rounding Rule | XLA_LEDGER_OPTION.RoundingRuleCode | Up, Down, Nearest or an allowed technical code | resolve_option_domains |
| Enable Posting from Subledger | XLA_LEDGER_OPTION.EnableSubmitPostingFlag | Checkbox/Boolean wording or Y/N; include the posting effect in core's normal approval flow | resolve_option_domains |
| Maintain Supporting Reference Balances | XLA_LEDGER_OPTION.CalcSrBalanceFlag | All, Nonzero balance only, None or canonical Y/Z/N; None is a chosen value, not blank | resolve_option_domains |
| Transaction Account Definition | XLA_LEDGER_OPTION.AccountDefinitionCode and AccountDefinitionTypeCode | Resolve canonical numeric ApplicationId; reject nonblank assignment when ApplicationId > 30000, otherwise apply full definition eligibility checks; explicit removal clears both native fields | resolve_transaction_definition |
| Journal Categories: Event Class | XLA_EVENT_CLASS_OPTION EntityCode and EventClassCode within exact ledger/application | Resolve UI event-class name to one initialized full composite key; same display name in multiple entities requires business disambiguation | resolve_event_class_options |
| Journal Categories: Category | XLA_EVENT_CLASS_OPTION.JeCategoryKey | UI category name or verified native portable key; never put an unverified display name into the key field | resolve_event_class_options |
| Number of Create Accounting Workers | XLA_LAUNCH_OPTION.Processes | Positive whole number; required when preparing a launch row | resolve_fsm_contract |
| Create Accounting: Processing Unit Size | XLA_LAUNCH_OPTION.ProcessingUnitSize | Positive whole number; preserve required storage; source workload warning is not a hard maximum | resolve_fsm_contract |
| Stop at Error Limit | XLA_LAUNCH_OPTION.StopOnErrorFlag with ErrorLimit | Yes/No input; Yes requires a valid retained or supplied ErrorLimit; No explicitly clears ErrorLimit. Resolve the final pair before source capture | resolve_fsm_contract |
| Conditional Error Limit | XLA_LAUNCH_OPTION.ErrorLimit | Positive whole number 1 through 1000000000 inclusive under the reviewed source contract; do not ask again when a valid current limit can be retained for Yes | resolve_fsm_contract |
| Number of General Ledger Transfer Workers | XLA_LAUNCH_OPTION.GlTransProcesses | Positive whole-number override or explicit clear; distinguish stored null from inherited Create Accounting display | resolve_fsm_contract |
| Transfer to General Ledger: Processing Unit Size | XLA_LAUNCH_OPTION.GlTransProcUnitSize | Positive whole-number override or explicit clear; scope this separately from Create Accounting and event-class units | resolve_fsm_contract |
| Event Class Options: Processing Unit Size | XLA_EVENT_CLASS_OPTION.ProcessingUnitSize | Positive whole-number override or explicit clear for the exact child key; omission preserves storage | resolve_event_class_options |
| Conditional Subledger Accounting Enabled | XLA_LEDGER_OPTION.EnabledFlag | Boolean input; secondary-only change and material effect follow design enforcement | resolve_options_context |
| Conditional Use Primary Ledger Amounts | Native supported primary-amount/capture representation | Boolean input; secondary valuation and journal-history restrictions follow Conditional Evidence Producers. Unsupported target capability is disclosed before preview | resolve_options_context |
| Save, Save and Close, Cancel, View menu and Last Saved | No writable setup field | Core preview/approve/cancel own execution; UI menu state is not imported and Last Saved/audit fields are never user-authored | resolve_fsm_contract |

## Numeric and Intent Normalization

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Canonical integer | Accept finite positive whole numeric values and ungrouped digit strings; parse with exact decimal/integer arithmetic, never binary-float rounding. A typed whole number 1000.0 can normalize to 1000 without loss; reject any nonzero fractional part | Worker counts, all processing-unit sizes and ErrorLimit | resolve_fsm_contract |
| UI number formatting | Use an explicitly selected UI/input locale to validate decimal separator, grouping separator and grouping pattern before removing valid grouping. For en-US, 1,000 becomes 1000; 1,00 and 1,000.5 fail. Support the locale's nonbreaking-space grouping only when declared. Do not globally strip commas or periods | Formatted numeric text | resolve_fsm_contract |
| Locale ambiguity | If no locale is known, accept ungrouped digit strings; ask the intended number or locale for ambiguous separator-bearing text. Do not infer numeric locale from timezone, OS, ledger currency or a screenshot alone | Locale-dependent input | resolve_fsm_contract |
| Invalid numeric text | Reject negatives, zero, NaN, infinity, scientific-notation text, currency symbols, malformed grouping and nonnumeric strings. Do not truncate, round, coerce Boolean true to 1, or silently cap a number | Numeric fields | resolve_fsm_contract |
| Column ownership | Resolve the region/object first; three different Processing Unit Size controls must not share a guessed mapping. Preserve per-row identity and quoted CSV cells containing formatted text | All numeric inputs | resolve_fsm_contract |
| Stop at Error Limit final pair | Yes retains a valid existing nonblank limit when omitted; if none exists ask only for the desired limit. No clears the limit and rejects a simultaneously requested nonblank limit. An explicit blank limit with Yes is invalid. Normalize the transient flag using source behavior; do not preserve a contradictory before-state merely because one field was omitted | Stop flag or limit changes | resolve_fsm_contract |
| Native field/type constraints | Use current native field presence and type plus the reviewed source constraints. Native CSV metadata need not enumerate lookup meanings, EO ranges or every nullable property. Do not create a new target-schema prerequisite for a known source constraint. A known target contradiction blocks and requires contract review | Package preparation | resolve_fsm_contract |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and task | Active project/runbook, target environment, exact task identity, requested operation | Stop before external operations | Select the routed project and matching task | Every request | resolve_options_context |
| Ledger/application | LedgerName and ApplicationShortNameXLA resolved to one target pair | Report missing or ambiguous identity | Obtain exact target evidence; do not reuse source IDs | Every affected row | resolve_options_context |
| Native FSM contract | Target-generated task specification, package metadata, requested source artifact | Block preparation or load | Use the shared task export workflow; preserve native package structure | Import or package preparation | resolve_fsm_contract |
| Existing state | Current target row, requested attribute intent and the common blank-cell policy | Block a state-dependent change without its before-state | Obtain the authorized application-scoped baseline; preserve omitted fields and validate explicit clears | Updates and transition validation | resolve_options_baseline |
| Event-class key | Ledger/application plus EntityCode and EventClassCode | Reject a category-name-only or event-label-only match | Resolve the full target composite key | Event-class rows | resolve_event_class_options |
| Application capabilities | Implementation mode, seeded/custom origin when relevant, valuation capability, restricted application identity | Do not infer capabilities from names or numeric ranges | Resolve target application metadata | Application-sensitive fields | resolve_options_context |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Native fields and types | Accept only target-native supported fields. Apply the common blank-cell policy to every attribute, then validate updateability, required/nullability constraints, lengths, numeric values, encoding and dependencies. Do not add audit/display-only fields or silently omit invalid blank intent | All supplied fields, including explicit blanks | resolve_fsm_contract |
| Stable identity | Require one ledger/application row per object and one full ledger/application/entity/event-class key per child. Reject conflicting duplicates and key-renaming updates; preserve distinct rows with identical display labels | Batch and single-row imports | resolve_options_baseline |
| Portable identity | Use ApplicationShortNameXLA and LedgerName as FSM alternate keys. Do not export source ApplicationId, LedgerId, ObjectVersionNumber, or translated labels as portable identity. Treat obsolete ApplicationShortName as non-authoritative | Cross-environment packages | resolve_fsm_contract |
| Supported ledger | Configure supported primary/secondary contexts with initialized target options and exact ledger reference. Delegate authorization to core FSM checks; do not require manual UI access/editability proof. A reporting currency is not an independent option target | Ledger selection | resolve_options_context |
| TransferToGlModeCode | Require an allowed target lookup value after applying application and ledger constraints. Exclude group-by modes for the FAH implementation branch and the legacy detail mode excluded by the reviewed UI. Reject period summarization for a daily-balanced ledger per Oracle guidance | Transfer-mode changes | resolve_option_domains |
| Reversal and rounding | Resolve UI labels automatically through the source/target domain policy; never translate a label merely by uppercasing it. Changing the rounding choice does not recalculate amounts or require a separate currency-precision lookup | Supplied accounting options | resolve_option_domains |
| EnabledFlag | Preserve primary-ledger enablement; allow an explicitly requested secondary-ledger change only with resolved context. Include the accounting-generation impact of disabling it in core's preview | Enable/disable changes | resolve_options_context |
| CaptureEventFlag | For new rows or a changed flag, require enabled capture for a primary ledger; enabled capture for a secondary ledger requires application valuation support. Preserve an unchanged historical value for an unrelated update instead of silently repairing it | Insert or capture-event changes | resolve_options_context |
| UsePrimaryLedgerAmtFlag | The UI property maps to CaptureEventFlag in the reviewed EO. Require a valuation-enabled secondary ledger and no relevant journal headers before changing it. If both representations are supplied, require consistency and follow the target FSM field contract | Primary-ledger-amount changes | resolve_options_context |
| EnableSubmitPostingFlag | Preserve the requested target-supported Boolean representation. Surface the posting-control change in the preview. This setup permission does not itself grant the separate GL posting privilege | Posting changes | resolve_option_domains |
| CalcSrBalanceFlag domain | Resolve target maintenance modes/application restrictions. An explicit blank follows the common policy; validate its final inherited/disabled effect and prohibited transitions rather than silently substituting a mode. Cost Management cannot disable ledger maintenance | Supporting-reference changes or clears | resolve_option_domains |
| CalcSrBalanceFlag transitions | Permit supported changes between full and nonzero maintenance. Disabling requires an explicit requested change and disclosure. Block disabled-to-enabled transitions unless target evidence confirms the guarded capability in the reviewed EO; never change a feature switch | Supporting-reference changes | resolve_options_baseline |
| Application versus ledger balance default | Do not confuse the application's DefaultCalcSrBalanceFlag with this ledger's CalcSrBalanceFlag. A seeded application can have applicable ledger-level options even though its application default cannot be disabled | Supporting-reference validation | resolve_options_context |
| Transaction account definition | Apply FSCR TAD Assignment Policy first: reject nonblank assignment when canonical ApplicationId > 30000; missing/invalid ID blocks identity resolution. For ApplicationId <= 30000 reconcile one application/context/code/type identity, current-edition coverage and permitted non-inactive status. Require explicit null definition COA or equality with the ledger's explicit COA; missing COA is unresolved. Native fields do not override this policy. Clear requires the explicit complete blank pair under the common policy, without an empty-code reference lookup | Definition assignment or clear | resolve_transaction_definition |
| Required launch values | Processes and launch ProcessingUnitSize must be present in the final launch row. Preserve existing values for an update; do not inject the source EO defaults as customer choices | Launch object present | resolve_options_baseline |
| Worker and unit counts | Validate nonblank counts as finite positive whole numbers under FSCR preflight policy; reject fractions, negatives and nonnumeric values. Explicit blanks follow the common policy and required-field rules. The reviewed EO checks positive GL overrides; additional limits need target metadata | Nonblank counts and explicit clear intent | resolve_fsm_contract |
| ErrorLimit | Apply exact positive-whole-number policy and reviewed EO inclusive range 1 through 1000000000. Native numeric type plus this source constraint is sufficient unless target evidence contradicts it; do not require a nonexistent range-enumeration API | Non-null error limit | resolve_fsm_contract |
| StopOnErrorFlag | This is transient in the reviewed EO. Enabled requires ErrorLimit; disabling clears ErrorLimit; when the transient value is absent the EO derives it from whether ErrorLimit exists. Serialize only the fields the target specification exposes and reject contradictory intent | Stop-at-error changes | resolve_fsm_contract |
| GL transfer inheritance | Null GlTransProcesses and GlTransProcUnitSize can be displayed using Create Accounting values. Preserve stored null versus explicit override. Missing Create Accounting values keep GL fields blank/read-only in the reviewed UI | GL transfer system options | resolve_options_baseline |
| Large processing unit | The reviewed UI warns above 50000 for the application-level Create Accounting unit size. Treat this as a performance warning, not a server maximum. Preserve any target-specific warning threshold separately from executable defaults | Large launch unit change | resolve_fsm_contract |
| Journal category | Require an existing target category and its portable JeCategoryKey; the migrator resolves JeCategoryName from that key. A translated category label is insufficient. Preserve the complete event-class row when only its category changes | Category assignment | resolve_event_class_options |
| Event-class processing unit | Treat it as an event-class override, separate from the launch field. Omission preserves storage; an explicit blank follows the common clear policy and restores inheritance only when supported by the final-state contract. Do not invent a maximum absent from target evidence | Event-class override changes or clears | resolve_event_class_options |
| Existing rows only unless fully specified | UI search joins existing ledger option rows. Do not interpret an absent search row as authority to create a ledger, subledger, launch row, or event class. New option rows require supported target initialization and a complete FSM insert contract | Missing target rows | resolve_options_baseline |
| Audit and inactive controls | Do not set last-saved dates, version numbers, creators, or agent history. Preserve out-of-scope required package fields. Commented merge-accounting controls and historical launch flags are not automatically supported UI edits | Package preparation | resolve_fsm_contract |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| New event classes are absent from ledger option rows | Missing prerequisite | Route the documented Update Subledger Accounting Options process separately, then obtain fresh evidence; never execute ESS implicitly | resolve_event_class_options |
| Target facts disagree with reviewed source or documentation | Catalog or metadata mismatch | Identify the exact field/behavior mismatch and stop the affected change until target-compatible evidence resolves it | resolve_fsm_contract |
| Any required target identity or capability cannot be proved | Missing evidence | Return the missing field and owning workflow; do not replace the missing source with an assumed value | resolve_options_context |

## Review Scenarios

| Scenario | Expected result |
|---|---|
| Rounding Up, UP or up | Resolve to UP under the documented domain policy; keep original input and source/target validation basis; no operator mapping question |
| Reversal Change Sign | Resolve the complete label to SIGN; a casing-only transform is not the mapping |
| Maintenance All, Nonzero balance only, None | Resolve respectively to Y, Z, N; run only the applicable design checks; never interpret None as clear |
| Posting unchecked or false | Normalize to native N, preserve unrelated fields and show the posting effect in core's own preview |
| SummaryReportFlag is Summary | Resolve to S, not Boolean Y; require an explicit supported historical-field request |
| en-US Processing Unit Size is 1,000 | Normalize to canonical integer 1000 in the specified region; preserve source-native CSV shape |
| No locale and numeric text 1,000 or 1.000 | Ask for intended value/locale; do not guess between grouping and decimal punctuation |
| Worker count is true, 0, -1, 1.2, NaN, 1e3 or malformed 1,00 | Reject before source capture; no silent coercion or rounding |
| Stop at Error Limit Yes with a valid retained ErrorLimit | Reuse the current limit without asking again; validate the final pair |
| Stop at Error Limit Yes with no existing/supplied limit | Ask for the business limit; no guessed default and no approval question while blocked |
| Stop at Error Limit No with omitted limit | Prepare an explicit native ErrorLimit clear and flag N as required by the target contract |
| Stop No with explicit limit, or Stop Yes with explicit blank limit | Reject the contradictory final pair |
| ErrorLimit 1 or 1000000000; then 1000000001 | Accept the boundaries; reject the larger value under source range policy |
| Exact event-class override with a blank value | Preserve the native column and explicit-clear intent; do not copy launch-unit values into the child |
| A duplicate UI label resolves to different keys or codes | Ask only for the business discriminator; no first-match or fuzzy selection |
| Target lookup returns a known disabled UP | Block despite the source mapping; source fallback never defeats positive target evidence |
| Lookup read unavailable but English Up has one source-defined meaning | Normalize to UP with source_contract basis and target_domain_unavailable disclosure; use compatible FSM/core validation without claiming a target lookup passed |
| A localized UI choice is absent from the selected-language target domain | Request business value/language clarification; do not invent a translation |
| Rounding-only update with unavailable journal-history or valuation adapter | Continue unaffected checks; neither capability is applicable to this change |
| Every UI Component Coverage row for Accounting Hub and Payables | Exercise each mapping independently within its application policy, including rejection of nonblank FAH TAD assignment; verify exact object/key, omitted/null preservation, invalid input, and native-field support. These are regression acceptance cases, not a claim of executed live tests |
| Same display application name resolves to multiple short names | Block selection |
| FAH context requests a group-by transfer mode available in the generic lookup | Block after context filtering |
| Seeded application requests a supported ledger-level nonzero-balance option | Do not reject solely because application origin is seeded |
| Cost Management requests disabled supporting-reference maintenance | Block |
| Existing disabled maintenance requests re-enablement without proven target override | Block |
| Unrelated update retains a historical capture-event value | Do not silently repair or reject solely for that unchanged value |
| Primary-ledger capture is explicitly disabled | Block |
| Stop-at-error enabled with no error limit, or disabled with a supplied limit | Block contradictory/incomplete final state |
| GL override omitted while the UI displays an inherited count | Preserve stored null |
| An explicitly supplied blank optional GL worker/unit or event-class override | Retain its column as an explicit clear, validate dependencies, and require later stored-null readback; do not demand UI confirmation |
| Required launch ProcessingUnitSize or a portable key is explicitly blank | Reject the final-state/identity error; do not replace the blank with a default or drop the column |
| A blank optional flag or maintenance mode | Apply the same clear intent, then validate its nullability and resulting business effect; do not convert it to N/false or evade a prohibited transition |
| TAD code/type are explicitly cleared together | Validate the blank pair and native support; no empty-definition lookup or UI visibility question |
| One TAD component is blank and the final other component remains populated | Reject the incomplete pair |
| No UI behavior/permission evidence exists, but scoped FSM fields, current row and required references are complete | Continue the normal core FSM validation/approval route without a UI question |
| A required automatic reference or genuine business capability is unresolved | Report the exact technical gap; do not replace it with a UI confirmation |
| A populated export lacks an application criterion or returns another application | Reject scope and do not import or retry with a task-wide export |
| Two event classes have the same label under different entities | Require the full composite key |
| A TAD name or code matches definitions under multiple applications, contexts or owner types | Require one agreeing full identity; never take the first row |
| An application with canonical ApplicationId <= 30000 selects a TAD with an explicitly null COA and otherwise proven eligibility | Accept COA independence; do not require a COA-specific match |
| A TAD has a different COA, an omitted COA field, or inactive status | Reject the mismatch/inactive definition or report the missing fact; do not substitute a default |
| A seeded definition is absent from transactionAccountDefinitions but complete authorized target evidence proves eligibility | Do not reject solely for REST absence; retain the independent eligibility receipt |
| A customer definition belongs to a seeded application | Apply the canonical ApplicationId threshold, then evaluate definition eligibility; customer ownership alone never overrides the FAH assignment block |
| TAD REST and local evidence disagree, or a required collection page remains unavailable after permitted GET retries | Stop the affected validation unless complete, consistent authorized evidence resolves the gap; never report failed retrieval as absence |
| Same field name occurs in launch and event-class package members | Validate each under its own object scope |
| One FSM object commits while a later object fails | Report partial failure, reconcile before retry |

## FSCR TAD Assignment Policy

This user-directed FSCR policy applies to a requested new or replacement
nonblank TAD assignment, including changing either component of its final
AccountDefinitionCode/AccountDefinitionTypeCode pair. Before definition or COA
lookups, resolve one canonical numeric ApplicationId through the declared
application identity resolver. Under the user-specified rule, ApplicationId >
30000 identifies FAH for this TAD restriction. Compare numerically, not as text.
Reject such assignments with failure_class input_validation and reason_code
fah_tad_assignment_not_allowed, even if native FSM fields expose the assignment
or a compatible definition exists.

The user-facing rejection is "TAD assignment is supported only for seeded
applications." Keep application IDs and the internal classification threshold
out of blocker reports, including raw diagnostic excerpts, under the Disclosure
Rules in ora_error_handling.md. These internal checks do not change that message.

For ApplicationId <= 30000, continue through the existing full identity, status,
native-contract and COA checks. This includes the boundary ApplicationId 30000.
Do not require a separate FAH classification or accountingHubApplications query
for this policy. A missing, malformed, ambiguous or conflicting application ID
blocks identity resolution as catalog_or_metadata_mismatch; never invent an ID
from a name or definition owner. This user-directed FSCR threshold is specific
to TAD assignment; other source-backed capability checks retain their declared
contracts. It does not claim a native FSM prohibition.

Explicit paired clears remain subject to the common clear/native-field policy
without a definition lookup. Omitted TAD fields preserve the existing assignment;
do not block or repair an unrelated change merely because that assignment is
present. A request to set a nonblank FAH assignment is rejected even if it repeats
the existing value.

Acceptance cases: reject new, replacement, one-component-change and repeated-value
nonblank assignments when ApplicationId > 30000; block unresolved/invalid IDs;
verify that 30001 is blocked and 30000 proceeds to ordinary eligibility checks;
validate paired clears; preserve an omitted assignment
during a rounding-only update. These are authored acceptance cases, not executed
live Fusion tests.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSAO.VALIDATE_INPUT | step | 20 | validate_input | valid->MSAO.CHECK_DEPENDENCIES;blocked->MSAO.HANDLE_ERROR | MSAO.CHECK_EVIDENCE | stop | Apply UI Component Coverage, Numeric and Intent Normalization and FSCR TAD Assignment Policy: reject requested nonblank TAD assignments when canonical numeric ApplicationId > 30000; unresolved or invalid IDs block identity resolution. ApplicationId <= 30000 continues through ordinary eligibility checks without a separate FAH classification lookup. Preserve omitted assignments and validate paired clears separately. Validate exact object/region and final Stop/ErrorLimit pair, preserve omission versus explicit clear and reject invalid final states. Normalize intent before source capture; validate prepared archive values without rewriting them |
