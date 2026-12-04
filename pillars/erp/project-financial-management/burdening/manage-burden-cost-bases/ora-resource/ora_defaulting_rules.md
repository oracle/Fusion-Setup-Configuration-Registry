# Manage Burden Cost Bases Defaults and Preservation

For create/reconcile, established burden purpose can select INDIRECT COST.
For explicit updates, omitted type is resolved from one exact existing name in
the complete current baseline, then reference-validated; this is preservation,
not defaulting. Multiple matches need a type choice; no match stops update.
Never use a create default to change an existing update identity.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CostBaseType | INDIRECT COST as the lookup candidate; validated native code used for matching | Create/reconcile only, omitted type after established burden-calculation purpose. Explicit update preserves the uniquely resolved saved type before TYPE and never uses this default | No | resolve_active_cost_base_type |
| StartDateActive | Current business date in the confirmed workflow business IANA timezone, from one shared aware capture; freeze and serialize YYYY/MM/DD | New create candidate with omitted start; supplied dates win, omitted update starts are preserved. FSCR policy, not verified Fusion UI default | No | resolve_cost_base_create_start |
| ReportSortOrder | 10 | Create candidate, including authorized unavailable-baseline fallback, and field omitted | No | |
| Description | Empty string | Create candidate, including authorized unavailable-baseline fallback, and field omitted | No | |
| EndDateActive | Empty string for open-ended row | Create candidate, including authorized unavailable-baseline fallback, and field omitted | No | |
| Description,StartDateActive,EndDateActive,ReportSortOrder | Preserve exact existing value, including already-empty optional values | One baseline match and field omitted; apply only explicitly supplied non-key changes | No | find_cost_base_in_fsm_baseline |
| CostBase,CostBaseType | Preserve resolved composite identity | Existing match; identity fields are never update deltas | No | find_cost_base_in_fsm_baseline |

Presence comes from normalized runbook inputs. Blank required text is invalid; an explicit null/clear request is not omission. Do not apply create defaults over existing values. Record defaulted, supplied and preserved fields in the preview facts; the runbook owns row materialization and ZIP generation.

For Description and EndDateActive, retain three distinct input states: omitted,
explicit empty/clear, and explicit populated value. After a verified baseline
selects create, an explicit empty optional value materializes as an empty CSV
cell; after it selects an already-empty existing value, that empty value can
remain empty. An explicit null may express clear intent only for these optional
fields; it is not a native CSV sentinel. Normalize an unambiguous business clear
into clear_fields and materialize an empty native cell through the owning runbook's complete-row materialization after applying the defaulting resource.
Blank input without explicit clear intent is ambiguous. Unknown existing state plus clear intent
must stop: the create fallback does not authorize replacing that intent with a
default. Use the decision table in ora_defaulting_rules.md#optional-value-decisions.

Use the resolve_cost_base_create_start declarative resolver only for a new row.
Evaluate supplied update dates under the input and final-row rules.
A valid supplied ISO date wins. For omitted create dates use the selected
workflow's confirmed business IANA timezone. An agreed project/user timezone is
acceptable; never silently select the host timezone or assert Fusion UI parity.
Missing or invalid timezone context holds only rows needing this default.
Explicit blank/null/clear or invalid starts are not omission and remain invalid.

Capture one aware instant per batch and pass the same captured_at to every new
row. Retain business_date, native_date, provenance, business_timezone and
captured_at. For a single row, capture one aware instant as well; UTC may represent that
instant but is not an assumed business timezone. Serialize the date
explicitly before source capture, revalidate the full interval and disclose the
date/timezone provenance in task review. Context never becomes extra CSV columns.

Freeze the date through packaging and approval; midnight does not rewrite an
existing proposal. Intentional re-preparation uses a new capture and the normal
fresh loader lifecycle. Updates preserve the exact verified native baseline
start when omitted. This follows the Expenditure Categories business-date
policy, not an FSM importer default. It authorizes no new browser, REST or SQL
reads. Type-effectiveness checks keep their separate target-clock/deferral policy.

Defaulting resolves a calendar value, not a CSV string. Keep business input and
presence provenance separate from native serialization. All supplied or defaulted
dates use YYYY/MM/DD in the original package; carry omitted update dates exactly
from the verified baseline. Check the baseline's populated dates against that
format before use. Conflicting target evidence blocks preparation rather than
silently rewriting preserved values. See ora_defaulting_rules.md#business-date-policy.

For fallback candidates there are no known existing values to preserve. Apply
the disclosed create defaults and never mark a field as preserved. If Fusion
matches an existing row during import, defaults may affect that row or Fusion
may reject the package; the preview must state this uncertainty. A CSV package
does not enforce insert-only behavior merely because FSCR labels it create.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCB.DEFAULTS | step | 50 | apply_default | applied->PJFBCB.FINAL;issues->PJFBCB.ERROR | PJFBCB.BASELINE | stop | Apply confirmed-business-timezone create default or hold missing context; preserve supplied/existing dates and operation intent; record all default provenance |

## Optional-value decisions

Apply these Codex directives after the reference resolver selects the permitted
operation and verified saved identity. Presence is separate from value: zero
is supplied, an empty optional value is not omission, and an explicit existing
create never enters merge/no-op.

| Verified existing state | Requested optional input | Preparation decision |
|---|---|---|
| New key proven absent | Omitted | Apply the empty create default. |
| New key proven absent | Explicit empty optional field with clear business intent | Materialize an empty native cell; retain supplied provenance. |
| Existing populated value | Omitted | Preserve the exact baseline value. |
| Existing populated value | Supplied nonempty value | Overlay only that non-key field and retain all others. |
| Existing populated value | Explicit clear of Description or EndDateActive | Retain clear_fields as orchestration context and materialize an empty cell in the complete row. A conflicting populated value or ambiguous blank/null requires clarification. |
| Existing empty value | Omitted or explicit empty optional field | Keep empty; no-op only when every final field equals the baseline. |
| Unknown baseline | Any clear/blank/null intent | Hold; fallback cannot establish absence or preservation and cannot default away a requested clear. |
| Unknown baseline | Reconcile without clear intent | Apply only the disclosed fallback defaults; never claim preservation or insert-only behavior. |
| Unknown baseline | Explicit create or update | Hold with PJFBCB.BASELINE_REQUIRED. |

Compare all six final fields with the verified baseline. Report exact supplied,
defaulted, preserved and cleared values to the owning package workflow.
Clear context is never a CSV column or native null sentinel. Validate dates,
lengths and order after materialization using the owning input rules.

## Business-date policy

The invoking workflow supplies the confirmed business IANA timezone from an
approved project/user decision, not an attachment assertion. Capture one aware
instant for the entire new-row batch before source freeze. Convert that instant
to the confirmed timezone's calendar date for omitted create starts; retain
business_date, native_date, provenance, business_timezone and captured_at.
Explicit valid starts require no timezone default; omitted update starts retain
the baseline. Missing or invalid required context returns
PJFBCB.DEFAULT_DATE_UNAVAILABLE. Blank/null/clear/invalid starts are not omission.

Freeze the proposal through approval and resumption. Midnight does not recompute
a pending date. Intentional re-preparation captures a new instant and uses fresh
validation/preview/approval. During Task Hook evaluate the frozen captured rows;
do not call a date resolver or rewrite captured content. No fixed yesterday
offset, copied UI date, workstation default or assumed Fusion timezone is valid.
This is the same business-date policy used by Expenditure Categories; it is not
proof of Fusion UI or native-import date defaulting. Reference eligibility uses
its separate database-date/deferral contract in ora_reference_lookups.md.
