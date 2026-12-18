# Corporate card submission policy defaults

| Business Value | Default | When to Use | Can User Override? | Why This Default Is Safe |
| --- | --- | --- | --- | --- |
| Age limit days | None | Yes | Yes | The implementor specifies the policy threshold |
| SettingCode | CC_TRX_AGE_LIMIT | Every emitted data row | No | Restricts the shared business object to the selected task |
| Global identity | Blank BuName | Global entry sheet | No | Blank BuName identifies the global setting |
| Existing inheritance | Preserve absence of an override | Specific unit with inherit selected and no current override | Yes | Preserves the existing relationship without writing a null override |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CCSP_DEFAULT | step | 4 | apply_default | success->CCSP_DESIGN | CCSP_LOOKUP | stop | Derive policy scope and fixed setting identity without defaulting business intent |
