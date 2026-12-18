# Virtual Card Program Defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| ORA_IBY_FINANCING_PROGRAM.SeededFlag | N | New customer program only; never overwrite an existing flag | No |  |

## Preservation Rules

| Field / context | Behavior | Evidence |
|---|---|---|
| StartDate | No inferred today default; explicit reviewed create date required | SRC-ROOT-EO; SRC-UI-BEAN |
| Audit and provenance | System-managed; never fabricate users, timestamps, request or provenance values | SRC-ROOT-VO; SRC-USAGE-VO |
| Existing SeededFlag | Preserve; supported serialization does not grant permission to convert Oracle seed ownership | SRC-ROOT-EO; SRC-EDM-ROOT-26D |
| Omitted updates | Preserve existing values; a blank is not an instruction to clear | SRC-ADF-XML |
| FinancingProgramId / DefaultTemplateId | No CSV default or invented IDs. UI completion owns the documented synchronization and template initialization | SRC-VC-IMPORT-DESIGN; SRC-UI-BEAN |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| VC.DEFAULTS | step | 40 | apply_default | pass->VC.DESIGN;fail->VC.ISSUES | VC.DEPENDENCIES | stop | For this task |

## Evidence

| Source ID | Source | Location |
|---|---|---|
| SRC-ROOT-EO | VirtualCardProgramEO.xml | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/publicModel/entity/VirtualCardProgramEO.xml |
| SRC-UI-BEAN | VirtualCardProgramBean.java | fin/components/payables/iby/sharedSetup/paymentSystems/ui/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/ui/bean/VirtualCardProgramBean.java |
| SRC-VC-IMPORT-DESIGN | Export Import of Virtual Card Program Setup Screens | Reviewed design evidence retained in developer source register |
