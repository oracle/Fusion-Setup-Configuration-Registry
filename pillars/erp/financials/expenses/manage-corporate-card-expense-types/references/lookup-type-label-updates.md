# Fixed lookup-type Meaning and Description

## Required lookup and Data Loader workflow

Select core.fusion-api.apps-common.lookups (Generic) for the fixed
EXM_CARD_EXPENSE_TYPE identity and field prerequisites. Writes must then use
core.data-loader. The task's registered Data Loader label-update contract is
not qualified, so label execution is currently blocked. The Expenses pillar
can still validate label intent, retain the complete stage plan and compare
independent readback. It must not send a direct REST write.

Read [ora_rest_execution.md](../ora-resource/ora_rest_execution.md) for the
contract gap and qualification requirements. No Core modification, Task Hook
REST command or fabricated loader envelope is offered as a workaround.

## Why parent FSM import stays excluded

The previous seeded-parent CSV update failed with FND_DUPLICATE_LOOKUP_TYPE
while a code row succeeded. The projected parent CSV route remains withdrawn.
Historical PATCH/readback evidence supports endpoint feasibility; it does not
supply current approval, identity, Describe or privileges.

## Preparation and approval

1. Bind the active project/Run Book, task, configured environment and privileges.
2. Capture current full lookup evidence with --bind-parent-view. Use the actual
   view ID in the documented finder, exact returned URI and complete pages.
3. Run prepare_lookup_type_patch.py with the original workbook/evidence and a
   new selected-project artifact directory. Review payload.json and the full
   recovery-plan.json. The helper performs no HTTP and grants no approval.
4. Run --verify-prepared to recheck source and payload integrity. Changed
   workbook, evidence, captured sources, URI, body or code-stage plan blocks;
   evidence older than five minutes requires new capture/preparation.
5. Both preparation and verification return BLOCKED_LOADER_CONTRACT and a
   nonzero exit status while preserving the validated intent. Qualify the
   registered Data Loader business object, returned-item key and update fields
   with tests before enabling execution. Keep Apps Common prerequisites and
   delegate immutable preview, approval and submission to Data Loader. Do not
   request approval for, or execute, the withdrawn direct REST route.

Only Meaning (80 characters) and Description (240 characters) may be supplied;
live metadata may impose stricter limits. Blank fields preserve current values.
No identity, module, configuration, security, DFF or translation changes occur.

## Mixed workbook and recovery

Keep label and code outcomes separate. After the approved label stage, fresh
independent readback must prove labels plus protected parent/code values.
Only then may the original workbook enter code FSM preparation. The builder
accepts supplied parent labels only when already satisfied by that fresh raw
evidence, records verified_parent_labels, and emits no parent CSV row. Any
unmet label blocks before partial candidate creation.

The code stage retains its native immutable preview, approval, import and
reconciliation gates. No cross-route atomicity or whole-workbook success is
promised before both stages verify. On failure, lost response or timeout,
read actual state first; never replay a failed combined ZIP or already
successful creates. A correction requires new evidence, review and approval.

verify_lookup_type_patch.py is an offline comparison helper. It cannot by
itself establish capture custody or process success; the active workflow owns
those records and durable run/token-usage evidence.
