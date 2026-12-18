# Transaction Calendar Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Native contract | Establish complete target template and CSV mapping before import |
| 2 | Intent and current state | Resolve exact identity and explicit change set; preserve unrequested data |
| 3 | Verification design | Prepare expected parent/date comparisons and reconciliation before submission |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Error | resolve_transaction_calendar_snapshot | Current-name collision, an actual native uniqueness conflict, or inconclusive current-name evidence | Compare all current names case-insensitively; do not rely on a zero case-sensitive BOSS filter. Choose a new name or explicitly request update. GL-780059 was observed for exact/case-variant duplicates; historical former-name restrictions were not independently qualified and must not be invented | No automatic rename or overwrite |
| Explicit empty workweek | Error |  | An empty selection is silently replaced or explicit flags are omitted | Clarify an ambiguous empty selection. A confirmed all-days-off FSM request uses seven explicit N values; do not substitute the omitted-workweek default | No silent substitution |
| Date override | Error | resolve_transaction_calendar_snapshot | Requested date is outside verified generated coverage, target absent/ambiguous, or date/weekday identity inconsistent | Establish coverage and exact date; do not use date-search filters as creation parameters | No automatic accounting-calendar extension |
| Update | Error | resolve_transaction_calendar_snapshot | Missing exact identity, incomplete pre-import preservation baseline or unsupported operation | Retain the current parent values and unrequested dates in the approved change plan. Same-name description/date changes were qualified. Confirm after reviewing native logs: success with all intended rows processed and no errors is sufficient. Additional readback is only requested or issue-driven; do not claim preservation of unrepresented DFF/history | Only explicit changes after validation |
| Rename, delete or weekly-default change on an existing calendar | Error |  | No qualified task-specific FSM contract | Keep these operations blocked until source and native testing establish identity and historical-date behavior. Do not imply that a workweek change regenerates saved dates | No |
| Parent-only versus date rows | Error |  | A definition-only or sparse source is presented as a complete calendar, or intended coverage is unknown | Validate every intended date in the source before import. A parent-only control processed successfully but had no dates; all intended initialization dates must be supplied with the parent or separately. Exceptions-only updates require an established baseline. Confirm successful native completion after reading error-free logs; use APIs for an additional readback only when requested or needed | Only qualified shapes after normal gates |
| Native import result | Error |  | Initiation only, native processing incomplete, import logs not reviewed, reported errors or unaccounted intended rows | Read the native ProcessLogs/error details first. Terminal Data Loader/FSM success with all intended rows processed and no errors is valid confirmation; no separate BOSS readback is mandatory. Use supported API/export reads only for requested readback or unresolved/failed/partial outcomes. Never verify through UI | Reconcile errors before retry |
| Any package | Error |  | Template metadata changed, unknown serialized fields, stale evidence, extra parent rows or leaked source identifiers | Rebuild a working copy from a validated pristine template and current evidence; retain original metadata bytes | Through fresh validation/approval only |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_transaction_calendar_snapshot | Pre-import duplicate/current-state and preservation baseline; requested or issue-driven additional readback | Current parent and required linked date scope | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TC.DESIGN | step | 50 | design_enforcement | success->TC.GATE;failure->TC.RETURN_ISSUES | TC.DEFAULTS | stop | Validate only policies applicable to the proposed operation |

## Evidence

Native imports accepted all 128 explicit weekday definitions, required explicit
weekday/security flags, and supported the tested text boundaries. Qualified
BOSS reads established current-name paging, case-sensitive exact-name filters,
calendar/date linkage and typed values. Native same-name description/date
updates were exercised. A definition-only control had no dates after native
success; explicit bounded date initialization then matched every intended date
through BOSS. Sparse sources cannot establish complete intended coverage.
These findings do not qualify every date, rename/delete, DFF or history case.
