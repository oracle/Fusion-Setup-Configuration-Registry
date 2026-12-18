# Billing extension reference lookups

## Established native LOV contract

These are existing task LOVs; their business eligibility is established. Do not
ask the user to define a lookup, supply an internal ID, or recreate their owning
setup objects. The unresolved request paths below concern an automated reader
for current target values, not uncertainty about whether the fields are LOVs.

| Reference | Declared name-to-identity mapping | Native membership validation | Important boundary |
|---|---|---|---|
| Event Type | EventTypeName selects the event name and derives DefaultEventTypeId | A supplied event identity is checked against the process-specific eligible list outside application seed processing | The service mapping does not also derive DefaultEventDescription; carry the explicitly reviewed final description |
| Cost Plan Type | CostPlanTypeName selects the financial plan name and derives DefaultCostPlanTypeId | A supplied cost-plan identity is checked against the cost-bearing plan list | The three permitted plan options remain valid candidates; do not narrow selection to Cost Only or add Period Profile and Spread Curve conditions |

Native declaration of these mappings does not prove CSV normalization,
omitted/null semantics, importer error atomicity or independent saved-state
readback. Keep those assertions separate from the established LOV rules.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MBE_REFERENCES | decision | 30 | reference_lookup | resolved->MBE_DEFAULTS;missing->MBE_STOP;ambiguous->MBE_STOP;ineligible->MBE_STOP;unavailable->MBE_STOP | MBE_DEPENDENCIES | stop | Target identity and any requested references must be resolved |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_billing_extension | Existing-setting update, restoration, copy or create_from_installed procedure source | Fresh selected-target populated task export acquired through shared.setup-export.task-level-export for PJB_MANAGE_BILLING_EXTENSIONS, plus acquisition context and PJB_BILLING_EXTENSIONS.csv | Verify exact task/environment, integrity, freshness and all 33 columns. Match exactly one BillingExtensionName; no inferred trimming/case normalization/insert intent | Complete source for unchanged copy/update; create_from_installed consumes only installed ProcedureName, leaving all source settings unchanged. Retain full baseline for preservation | Use Reference Outcome Rules. Unexplained duplicates are ambiguous. Missing row in unverified seeded scope is MBE.LOOKUP_INCOMPLETE with SNAPSHOT_COVERAGE_UNRESOLVED, not proof of absence |
| resolve_billing_cost_plan_type | CostPlanTypeName is supplied, or an authorized request requires selecting a different eligible Cost Plan Type | Fresh selected-target populated Manage Financial Plan Types export acquired through shared.setup-export.task-level-export for PJO_MANAGE_FINANCIAL_PLAN_TYPES, with exact native task metadata and a definition member exposing Name and PlanOptionCode | Verify archive integrity, exact target and task, freshness and the metadata-defined definition mapping before reading it. Require one exact requested Name with PlanOptionCode COST_ONLY, COST_AND_REV_TOGETHER or COST_AND_REV_SEP. When any other eligible value was requested, exclude the original identity and retain the evidence for the chosen alternative. Do not add a plan-class, enabled, date, business-unit, Period Profile or Spread Curve predicate | Canonical Name as CostPlanTypeName and verified PlanOptionCode; retain original reference for restoration. Do not invent or request an internal ID that this native package does not expose | Use Reference Outcome Rules. Missing schema, required columns or scope is MBE.LOOKUP_INCOMPLETE, retaining SNAPSHOT_COVERAGE_UNRESOLVED. An unavailable acquisition is MBE.LOOKUP_UNAVAILABLE. A unique exact match with a proven excluded plan option is MBE.REFERENCE_INELIGIBLE; missing eligibility evidence is MBE.VERIFICATION_UNAVAILABLE. Keep a known original value separate from an unresolved alternative; do not substitute budget instances or ask the user to repair the reader |
| resolve_billing_event_prepayment | CallingProcess I and the Event Type REST contract/response lacks authoritative prepayment classification for the uniquely resolved event; never for CallingProcess R | Fresh selected-target populated Manage Event Types export acquired through shared.setup-export.task-level-export for PJF_MANAGE_EVENT_TYPES; ASM_SETUP_CSV_METADATA.xml and PJF_PROJECT_EVENT_TYPE.csv | Verify completed export, exact task/target, receipt integrity and acquisition freshness, then match one exact EventTypeName to the resolved REST name. Require InvoiceFlag Y and RevenueFlag N consistent with REST, PrepaymentRequest N and PrepaymentApplication N. Either prepayment flag Y proves a prepayment event; blank/missing/unknown flag values do not mean N | Exact event name, both exported prepayment flags, classification and provenance. Preserve REST identity; no synthetic IDs or Event Type changes | Use the fallback contract and Reference Outcome Rules below. Failed/unavailable acquisition is MBE.LOOKUP_UNAVAILABLE; incomplete schema, stale/partial scope, unexplained duplicates or REST/export disagreement is MBE.LOOKUP_INCOMPLETE. A unique consistent invoice event with either prepayment flag Y is MBE.REFERENCE_INELIGIBLE. Unknown flag values leave classification unverified as MBE.VERIFICATION_UNAVAILABLE. Absence from a filtered export after a positive REST match is incomplete coverage, not proof the event is missing |

The resolver consumes an already acquired populated export; it does not submit
an export or obtain authentication. Acquire that export only when the active
workflow has selected it and its project, scope and approval gates pass. A
template or seed-definition file cannot substitute for a current baseline.
The Cost Plan Type reader likewise consumes the owning task's native definition
snapshot, not project budget instances. Its exact member/column mapping must be
validated against that acquisition's metadata before use. This selected route
does not assert that a populated financial-plan snapshot has been acquired or
that an export is authorized by a request for a template alone.
The service's export filter receives an include-seed-data control, so confirm
that the requested seeded rows are actually present; do not assume inclusion.

For eventual saved-state verification, acquire a separate completed export
after the mutation through that same owning workflow and compare the intended
changes and all preserved columns. Reusing the proposed import CSV is not
readback. Restoring Cost Plan Type and Event Type must also restore the original
Event Description. This defines an acquisition/read contract, not a claim that
the selected target has yet returned those rows or that imports are enabled.

## Live Lookups

The Event Type read route has been verified in the selected environment.
Extension and Cost Plan Type records use the local native-export readers above;
they do not need an invented REST URL. Do not convert an extract registration
into a writable API or use UI automation as a runtime lookup fallback. For an
unresolved Event Type, apply the seeded selection fallback below before a final
reference blocker. Other unresolved acquisition and field coverage stay blockers.

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_billing_event_type | EventTypeName is supplied, or an authorized request requires selecting a different eligible Event Type | Selected target, requested event name or authorized alternative-selection policy, and existing CallingProcess | /fscmRestApi/resources/11.13.18.05/eventTypesLOV | EventTypeId, EventTypeName, Description, InvoiceFlag, RevenueFlag, AllowAdjustmentFlag, MigrationFlag, StartDateActive, EndDateActive | Fetch complete pages through core.fusion-api.rest-api-client with onlyData=true, limit=100 and offsets until hasMore=false. Match the exact requested name uniquely, or select a different eligible identity under the authorized policy. Revenue requires RevenueFlag true and InvoiceFlag false, with no prepayment check. Invoice requires InvoiceFlag true and RevenueFlag false plus non-prepayment evidence; when REST lacks that classification, run resolve_billing_event_prepayment against the populated Event Types export before deciding eligibility. Exclude internal system IDs 31 and 32 | Canonical EventTypeName, identity, description and verified process flags; for Invoice retain the authoritative prepayment evidence, using the export fallback when needed | Use Reference Outcome Rules. Missing REST prepayment coverage selects the export fallback; it is not by itself an invalid event or a terminal verification failure. If the fallback cannot establish classification, report its specific lookup/coverage/verification finding. A proven process mismatch, prepayment event or internal identity is MBE.REFERENCE_INELIGIBLE. Failed acquisition, partial pages, no exact match in complete verified scope and ambiguity remain distinct outcomes |

## Seeded Event Type selection fallback

For Event Types only, apply this fallback before the unresolved-reference stop
rules below when the declared REST/export routes cannot derive the requested
event or its required classification, including unavailable/incomplete lookups
and no uniquely resolved match. Do not start an unapproved export to satisfy it.

1. Read [Seeded Event Types](../references/seed-event-types.md). All listed events
   have the user/SME-confirmed business classification Prepayment Indicator No.
   This confirms only non-prepayment, not process eligibility. Apply the same
   process-exclusive match rule owned by resolve_billing_event_type regardless
   of whether evidence came from REST, export or the seeded selection.
   This confirmation is distinct from the source XML's null indicator.
2. Check conversation context and retained task inputs for an exact seeded
   Event Type already selected by the user. Evaluate every supplied or retained
   selection under step 4 before asking for another choice. Reuse a compatible
   selection; neither a previous request to view the list nor silence counts
   as a choice. Preserve a proven incompatible selection as an ineligibility
   finding rather than treating it as missing input.
3. If no compatible seeded selection exists and an existing alternative-selection
   policy authorizes choosing another eligible event, apply that policy using
   the same step 4 rule and retain the original finding and replacement
   provenance. Otherwise display the three-column table
   and ask: "The Event Type could not be derived from REST or the CSV export.
   Please choose a seeded Event Type from the table for this billing extension."
   Without such a policy, retain the original requested value and lookup finding
   until the user chooses an alternative; do not replace it automatically. Pause only the
   dependent Event Type selection, not unrelated work.
4. Match the selected name exactly and apply resolve_billing_event_type's
   process-exclusive match rule. A Both-classified event fails that rule for
   either CallingProcess; return MBE.REFERENCE_INELIGIBLE. Non-prepayment
   confirmation cannot override this failure. Exclude IDs 31 and 32 and all
   prepayment events. Explain the failed rule and request a compatible choice
   only when an alternative-selection policy is not already authorized; never
   silently change the process or event. Do not retry lookups or request more
   prepayment proof to repair a proven process mismatch.
5. Retain the chosen EventTypeName, process category and evidence source
   `user-selected seeded list; SME-confirmed non-prepayment` in task context.
   Use the canonical name in CSV; the displayed seed ID is not a new import
   column. The compatible seeded selection resolves the fallback's event and
   non-prepayment checks without another request for the same choice or proof.
   Do not label the failed REST/export lookup successful or export-verified.

This fallback does not override an observed native rejection or proven conflicting
target classification, create missing setup, invent the required final Event
Description, resolve a Cost Plan Type, or bypass authentication, Run Book,
Data Loader approval and independent saved-state verification. Existing baseline
and preservation requirements remain in force. No additional rule node or
readiness override is needed; record this evidence under MBE_REFERENCES.

## Reference Outcome Rules

Apply the seeded selection fallback first for unresolved Event Types. If a
compatible seeded choice is already recorded, do not return the original lookup
finding as a terminal blocker for the same event; retain it as provenance.
The following outcome distinctions apply to remaining unresolved findings.
Resolve existence
before eligibility: a zero match and a found-but-ineligible identity are different
results. Report a no-match conclusion only when freshness, exact target, complete
pagination or snapshot coverage, schema and authoritative scope are verified.
Do not infer source-wide absence from a filtered or partially covered collection.
Deduplicate repeated representations only when the complete stable business key
and provenance prove they are the same identity; unexplained duplicate rows are
a coverage/integrity problem, not permission to select the first row.

| Observation | Task error code | What Happens |
|---|---|---|
| A required business choice is absent and cannot be resolved from authorized context | MBE.INPUT_REQUIRED | Name the missing business choice and request it once. A supplied name or permission to choose any other eligible value is not missing input |
| No supported reader, access denied, service error, timeout or unreadable response | MBE.LOOKUP_UNAVAILABLE | Preserve the supplied value. Implementation owner diagnoses the supported reader or access; no existence or eligibility conclusion is established |
| Partial pages, stale snapshot, wrong target/scope, missing required fields or unexplained duplicate rows | MBE.LOOKUP_INCOMPLETE | Preserve the evidence and identify the exact coverage gap. Implementation owner completes/verifies it; retain SNAPSHOT_COVERAGE_UNRESOLVED where applicable |
| Fresh complete authoritative lookup contains zero exact identities | MBE.REFERENCE_NOT_FOUND | Say not found in the verified scope. Implementation owner verifies matching/scope and eligible alternatives; ask only for a business choice actually missing after that investigation |
| Fresh complete lookup contains multiple distinct exact business identities | MBE.REFERENCE_AMBIGUOUS | Report ambiguity and business-readable discriminators. Implementation owner resolves full keys/scope before requesting only a genuinely missing discriminator; never choose the first ID |
| Identity is found and current applicable evidence proves a failed eligibility rule | MBE.REFERENCE_INELIGIBLE | Explain the exact failed rule and permissible action. Do not claim a date, enabled, plan-class or business-unit rule absent from the owning selector |
| Identity is found but eligibility or authoritative verification is unproved | MBE.VERIFICATION_UNAVAILABLE | Name the missing evidence after applying the declared fallback, such as Invoice classification still unknown from the Event Types export. Missing REST prepayment coverage alone selects the fallback and is not a final finding. Implementation owner resolves it; do not label the supplied value invalid |
| A requested create/update/restore operation has no qualified supported executor | MBE.EXECUTION_UNSUPPORTED | Keep the reference result separate. Implementation owner completes the execution contract; no alternate value or lookup success enables mutation |

These task codes are reporting outcomes, not new lookup routes. A proven
eligibility failure uses the ineligible transition to MBE_STOP. Other unresolved
findings use the corresponding missing, ambiguous or unavailable stop transition;
expose the precise task code under ora_error_handling.md. Independent findings can share one
consolidated report; dependent checks remain Not assessed. Do not initiate an
extra export or API request solely to populate the report.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Reference condition | Resolve only references used by the requested operation; reference absence is not permission to create another setup object |
| Additional eligibility predicates | Do not invent enabled, effective-date, business-unit or plan-class filters for these extension selectors |
| Event description | UI event selection can copy a description; service reference mapping does not establish the same behavior. Preserve the explicitly reviewed final DefaultEventDescription |
| Internal event types | They are internal system setup, unavailable for user configuration; do not propose their creation or selection |
| Invoice prepayment field absent from REST | Use the current populated Manage Event Types export through resolve_billing_event_prepayment. Do not stop merely because REST omits the indicator; keep acquisition approval separate from classification |
| Revenue prepayment | Not applicable. Do not require prepayment flags or an Event Types export solely for a Revenue selection |
| Incomplete acquisition | Record which fields or pages are missing; never claim no match from partial results or a failed request |
| Target mismatch | Do not use another environment's IDs or historic reference membership as current authority |
| Unknown lookup route | Report MBE.LOOKUP_UNAVAILABLE as an implementation-owned MISSING capability, not missing customer input; no guessed lookup or alternate mutation route is permitted |

## Event Type acquisition and coverage

Use the selected core REST client and its managed external OAuth cache. Apply
the parent offering's REST request preflight and the selected execution
workflow's framework-header policy before any request; keep that policy
consistent across all pages. Read only the configured target. Do not use the
ActiveEventTypesFinder or add date predicates: the extension selector itself
does not impose those conditions.

For the full-row FSM preparation/validation workflow, core.data-loader is the
selected execution owner. Derive the effective REST framework header from its
current mandatory request policy in its declared skill workflow, then
pass that value explicitly using the standard core REST CLI's repeated --header
argument for reference GETs. Record the owning policy and resolved value in
preflight evidence. Do not assume that the generic CLI selects a version or use
an unevidenced server default; do not pin a second numeric pillar default.

The verified response represents InvoiceFlag and RevenueFlag as JSON booleans.
Do not compare them to the CSV strings Y and N without explicit normalization.
The observed response and Describe metadata omit the prepayment indicator.
This endpoint resolves names and process flags; for Invoice, use the export
fallback below when the REST contract does not supply authoritative prepayment
classification. Do not substitute AllowAdjustmentFlag or infer non-prepayment
from InvoiceFlag alone. The Revenue rule has no prepayment predicate and does
not require this fallback. Lookup evidence does not authorize an import, change
the Event Description or verify saved-state preservation.

## Invoice prepayment export fallback

Reuse a qualified current populated export when available; otherwise select
shared.setup-export.task-level-export for PJF_MANAGE_EVENT_TYPES under the active
project workflow and its required export approvals. Store acquired exports in
the project's exports directory. This is read evidence, not an Event Type setup
change or permission to import Event Types.

Require a completed same-target native export and its receipt, including exact
ZIP digest, task, environment and UTC acquisition time. Apply the same 24-hour
acquisition bound as the Billing Extensions baseline; refresh if known changes
make the snapshot stale. Verify ZIP integrity and the metadata's definition
mapping before reading PJF_PROJECT_EVENT_TYPE.csv. Require EventTypeName,
InvoiceFlag, RevenueFlag, PrepaymentRequest and PrepaymentApplication. The tax
and translation members do not replace the primary definition row.

Match the exact REST-resolved EventTypeName uniquely, without case folding,
trimming, translation substitution or choosing the first duplicate. Require
InvoiceFlag Y and RevenueFlag N consistent with the REST boolean flags. Hold
conflicting snapshots for reconciliation rather than choosing the convenient
result. A REST-positive event absent from the export may be filtered/seeded;
report incomplete export coverage, not event nonexistence.

| PrepaymentRequest | PrepaymentApplication | Invoice classification |
|---|---|---|
| N | N | Non-prepayment; this predicate passes, subject to the other Event Type rules |
| Y | N | Prepayment request; ineligible for this Billing Extension Invoice selector |
| N | Y | Prepayment application; ineligible for this Billing Extension Invoice selector |
| Y | Y | Contradictory native classification; hold as incomplete/inconsistent evidence |
| Any other combination | Any other combination | Missing/blank/unknown flag values do not establish non-prepayment; an authoritative Y still proves prepayment |

The service exports these two Y/N flags from its native prepayment indicator;
do not expect a literal PrepaymentIndicator column in this CSV. Header presence
establishes the mapping only. A header-only template contains no current event
classification and cannot clear the runtime check. When either valid flag is Y,
the event is not non-prepayment; do not pass it because the other flag is blank.
If this export fallback does not resolve the event or predicate, apply the
Seeded Event Type selection fallback above. Retain the original unavailable,
incomplete, ambiguous or unverified finding as provenance. Preserve previously
supplied SME classification as evidence, but never describe it as export-verified
until an actual matching populated row has been checked.
