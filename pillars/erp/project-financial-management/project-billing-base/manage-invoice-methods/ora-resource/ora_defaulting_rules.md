# Invoice method defaults

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.IM.DEFAULTS | step | 110 | apply_default | defaulted->PJB.IM.DESIGN;issues->PJB.IM.ERROR | PJB.IM.DEPENDENCIES | stop | Only documented applicable defaults; retain provenance |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Invoice discriminator | I | Exact invoice task creation | No | |
| Ordinary parent proposal | Active Y, intercompany N, PROCESS_CONFIG_BASED, PROJECT_CONTRACT_LINKAGE | Proposing a new ordinary method; confirm the business choices and supported profile before preparation | No; explicit compatible business choices take precedence | |
| Percentage assignment | EXTENSION_BASED plus the automatically derived Oracle-seeded billing extension: Percent Complete Invoice for Percent Complete, or Percent Spent Invoice for Percent Spent. Resolve current target presence; Active Y, no order or event type, deliberately blank TransactionCode | New Percent Complete or Percent Spent method | Incompatible mode is invalid; do not replace or deactivate the required child | resolve_invoice_billing_extension |
| New assignment | Active Y; assignment semantics follow the explicit parent mode. TransactionCode is deliberately serialized under the assigned-create input contract, not inferred from a default | Supported new child | Only an explicit compatible ordinary choice; configurator must stay active | |
| Rates and ordinary fee | No default rate source or required ordinary fee assignment | Ordinary methods | No | |
| Existing ordinary class setter | Stored assignment type takes precedence over an attempted mode change | Existing ordinary classification is set | Preserve the stored mode and compare final exported state | resolve_invoice_method_state |
| Existing percentage setter | Prior assignments can be removed even for the same classification value | Existing prior percentage class is set | Never use setter replay as a no-op | |
| New native assignment type | EXTENSION_BASED for a present blank new-type value; omitted later type can inherit earlier working value | Native preparation; never rely on this default | Supply explicit supported nonblank type on every parent instead | |
| Existing native type | Stored non-null assignment type takes precedence | Matched existing native parent | Supplied native type is not a qualified mode switch | resolve_invoice_method_state |
| Native configurator extension | Present blank can default corresponding invoice configurator extension; absent element can fail preprocessing | Future native configurator child | Resolve and supply the exact eligible name explicitly | resolve_invoice_billing_extension |
| Translation behavior | Source-following rows can receive source text; independent translations require preservation | Supported translatable operation only | Do not infer universal installed languages or null/clear behavior | resolve_invoice_method_languages |
