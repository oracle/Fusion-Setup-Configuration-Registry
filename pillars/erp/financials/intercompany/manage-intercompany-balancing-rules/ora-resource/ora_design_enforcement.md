# Manage Intercompany Balancing Rules: design enforcement

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every request | Error |  | Any failed input/reference/dependency check; unsupported schema or unresolved native mapping | Report row-specific failures separately; stop the handoff for shared failures | No guessed fix |
| Business eligibility | Error |  | Reject same from/to scope where native validators forbid it; validate ledger-category compatibility, secondary-ledger restrictions and BSV-to-LE assignments. Source/category mode requires native TrxTypeId -2; transaction-type mode uses source/category None and type >= -1 after native resolution. These are internal conditions, not numeric values to put in CSV. | Use source-backed checks and native import validation; retain detailed native errors | Only explicit supported change |
| Create | Error |  | Conflicting same-key payload, duplicate input key or overlapping new interval | Exclude the conflicting row and continue with the accepted rows | Only verified new rows enter the package |
| Approval handoff | Error |  | Package changed after preview, wrong target or missing authoritative Data Loader approval | Use core.data-loader preview/approval for exact prepared bytes; invalidate preview after any change | Re-preview only |
| Verification | Error |  | Unmatched/skipped row, warning, failed process or unverified re-export comparison | Report partial outcome; reconcile before any retry | No automatic repeat import |
| After target references and eligible competing rows resolve | Error |  | validate_accounts, validate_scope and validate_source_mode or prepare_create_rows from ../../scripts/business_rules.py rejects the effective row, or the expected evidence is unresolved | Run the linked preparation checks with verified target identity and dates before handoff. Report any input blocker with its field | No guessed fixes |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICBR.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->ICBR.READINESS_GATE;blocked->ICBR.ERROR | ICBR.CHECK_DEPENDENCIES | stop | Every create request; applicable evidence must pass |
