# Design and preservation gates


<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_CE_CP_OPTION::ExtractionDuration, ORA_CE_CP_OPTION::ReportingCurrency, ORA_CE_CP_OPTION::BalanceCode, ORA_CE_CP_OPTION::BalanceDateThreshold, ORA_CE_CP_OPTION::DefaultTransactionCalendar, ORA_CE_CP_OPTION_TIME_DIM::UserPeriodSetName -->
<!-- fscr-update-fields: ORA_CE_CP_OPTION::BalanceCode, ORA_CE_CP_OPTION::BalanceDateThreshold, ORA_CE_CP_OPTION::DefaultTransactionCalendar -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity | Fresh exact-task baseline and exact original singleton target |
| 2 | Intent | Confirm complete requested design; keep omission, explicit clearing and defaults distinct |
| 3 | Candidate | Validate entire immutable package through exact core route; every import uses active Data Loader approval |
| 4 | Persisted verification | Terminal success, zero failed rows/unresolved warnings, fresh exact-task export and requested/preserved-value reconciliation |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any package | Error |  | Wrong task/template/environment/release, stale baseline, hash mismatch, key/audit bypass or unknown outcome | Stop before a candidate/submission; obtain fresh authoritative evidence | No automatic fix |
| Options update | Error |  | Missing or multiple non-PCF singleton, original target mismatch, omitted preservation context | Explicit singleton replacement; include every unchanged business field | Only reviewed normalized design |
| Dimension-only operation | Error |  | No complete preserved options singleton included in candidate | Include options dependency row with unchanged business fields and preserve locks; never rely on header-only preservation | Only task serializer |
| Currency/calendar/extraction/time-period change | Error |  | Cube state does not permit selected change or is unverified | Clarify current state; no automatic Cash Position Data Deletion | No |
| Any new reference | Error |  | Unresolved reference without the applicable active governed application-validation acceptance | Apply all deterministic checks; retain exact gap/warning; no waiver of identity/audit/integrity/authorization | Exact eligible field acceptance only |
| New dimension test | Error |  | No source-backed removal path and no explicit retained-state approval | Block create live test until retained rows are separately approved | No implicit cleanup |
| Bulk or mixed request | Error |  | Multiple singleton creates or conflicting operations; one invalid or unresolved material row | Atomic preflight; dimension associations may be multiple but no product maximum is proven | No partial candidate |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CPO.DESIGN | decision | 50 | design_enforcement | valid->CPO.ERROR_GATE;invalid->CPO.ISSUES;missing->CPO.ISSUES | none | stop | create or update |

Task-specific input and receipt shapes are defined in the owning task SKILL.md, section Offline task-specific design inputs. Preserve alternate-key replacement intent separately from ordinary update values.

## Candidate representation boundary

An ORA_CE_CP_OPTION.csv import candidate has exactly ExtractionDuration, ReportingCurrency, BalanceCode, BalanceDateThreshold, DefaultTransactionCalendar. A populated ORA_CE_CP_OPTION_TIME_DIM.csv candidate has exactly LockFlag,UserPeriodSetName; an empty time member retains all seven original headers. Both populated representations omit all five WHO headers/cells. Full source schemas, original metadata, exact business preservation and normal design/import approvals remain mandatory. Every created association has an immutable derived LockFlag=N requirement checked against both candidate and persisted full export; caller lock edits remain prohibited. Source logical and candidate physical schema fingerprints are separate. A candidate may never serve as a fresh source export. Sources: SRC-FSCORE-CSV-EXPLICIT-NULL-15; SRC-FSCORE-MODEL-EXPLICIT-NULL-15.
