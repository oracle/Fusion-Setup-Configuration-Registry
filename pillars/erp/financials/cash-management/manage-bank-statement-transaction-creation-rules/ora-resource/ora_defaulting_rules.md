# BSTC defaulting rules

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| CE_CASHFLOW_MAPPING_RULE.AccountingFlag | Y | Create only when omitted, the design shows the EO-declared default and the implementor confirms it; explicitly serialize Y rather than rely on omission timing | No |  |
| CE_CASHFLOW_MAPPING_RULE.ActiveFlag | Y | Create only when omitted, the design shows the EO-declared default and the implementor confirms it; explicitly serialize Y rather than rely on omission timing | No |  |

Source: SRC-CODE-EO; explicit serialization is the reviewed authoring decision. Keep requested valid Y/N choices. Updates preserve existing flags when unrequested. No business unit, legal entity, ledger, transaction code, account or search text default is invented. Audit history belongs to Oracle. Blank/clear/default behavior on the deployed target remains subject to controlled qualification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BSTC-DEFAULTS | step | 40 | apply_default | reviewed->BSTC-DESIGN;missing->BSTC-ERROR | BSTC-DEPENDENCIES | stop | Selected BSTC task;apply only rules relevant to the requested operation and fields |

## Release scope

Nonblank TrxnSubtypeCode create/update/clearing is excluded from this skill release by explicit developer scope approval. Preserve unrequested blank values. This is not a claim that Oracle Fusion globally lacks subtype support; do not permit an application-validation override for this excluded field. Source: SRC-BSTC-BLANK-SCOPE-V365 (explicit developer release-scope decision).
