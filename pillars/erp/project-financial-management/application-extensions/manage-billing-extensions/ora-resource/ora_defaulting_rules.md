# Billing extension defaults and preservation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MBE_DEFAULTS | step | 40 | apply_default | complete->MBE_DESIGN | MBE_REFERENCES | stop | After verified reference resolution |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CallingProcess | Preserve source value | Unchanged create_copy only | No | |
| AmtReqdFlag, PercentageReqdFlag, TrxIndependentFlag, BeforePreProcessFlag, BeforeDeletionFlag, AfterDraftCreationFlag | Preserve every source value | Supported customer copy; never reset to model initialization defaults | No | |
| PredefinedFlag | N | New customer definition only; never impersonate application-created setup | No | |
| Existing settings | Preserve the complete original value for every field not requested for change | Update or restoration preparation | Never replace an existing Y with an initialization default | |
| DefaultEventDescription | Explicitly reviewed final description | Deliberate Event Type change | No automatic import description-copy assumption | |

## New definition initialization

For create_from_installed, resolve only ProcedureName from the exact installed
source. Materialize a new full row; do not copy source dates, descriptions,
references, flags, order or flexfields. These defaults describe the new-record
model and manual Create form, not values inferred from a populated source row.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CallingProcess | R | New initialization only, when omitted | No; explicit I or R wins | |
| AmtReqdFlag, PercentageReqdFlag, TrxIndependentFlag, BeforePreProcessFlag, BeforeDeletionFlag, AfterDraftCreationFlag | N | New initialization only, when omitted | No; explicit valid Y/N wins, subject to process rules | |
| PredefinedFlag | N | Every new customer definition | No; user override is unsupported | |
| ProcessingOrder, StartDateActive | No default | New initialization | Required explicit business values | |
| EndDateActive, ExtensionDesc, EventTypeName, CostPlanTypeName, DefaultEventDescription | Blank | New initialization only, when omitted or explicitly blank | No; supplied values win; Event Type requires final nonblank description | |
| AttributeCategory, Attribute1 through Attribute15 | Blank | New initialization, no flexfield migration | No; user overrides are unsupported | |

Retain initialization provenance in expected-state.json: exact procedure source,
explicit fields and defaulted fields. Business date normalization must preserve
the requested calendar date in native YYYY/MM/DD. Native service metadata is not
proof of blank acceptance; qualify the exact prepared row through terminal FSM
outcome and independent saved-state verification. Never invent a description to
make a requested blank pass.

## Preservation contract

Delivered extension definitions can already have an Event Type and Event
Description. Cost Plan Type may be unconfigured. Seeded status does not decide
whether either field is null. Read the actual target record and preserve its
values unless the request explicitly changes them; do not initialize both
references to null or apply seed-file values over user-maintained setup.

| Situation | What Happens |
|---|---|
| Omitted update value | Copy its exact baseline value into the full row; retain a blank only where originally blank. No omitted-column or blank-as-preserve behavior is assumed |
| Explicit blank on an existing record | An empty string replacing a nonempty value requests a clear; apply the held-operation boundary in ora_design_enforcement.md and report MBE.EXECUTION_UNSUPPORTED through ora_error_handling.md. An unchanged existing blank is preserved. JSON null fails the input contract and is never a preservation or clear token. New optional blank initialization remains separate |
| Start date, order or procedure on copy | Retain the unique current source values; never borrow an unrelated seed definition, invent defaults or deploy procedures |
| Change Event Type | Review the final Event Description; preserve it explicitly during import preparation |
| Restore a tested update | First pause for SME verification of saved results. After explicit user confirmation to revert, restore original nonempty Cost Plan Type, Event Type and Event Description through the owning execution workflow and compare every unchanged field to the baseline. A restoration that would clear a nonempty current value to original absence stays held by ora_design_enforcement.md until a supported clear/restoration contract is qualified |
| DFF values | Preserve AttributeCategory and all 15 attributes on update/copy; new initialization leaves them blank and does not migrate source values |
