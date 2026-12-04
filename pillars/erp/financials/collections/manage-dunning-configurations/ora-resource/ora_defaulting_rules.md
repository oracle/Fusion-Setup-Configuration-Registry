# Dunning defaulting rules

Execution-blocked static task guidance. Field, dependency and execution holds remain. Compiler completeness does not qualify candidate preparation or import.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| EnabledFlag | No task-supplied default. Obtain explicit enabled intent when needed for a new-row design. EO metadata declares N, but FSM omission timing is not qualified; retain QUAL-DEFAULTS rather than filling N | New-row design or unresolved missing value; unrelated update omission retains the preservation hold | Do not replace explicit business intent or enable a plan implicitly |  |
| CallbackFlag | No task-supplied default. Clarify explicit callback intent when the selected design needs it. EO metadata declares N, but omission/default execution is unqualified; do not convert missing input to N | Selected callback design or unresolved new-detail omission | Do not infer callback intent |  |
| Omitted detail/translation rows | Preserve existing rows; no default removal/replacement | Partial update intent | Never drop an omitted row |  |
| Explicit blank business field | Clear request, subject to mandatory/key/history/type/operation validation | Deliberate blank in business input | Do not backfill a default or silently reinterpret as omission |  |
| StageNumber | No task-supplied allocation. Collect a positive explicit staged value using input validation. EO expression returns 1 for a null maximum, otherwise maximum + 1, but its FSM invocation/timing is unqualified; do not use it to allocate or renumber | Staged detail with missing stage; source expression is not a contiguity guarantee or import default | Do not fill or renumber stages from this observation |  |
| CallbackDays | No task-supplied 7-day default or automatic clear. For requested Y collect explicit positive days; for other intent retain the separate omission/clear contract. Setter side effects and FSM assignment order remain subject to QUAL-DEFAULTS/QUAL-SWITCHES | Selected callback design; null flag handling and preservation remain unqualified | Do not supply 7, clear a value, or override explicit intent from this observation |  |
| All other transported fields | No task-supplied default. Evaluate exact field/operation requiredness, ask for required missing intent and retain unqualified omission/clear behavior as evidence_unresolved. No optional omission is declared safe solely by this policy | Missing input is assessed by exact field/operation context | No silent fill from a sample export, UI display or another task |  |

These cells define the task's explicit no-synthesis policy, not new application
defaults or qualified wire-level omission. Preserve supplied zero/false values,
explicit clear intent and source blanks. All 44 field operation dispositions
remain unresolved. Candidate preparation remains blocked by the qualification
holds even when this authoring table compiles without placeholders.

## Callback side-effect and preservation boundary

The reviewed setCallbackFlag setter stores its argument and then calls
value.equals("Y"). Y calls setCallbackDays(7); another non-null value calls
setCallbackDays(null). The reviewed method has no null guard. This is a source
side effect, not a qualified FSM default, a blanket invalid-code validator or
proof of the error produced by an import. Do not simulate an import by applying
these setter effects to a candidate or silently replacing supplied CallbackDays.

In the reviewed CorrespondenceuiAMImpl DuplicateRow UI path, CallbackFlag is set
before CallbackDays is copied from the existing detail. That later assignment
can overwrite a setter-produced value in this path. It does not establish the
FSM importer's invocation/order or authorize applying a seven-day default or
automatic clear. Preserve the separate QUAL-DEFAULTS and QUAL-SWITCHES holds.
Source IDs: DUN-SRC-FUP-DETAIL; DUN-SRC-FUP-COPY.

Before enabling an operation touching either callback field, qualify explicit
flag/days combinations, omitted fields and intentional clears through the exact
supported task transport. Verify whether setter invocation and assignment order
alter supplied or unchanged days. Reconcile both fields and every untouched
detail/translation row from a fresh readback. Preserve the pre-change pair and
require separately reviewed restoration evidence. No live callback experiment,
new default, clearing implementation or runtime capability is authorized here.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.DEFAULTS | step | 40 | apply_default | checked->DUN.DESIGN;blocked->DUN.RETURN_ISSUES | DUN.REFERENCES | stop | Selected Dunning task |

## Evidence

| Source ID | Location / revision | Supported claim |
|---|---|---|
| DUN-SRC-DUNNINGPLANEO | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanEO.xml | Entity metadata declares Name-only uniqueness, aged-bucket validation and enabled-plan detail validation callback. Annotation precision is not an import contract or a proven byte/character limit. |
| DUN-SRC-DUNCONFDETAILEO | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEO.xml | Entity metadata defines StageNumber/DunningPlanId/AgingBucketLineId AltKey; positive stage; aged line required; staged WaitDays required and nonnegative; TemplateName required; callback Y requires positive CallbackDays. |
| DUN-SRC-DUNCONFDETAILEO-STAGE | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEO.xml:109-118 (captured label 261119.0600.S) | Staged EO expression returns 1 for a null detail maximum, otherwise maximum StageNumber + 1. No FSM default, stage allocation, contiguity or preservation contract is inferred. |
| DUN-SRC-DUNCONFDETAIL-IMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEOImpl.java:202-209 (captured label 261119.0600.S) | setCallbackFlag stores the value then calls value.equals(Y): Y assigns CallbackDays 7; another non-null value clears CallbackDays. The null argument and FSM setter invocation/order remain unqualified. |
| DUN-SRC-AMIMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |

Source code evidence is scoped to FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, label 261119.0600.S where stated. Deployed-source and target-release parity remain unverified. A source link is a navigation pointer, not proof of a fresh search.
