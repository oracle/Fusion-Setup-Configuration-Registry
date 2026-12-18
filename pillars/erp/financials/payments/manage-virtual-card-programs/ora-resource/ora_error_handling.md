# Virtual Card Program Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing/ambiguous references or invalid field | Stop before preview; report row, field and evidence required. Never select the first ambiguous match. |
| Known validation failure | Preserve original input and exact sanitized diagnostic; do not truncate or silently substitute. |
| Import/process/commit failure or uncertain result | Stop. Refresh persisted data before considering retry. The reviewed hook swallows a commit exception; job completion alone is insufficient. |
| Manual Save and Close fails | Keep Imported—manual completion required. Disclose the validation/provider failure and use the supported UI retry only with appropriate authority. |
| Successful FSM persistence | Do not return operational success: hand off the mandatory manual completion and subsequent verification. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before Data Loader | Exact task, candidate changes, current prerequisite evidence and completion limitation. Run Book and Data Loader own processing, preview, approval and writes. |
| After import | Fresh export comparison for intended fields and preserved unrelated rows; no completion inferred from process status. |
| Operational readiness | Successful manual completion evidence and applicable financing/template/provider checks; distinguish legacy VC and CE identity. |
| Failure | Sanitized status and next safe action; no tokens, credentials or protected provider payloads. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| VC.GATE | step | 60 | execution_gate | pass->VC.READY;fail->VC.ISSUES | VC.DESIGN | stop | For this task |
| VC.READY | terminal | 70 | terminal | none | VC.GATE | stop | Validation passed: ready for governed import preparation, not operational completion |
| VC.ISSUES | terminal | 80 | terminal | none | none | stop | Any unresolved input, dependency, lookup, design or gate failure |

## Evidence

| Source ID | Source | Location |
|---|---|---|
| SRC-FSM-AMIMPL | VirtualCardProgramServiceAMImpl.java | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/virtualCardProgramService/applicationModule/VirtualCardProgramServiceAMImpl.java |
| SRC-UI-BEAN | VirtualCardProgramBean.java | fin/components/payables/iby/sharedSetup/paymentSystems/ui/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/ui/bean/VirtualCardProgramBean.java |
| SRC-VC-IMPORT-DESIGN | Export Import of Virtual Card Program Setup Screens | Reviewed design evidence retained in developer source register |
