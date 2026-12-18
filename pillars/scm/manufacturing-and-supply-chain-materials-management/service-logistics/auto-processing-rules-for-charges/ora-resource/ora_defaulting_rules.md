# Auto Processing Rules for Charges: Defaulting Rules

Prepare new parent and children without surrogate IDs or ObjectVersionNumber. The current descriptor separately advertises default expressions on surrogate IDs. Preserve user input and server ownership; do not invent identifiers or audit/version fields.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| RuleId and RuleDetailId | Omit on create; server generates identifiers. Loader child relationships use captured parent user keys | New parent and children | No | |
| ObjectVersionNumber and audit fields | Omit from new business source | New parent and children | No | |
| EnabledFlag | No business default; require explicit Boolean intent and use the shared core conversion defined in input validation | Parent create | No | |
| RuleDescription | Omit when unspecified; do not manufacture a description | Parent create | No | |
| Existing Customer update | Preserve verified parent/child IDs, current version and omitted business fields; change only the explicitly selected Customer RuleValue | Targeted Customer update | No | find_charges_rule_customer_qualifier |
| Existing-parent additions | Preserve all existing rows; omit parent data rows and new child IDs, versions and audit fields; supply only verified parent RuleId, POST and requested new child business fields | Child additions | No | find_charges_rule_children |
| Bounds | Preserve the supplied native minimum and maximum text; omit an unspecified endpoint | Condition create | No | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APRC.DEFAULTS | decision | 40 | apply_default | preserved->APRC.DESIGN;blocked->APRC.ERROR | APRC.DEPENDENCIES | stop | Preserve server-owned create fields and supplied business values without invented defaults |
