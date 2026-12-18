# Manage Subledger Accounting Options Defaulting

Defaults in source code describe creation/display behavior. They are not an
instruction to overwrite target setup. UI-value normalization uses the reviewed
Source Domain Mappings and live-domain policy in ora_reference_lookups.md; it
is not defaulting, and it does not require a new processor.

Apply the common blank-cell policy in `ora_input_validation.md` before this
node. An explicitly blank attribute is a clear request, not an unset value
eligible for a default. These rules apply uniformly to every supported attribute.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Existing option fields | Preserve captured storage, including null, only for omitted changes | Attribute omitted or unchanged baseline value retained | No | resolve_options_baseline |
| New option rows | Use target-supported creation defaults only for omitted attributes; never fill an explicit blank to bypass required-field validation | Supported insertion | No | resolve_fsm_contract |
| CalcSrBalanceFlag | Preserve stored null. Interpret a historical null using the explicit application default returned through Conditional Evidence Producers, then the reviewed display fallback only when its inputs are known; otherwise report effective display unknown. Never turn a display interpretation into a stored update | Reading historical configuration | No | resolve_options_baseline |
| New combination balance maintenance | Obtain target initialization result. Published guidance distinguishes newly initialized combinations from historical null fallback | New ledger/application combination | No | resolve_options_context |
| GlTransProcesses | Preserve omitted storage; an explicit blank clears an allowed override under the common policy. Report effective Processes inheritance separately | No explicit nonblank GL worker override | No | resolve_options_baseline |
| GlTransProcUnitSize | Preserve omitted storage; an explicit blank clears an allowed override under the common policy. Report effective launch ProcessingUnitSize inheritance separately | No explicit nonblank GL unit override | No | resolve_options_baseline |
| StopOnErrorFlag | Derive UI meaning from ErrorLimit under the reviewed transient contract. An explicit Yes retains a valid current limit if omitted; No requires an explicit native limit clear; contradictions block. Do not invent a missing limit | Target specification supports the relationship | No | resolve_fsm_contract |
| Normalized enum or Boolean | No business default: retain original UI value and canonical resolved value; normalize before core source capture, never by editing prepared sources | UI value supplied | No | resolve_option_domains |
| Normalized integer | No business default: retain original numeric input and exact canonical integer; honor input locale and scope before core source capture | Numeric input supplied | No | resolve_fsm_contract |
| Event-class ProcessingUnitSize | Preserve an existing override or its stored absence; do not copy an arbitrary launch count into every event class | Event-class field omitted | No | resolve_event_class_options |
| Journal category | No invented category, default event class, or code | Identity is omitted or unresolved | No | resolve_event_class_options |
| Transaction account definition | Preserve an omitted assignment; process an explicit blank pair as clear; resolve a nonblank full identity without inventing code/type | Assignment omitted, set or cleared | No | resolve_transaction_definition |
| Technical IDs, dates, and version history | No client-generated defaults | All requests | No | resolve_fsm_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSAO.APPLY_DEFAULTS | step | 40 | apply_default | resolved->MSAO.ENFORCE_DESIGN;blocked->MSAO.HANDLE_ERROR | MSAO.CHECK_DEPENDENCIES | stop | Preserve omitted storage and nulls; never default an explicitly blank attribute or turn an explicit clear into omission, zero, false or an inherited display value |
