# Encumbrance Type Dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task availability and routed target | Canonical workflow confirms exact effective catalog task, offering, functional area and execution flags before using this skill |
| 2 | Existing identity and languages | Complete current lookups and lookup-dependent defaults before resolving parent links and update identity |
| 3 | Parent before child | Include each referenced parent in the same native archive; a persisted target parent alone is insufficient for the child CSV join |
| 4 | Optional deployed DFF contract | Satisfy the input resource's owner-metadata gate before any populated flexfield value is previewed |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| ENC_EXISTING | Existing type identity | Conditional | Update or create conflict checks | Lookup | Current encumbrance-type lookup | find_encumbrance_types | Updates require one consistent current name/code identity; creates require absence | Resolve conflicts before payload preparation | Existing identity and completeness |
| ENC_LANGUAGES | Installed application languages | Conditional | Translation or language resolution requested | Lookup | Current installed-language lookup | resolve_installed_languages | CSV language codes and source-language default must be eligible | Supply an eligible application language code or route language activation separately | Eligible language identities and locale context |
| ENC_PARENT | Same-package base row | Yes | Every translation row | Satisfied | Validated input parent rows, cross-checked with resolved update/create intent | | Native child processing joins through its parent CSV row | Add the exact base row to this archive; do not submit a child-only archive | Exact parent link and expected child inventory |
| ENC_ACCOUNTING | Account, ledger, business unit, currency or calendar | No | This task's base/translation setup only | Not Applicable | Native schema contains none of these references | | Type definitions do not require invented accounting combinations | Route accounting setup separately if requested | No additional reference fields |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact required identity or same-package parent is resolved | Declared reads only; no dependency creation implied |
| Missing | Required update target, parent or eligible language is absent | Stop before preview; no automatic creation of unrelated setup |
| Ambiguous | More than one candidate, conflicting name/code or missing language context | Stop and resolve identity |
| Unverified | Read failed, pagination incomplete or metadata unavailable | Stop the affected operation; retain failure evidence |
| Not Applicable | No translation, DFF or external accounting reference is required | Skip only the inapplicable dependency |

The same-package parent requirement is observed native behavior: orphan child
rows can be skipped with warnings even when the outer Data Loader result says
Succeeded. It is an import relationship, not evidence that a new parent already
exists in Fusion. No dependent setup is auto-created by this skill.

[Published Budgetary Control and Encumbrance Accounting guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/faups/overview-of-budgetary-control-and-encumbrance-accounting.html)
describes the broader accounting features; it does not add ledger or account
fields to this task's native type schema.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENC.DEPENDENCIES | step | 50 | resolve_dependency | passed->ENC.PREPARED;failed->ENC.DIAGNOSE | ENC.RESOLVED_DEFAULTS | stop | Resolve applicable dependency rows without creating related setup |
