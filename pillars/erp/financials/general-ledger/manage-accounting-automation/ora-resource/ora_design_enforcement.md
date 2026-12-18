# Manage Accounting Automation Design Enforcement

These are the tested additions boundaries. The task graph returns readiness
to the runbook; it does not enable or submit accounting automation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAA.ENFORCE_DESIGN | step | 50 | design_enforcement | compliant->MAA.HANDOFF_GATE;issues->MAA.REPORT_ISSUES | MAA.APPLY_DEFAULTS | stop | Prepared addition values and artifact are ready for policy checks |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Scope and singleton | Confirm new-detail-only scope with exactly one unchanged exported global row |
| 2 | Mode and parent-child consistency | Apply current mode to all new notifications; validate parent and child relationships |
| 3 | Eligibility and duplicate policy | Require all applicable resolver evidence and no conflicting keys |
| 4 | Package preservation | Keep original metadata/schema; include only intended new detail rows |
| 5 | Verification obligations | Bind expected new keys and preserved baseline to the runbook/Data Loader handoff |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any request | Error | | Request updates/deletes existing detail, changes global preference/default recipient/schedule/enabled state, submits automation, or requires nonblank DFF extension | Handle only new notification/user/source-exclusion/ledger-exclusion rows in this skill | No automatic scope expansion |
| Any additions package | Error | resolve_exported_setup_context | Global row count is not exactly one or any global cell differs from baseline | Retain the original singleton. Header-only global imports reported success but created no details in research | No fabricated singleton |
| Role or User notification | Error | resolve_exported_setup_context | Requested recipient mode differs from current global NotificationPreference, or a batch mixes modes | Use the existing configured mode; global mode changes require separate work | No silent switch |
| User notification | Error | | Parent has no eligible child, child has no authored parent, parent role is nonblank, or User ledger scope is missing | Use one parent per category/ledger/source and one child per intended user; all three child references must exactly equal the parent | Only documented derivation from resolved input |
| Role notification | Error | | LedgerName is nonblank, Usernames/child rows are present, or role is missing | Use blank ledger, a canonical eligible role meaning, and no children. Blank maps internally to -1; Any or No Ledger maps to -99 and is a different choice | No invented ledger/sentinel |
| New row or duplicate request | Error | check_addition_keys | Any natural key exists in baseline or repeats in the request | Report conflict before preview. Existing-key imports may update records and are outside additions | No silent update or deduplication |
| Ledger exclusion | Error | resolve_ledger | Resolved object is neither a primary ledger nor a ledger set | Use ledger type S for a set, or type L with LedgerCategoryCode PRIMARY. Completion is an optional UI-selector check, not a mandatory BOSS/CSV dependency | No changes to ledger configuration |
| Source exclusion | Error | | Source is All or another notification-only literal | Exclude only a real resolved journal source | No blanket exclusion default |
| Every prepared ZIP | Error | | Metadata bytes, CSV filenames or ordered headers changed; unused detail CSV omitted; any unrelated existing detail row copied; new audit/DFF cell populated | Keep one retained global row and only new rows in the four detail files; unused detail files remain header-only | Rebuild locally from the same verified export |
| Global recipient preservation | Error | resolve_exported_setup_context | Username cleared to simulate Role-only context, or a blank default-role meaning is being used as a clear operation | Preserve both active and inactive exported default references. Source inner join may hide a null-user singleton, and blank role meaning did not clear a saved role in target testing | No UI Save, database repair or undocumented null marker |
| Execution and verification | Error | | No immutable artifact/expected delta or a success claim based solely on process completion | Runbook owns preview and core.data-loader approval. After import, re-export once and compare intended new keys/children, all baseline rows and every global cell | No blind replay or compensating write |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_exported_setup_context | Every additions package | Singleton cardinality, original global cells, current mode, original schema/metadata | ora_reference_lookups.md |
| check_addition_keys | Every additions package | Duplicate report and intended keys | ora_reference_lookups.md |
| resolve_ledger | Ledger exclusion | Canonical identity, LedgerTypeCode and LedgerCategoryCode | ora_reference_lookups.md |
