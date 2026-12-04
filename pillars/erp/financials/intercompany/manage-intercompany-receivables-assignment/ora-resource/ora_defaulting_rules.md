# Receivables Assignment Defaults

Oracle 26D describes an on-account reversal outcome when the standard-credit-memo
option is off. That functional behavior is not a CSV default or blank encoding.
The assignment's reversal choice supplies a default that individual reversals
may override. Do not infer that existing invoices are changed by setup maintenance.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Credit-memo option representation | Explicit standard/on-account maps to assignment-native Y/N; no inferred create default; preserve a legacy baseline blank distinctly and require negative type for Y | Option supplied | No | resolve_icra_package_contract |
| Omitted update fields | Retain authoritative current values from validated current same-task target export; explicit clear requests are unsupported and block preparation | Update | No | resolve_icra_assignment |
| Audit values and generated identity | Assignment entity uses generated global identity and native service-managed audit/version fields; preserve template behavior, never copy another row's values or add omitted ID/version columns | Create | No | resolve_icra_package_contract |
| Blank business input | No default; distinguish omission from explicit clear and retain current values only from a complete target baseline | Update | No | resolve_icra_assignment |
| Sibling flags and names | No inherited Enabled default, Y/N encoding, reference selection or memo line | Every assignment | No | |
| Scoped references | Preserve verified RaCustName/RaCustSetCode and MemoLineName/ArMemoSetCode pairs; no default reference set | Assignment references | No | resolve_icra_receivables_references |
| Package structure | Preserve FUN_TRX_TYPE_AR_MAPPING.csv, its 29 ordered headers and original ASM_SETUP_CSV_METADATA.xml; XML order remains its own mapping | Every package | No | resolve_icra_package_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICRA_DEFAULTS | step | 40 | apply_default | success->ICRA_DESIGN;failure->ICRA_ISSUES | ICRA_DEPENDENCIES | stop | Apply only evidenced native representations; no silent reference or business default |
