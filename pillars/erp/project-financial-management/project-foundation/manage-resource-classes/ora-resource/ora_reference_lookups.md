# Resource Class Reference Lookups

The owning task export workflow supplies the authoritative current native task schema and populated state. These rules inspect those prepared artifacts; they do not open the task UI or make an external call. A failed, partial or stale read never proves absence.

For Resource Classes only, use scripts/native_fsm.py's object-bound schema
comparison: validate exact object names, node paths, attributes, types and CSV
headers. Require the two unique NodeSequence values 1 and 2, but allow either
object to carry either value and allow descriptor-row order to differ between
independent acquisitions. That numbering difference alone is not a schema
mismatch. Preserve the original populated-export XML bytes in the proposal;
do not rewrite metadata or relax final-upload byte-preservation checks. Other
reference tasks keep their own declared schema contracts.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_resource_class_artifacts | Prepare update and compare independent readback | Complete target-bound native template and populated task export artifacts; explicit requested class and class/unit pairs | Bind PJF_MANAGE_RESOURCE_CLASS_ATTRIBUTES and target; validate safe ZIP paths, exact metadata, both ordered headers and completed receipts; at most one parent per class and no duplicate class/unit pair; retain all current values and child rows | Verified schema, current parent/children, preservation baseline and checksums | Missing/incomplete evidence and duplicates hold; a selected seed omitted by a complete unfiltered data export uses the documented seeded FSM row |
| inspect_resource_class_spread_curve_artifact | Explicit spread change, or seeded parent omitted for an expenditure-default request | Complete approved target-bound Manage Spread Curves populated export supplied by the owning task export workflow | Bind PJO_MANAGE_SPREAD_CURVES and selected target; inspect PJO_SPREAD_CURVE.csv Name, SpreadCurveCode, StartDate and EndDate; exact name must identify one distinct curve for spread changes. For an omitted association parent resolve the exact target Name by seeded code PRORATED_EVEN. Validate date shape and start not after end. Check any supplied qualified application date inclusively; without one report current eligibility deferred_to_fusion under the existing native FSM resolver, never locally verified. Only the selected class's already assigned inactive curve may be preserved | Canonical Name and SpreadCurveCode, date-shape checks, explicit eligibility ownership and export receipt; native importer resolves target ID and current eligibility | Missing, ambiguous or incomplete references and invalid supplied dates hold; absent caller date defers current eligibility to native FSM without guessing a clock; do not export another task without its applicable read authorization |
| resolve_expenditure_association | One additive seeded-class request only | Complete fresh target-bound PJF_MANAGE_PROJECT_UNIT_ORGANIZATIONS, PJF_MANAGE_PROJECT_UNITS, PJF_MANAGE_PROJECT_UNIT_SET_ASSIGNMENTS and PJF_MANAGE_EXPENDITURE_TYPES owning exports plus complete current Resource Classes baseline | Use exact pinned physical schemas in scripts/native-association-schema.json. Resolve PRJ_PU_ATTRIBUTES business code and OrganizationCode joins to unique name/identity, active PRJ_PROJECT_UNIT classification and PJF_PROJECT_UNIT implemented membership. Resolve exact Name/PJF_TRANSACTION_TYPES assignment and explicit expenditure parent with its class-appropriate linkage and exact assigned SetCode membership. Validate any supplied qualified date; otherwise use the identical native organization occurrence with covering information/classification intervals. If the seed parent and native occurrence are omitted, check interval overlap and defer current effectivity to Fusion. Accept only intrinsic assignment determinantType=PU scope, no extra filters | Resolved native child Name, ClassificationCode, organization EffectiveStartDate, explicit type and both selected class IDs; preservation/reference hashes and current-organization qualifier | Missing/ambiguous references, inactive unit, unsupported scope, incompatible intervals, known existing pair, mismatched set or disallowed linkage hold; no default/COMMON fallback or master creation |

## Live Lookups

Equipment requires the target-language meaning of canonical HOURS from Standard
lookup PJF_UNIT, through core.fusion-api.apps-common.lookups and the existing
Core REST client at /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_UNIT/child/lookupCodes.
Acquire every page with LookupCode, Meaning, EnabledFlag, StartDateActive and
EndDateActive. Require exactly one enabled/effective HOURS code in the selected
language; retain target/language/calendar/read provenance and pass its Meaning
to native_association.py as --hours-meaning. Compare it literally to the selected
expenditure type's UnitOfMeasure1. Missing or conflicting authority blocks
Equipment only; never hardcode an English label or ask the customer for a code.

No live lookup or write adapter for material changes, existing expenditure-default changes, planning usage is enabled. One additive seeded-class association uses the declared local owning-export resolver above. Spread-only requests consume only their applicable spread artifacts and never require new expenditure selection. For a batch, run exact curve/date and current-assignment checks for every entry against the same target/release; validate all before preparing one artifact. An inactive current assignment exception is per class, never shared with another entry. Broader class/material eligibility below is reference guidance, not extra enabled scope. No assignment REST read is required when the selected complete native owning export uniquely establishes exact group/set identity.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Spread curve | Exact native FSM name resolution uses SpreadCurvePVO and its SYSDATE predicate. Validate shape/order first; supplied qualified dates must pass inclusive local checks. Without caller date report deferred_to_fusion and pending native validation. Missing end is open. Preserve the currently assigned curve even when inactive; no end-day UI/import parity claim |
| Expenditure | Resolve the selected unit's transaction-type set. Labor allows OT/ST; Equipment USG/WIP with HOURS; Material Items INV/WIP; Financial Resources BTC/ER/VI/USG/PJ. Do not add an active-date predicate not present in this task |
| Project Unit | A new or changed child selects an existing implemented project unit with active status A, classification PRJ_PROJECT_UNIT and applicable effective dates. Resolve its transaction-type set rather than substituting its default set; preserve unrequested current child state |
| Item master | Require inventory classification and evidence the organization is referenced as a master by inventory organization parameters |
| Catalog | Resolve actual catalog identity/code and multiple item-category assignment disabled |
| Target and cardinality | Exact target/business context and complete pagination are mandatory. An unsuccessful read is unknown state |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFRC.ARTIFACTS | step | 20 | evaluate_result | verified->PJFRC.REFERENCES;issues->PJFRC.ERROR | PJFRC.INPUT | stop | Inspect current native artifacts through inspect_resource_class_artifacts |
| PJFRC.REFERENCES | step | 30 | evaluate_result | resolved->PJFRC.DEPENDENCIES;issues->PJFRC.ERROR | PJFRC.ARTIFACTS | stop | Spread request uses inspect_resource_class_spread_curve_artifact; additive seeded-class request uses resolve_expenditure_association and resolves PRORATED_EVEN only if its selected parent was omitted |
