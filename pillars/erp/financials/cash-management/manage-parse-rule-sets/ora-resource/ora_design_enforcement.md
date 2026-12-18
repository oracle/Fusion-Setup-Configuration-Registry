# Manage Parse Rule Sets Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: CE_BANK_STMT_PARSE_RULE::ActiveFlag, CE_BANK_STMT_PARSE_RULE::ORA_CE_BANK_STMT_PARSE_RULE_SET.ParsingRuleSetName, CE_BANK_STMT_PARSE_RULE::OverwriteFlag, CE_BANK_STMT_PARSE_RULE::ParseRule, CE_BANK_STMT_PARSE_RULE::SequenceNum, CE_BANK_STMT_PARSE_RULE::SourceField, CE_BANK_STMT_PARSE_RULE::TargetField, CE_BANK_STMT_PARSE_RULE::TrxCode, ORA_CE_BANK_STMT_PARSE_RULE_SET::ActiveFlag, ORA_CE_BANK_STMT_PARSE_RULE_SET::Description, ORA_CE_BANK_STMT_PARSE_RULE_SET::ParsingRuleSetName -->
<!-- fscr-update-fields: CE_BANK_STMT_PARSE_RULE::ActiveFlag, CE_BANK_STMT_PARSE_RULE::OverwriteFlag, CE_BANK_STMT_PARSE_RULE::SequenceNum, ORA_CE_BANK_STMT_PARSE_RULE_SET::ActiveFlag, ORA_CE_BANK_STMT_PARSE_RULE_SET::Description -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Normalize | Resolve every material business decision without constructing a candidate |
| 2 | Preflight | Validate the whole request and complete parent/child post-image |
| 3 | Preview | Review all normalized changes and preserved scope |
| 4 | Loader handoff | Use current Run Book and core.data-loader gates |
| 5 | Verify | Fresh export after every successful mutation and cleanup; reconcile every requested value and unrelated row |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any operation | Error |  | Material input, exact identity, environment or scope unresolved | Ask bounded clarification and continue after the answer; no candidate before resolution | No invented value |
| Create or update | Error | resolve_existing_identity | Duplicate create, missing update target or conflicting operations | Require atomic whole-request preflight; import itself permits partial failure | Clarify only |
| New set | Error |  | No child rule remains in the proposed post-image | Collect at least one complete child rule | Clarify only |
| In-place key change | Conditional |  | Parent name or child identity tuple changes without qualified original-to-new identity semantics | Keep the affected capability evidence-unresolved; no replacement create or key override | No |
| Blank transaction code | Conditional |  | Null-code import/export visibility is unqualified | Keep the affected path unqualified; require matching-release evidence before mutation | No |
| Business status change | Error |  | Requested lifecycle cannot be expressed as an evidenced ActiveFlag change | End dates and physical delete have no qualified package route | Clarify intended operation |
| Live handoff | Error |  | Run Book, effective access, target release, candidate hash or loader approval missing or stale | Use core.data-loader; never issue a direct import from this skill | No |

Unrequested values and unrelated baseline rows must remain unchanged, except service-owned audit changes. Candidate packages retain exact members, headers, metadata node paths and explicit trailing blanks; each parsed row must match its header width. Parent and child have independent create/update field contracts above. Bulk and mixed operations do not weaken any row-level gate. No supported maximum volume is established.

## Task Nodes

Apply the 26.10 SourceField/TargetField lookup domains to every requested operation before any candidate is emitted. Reject an unavailable code or label even when the underlying statement-line column exists; one invalid choice stops the complete bulk/mixed candidate. Do not create lookup seeds, reinterpret a source code as a target code, or substitute a different field. This release boundary also applies to developer-supplied packages and Data Loader handoff validation. See references/parse-field-release-compatibility.md.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PRS.DESIGN | decision | 40 | design_enforcement | ready->PRS.GATE;missing->RETURN_ISSUES;invalid->RETURN_ISSUES | PRS.DEFAULTS | stop | After dependency/default processing |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_existing_identity | Create duplicate check or update | Complete unchanged target identity and fresh baseline | ora_reference_lookups.md |
