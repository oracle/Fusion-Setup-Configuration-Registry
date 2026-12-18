# Manage Burden Cost Bases Input Validation

Source: Confluence draft 1 and the agreed FSM-baseline workflow. The runbook supplies normalized requested rows, presence information and artifact references; these resources do not introduce a separate input processor.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and environment | Task PJF_MANAGE_BURDEN_COST_BASES, target, active project/runbook context | Return missing input | Resolve through owning project workflow before any live operation | Every package request | |
| Requested business rows | One or more CostBase values, optional type/non-key fields, and retained operation_intent context: create, update or reconcile | Resolve missing identity or contradictory business intent; unqualified rows use reconcile | Preserve explicit create/update wording; a baseline match must not erase it. Context is not a CSV column | Every request | |
| Native artifacts | Target native template plus completed unfiltered data export or recorded unavailable-download fallback from an attempted data export | Hold if template or export-attempt evidence is missing | Owning task-level export acquires artifacts; template mode and data mode are distinct; unavailable download follows the user-authorized fallback | Package preparation | inspect_cost_base_fsm_artifacts |
| Create business-date context | Confirmed workflow business IANA timezone and one shared aware captured instant | Hold rows needing the default; request timezone context or an explicit start | Resolve locally before source capture; supplied/preserved dates need no timezone. This policy does not establish UI date parity | Omitted StartDateActive after operation selection permits create | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| CostBase | Require nonblank text of at most 30 characters; retain exact identity text | INPUT and FINAL | |
| CostBaseType | Accept nonblank native code or exact display meaning. Explicit update omission follows Update identity context below without a create default. Create/reconcile omission requests the documented default only after burden purpose is established; unresolved purpose needs clarification. Reject explicit null or blank identity | INPUT; native code required at FINAL | |
| Operation intent | Validate create, update or reconcile in context; reject conflicting row/envelope/prose intent. Explicit create of an existing key must not reach merge or NOOP | INPUT for intent; BASELINE for identity outcome | find_cost_base_in_fsm_baseline |
| Update identity context | Explicit update with omitted type defers identity resolution until ARTIFACTS has a complete current baseline. Before TYPE, apply find_cost_base_in_fsm_baseline to resolve the saved update identity: one exact name retains its saved type, multiple types require selection, zero matches stops update. Never default to burden type. Explicit blank/null remains invalid; create/reconcile rules unchanged. Ask for a missing replacement value rather than inventing a change or no-op | INPUT context; after ARTIFACTS before TYPE | |
| Description | Text at most 250 characters when supplied; unambiguous clear requests normalize to clear_fields, not omission; empty/null input alone must be clarified | INPUT and FINAL | |
| Optional clear context | clear_fields is a unique list containing only Description and/or EndDateActive, outside CSV. Require exact existing identity and complete baseline; reject contradictory populated values or required/key clears. Apply the defaulting resource's presence/merge directives before the owning workflow prepares the ZIP; preserve every omitted field | INPUT and merged FINAL | find_cost_base_in_fsm_baseline |
| Dates | INPUT: resolve supplied business dates to real calendar values; ISO YYYY-MM-DD is accepted business input, never the native CSV format. Reject reversed supplied intervals; equality passes without a current-date input. FINAL: require materialized start, recheck calendar ordering after defaults/merge, and strictly validate every nonblank native CSV date as zero-padded YYYY/MM/DD, including preserved dates. Empty end is permitted by the presence/preservation rules; empty start, malformed dates and mixed native formats block. Use the task date helper on the original ZIP before handoff; evaluate the exact final upload artifact during the installed Task Hook workflow before preview. Do not reread the original source or rerun rules after approval | INPUT for supplied business dates; FINAL for complete merged/native row | |
| ReportSortOrder | INPUT accepts numeric business values including fractions; the Codex directive rounds decimal values to integer using ROUND_HALF_UP before freeze, retaining requested/native values and provenance. Reject boolean, nonfinite or ambiguous locale input; validate nonnegative result and 18-digit native precision. FINAL requires strict nonnegative integer text; never repair frozen/captured sources. Omitted create defaults to 10; omitted update preserves exact saved value | INPUT when supplied; FINAL always | |
| Field set | Business fields are exactly CostBase,CostBaseType,Description,StartDateActive,EndDateActive,ReportSortOrder; keep operation intent/presence/evidence as context, never add CSV columns | INPUT and FINAL | |
| Candidate shape | All six columns in native order; one complete materialized row per changed identity; no duplicate requested keys; unchanged rows identified separately | FINAL | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| INPUT | Check supplied values and a fully supplied date interval without current-date evidence; omitted defaultable/preserved fields are not errors yet | Reject invalid supplied inputs before external acquisition; otherwise resolve artifacts, type and baseline | |
| FINAL | Validate the fully merged/defaulted values, including preserved dates; compare parsed calendar values for business equality and require exact native YYYY/MM/DD representation separately | Return row/field-specific failures before package preview; do not normalize a frozen or captured package | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCB.INPUT | step | 10 | validate_input | valid->PJFBCB.ARTIFACTS;issues->PJFBCB.ERROR | none | stop | Retain and validate business operation intent and supplied fields, including explicit date intervals; no date-default evidence required until a new omitted start is established |
| PJFBCB.FINAL | step | 60 | validate_input | valid->PJFBCB.DEPENDENCIES;issues->PJFBCB.ERROR | PJFBCB.DEFAULTS | stop | Validate complete row after defaults and baseline merge |
