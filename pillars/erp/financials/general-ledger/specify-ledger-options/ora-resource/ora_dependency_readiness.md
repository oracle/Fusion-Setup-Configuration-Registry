# Specify Ledger Options Dependency Readiness

The caller resolves scope and acquires the export at the declared manifest workflow stages. Task rules read those artifacts and use only documented read-only references. Neither role requires a retained-earnings CCID or an account-combination creation receipt.

## Dependency Rules

| Rule ID | Depends On | Mandatory | Applies When | Status | Source | Resolver | Reason | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| slo_target | Existing target ledger | Yes | Always | Lookup | Fusion ledgers and chart LOVs | resolve_target_ledger | Target must exist with exact PRIMARY or SECONDARY identity | Complete ledger creation first; resolve only genuine identity ambiguity | TargetLedgerId, TargetLedgerName, LedgerCategoryCode, ChartOfAccountsId, calendar and currency |
| slo_parent | Owning primary | Conditional | Target is SECONDARY | Verify | Current Manage Secondary Ledgers relationship receipt/export | resolve_secondary_primary_parent | FSM export is scoped by the owning primary, not the secondary | Supply/reuse authoritative parent evidence; do not guess from shared dimensions | ScopePrimaryLedgerId, relationship evidence |
| slo_baseline | Completed populated options export | Yes | Before candidate editing or preview | Verify | Shared task-level export receipt and native ZIP | read_options_export | Existing selected row and dependency closure are the import carrier | Use the exact primary-scoped GL_SPECIFY_LEDGER_OPTIONS export | Members, original metadata, headers, current target rows and fingerprint |
| slo_format | Target COA format | Conditional | A supplied account must be serialized | Verify | Current ledger-creation/COA-format evidence or explicit mapped segments | read_coa_format_evidence | Encode business values without querying account existence or semantics | Resolve format ambiguity only; retain supplied segment text | Delimiter, order, physical slots and source evidence |
| slo_period | Selected first period | Conditional | Initial SL completion, PL readiness or explicit change | Lookup | Target calendar's accounting-period LOV | resolve_first_open_period | Period choice remains a business decision | Supply an exact eligible choice; prior explicit input is sufficient | FirstLedgerPeriodName and period evidence |
| slo_method | Controlled new-ledger method | Conditional | Newly FSCR-created ledger | Verify | Target options rows and creation receipt | read_accounting_method_evidence | Preserve the controlled Standard Accrual policy for both roles | An alternative method needs the named manual handoff | Effective method tuple and handoff receipt |
| slo_language | Assigned-method language | Conditional | New-ledger options row has blank language | Lookup | Enabled English base-language LOV | resolve_method_language | Assigned-method options save cannot retain the create-time blank language | Ask only if the enabled English row is absent or ambiguous | SlaDescriptionLanguage |
| slo_optional_account | Optional account-backed family | Conditional | Explicit optional feature with a supported direct CSV contract; never retained earnings | Lookup | Target COA account-combination LOV | resolve_optional_account | Existing optional-family role checks remain separate | Supply the optional account or use its named manual handoff | Optional-field account and role evidence |
| slo_tax | Legal entity and BSV assignments | Conditional | Automatic tax requested | Verify | Current authoritative assignment artifacts | read_legal_entity_bsv_evidence | Automatic tax requires external setup and remains a manual handoff | Complete owning-task prerequisites; never invent internal IDs | Exact assignment readiness |

## Scoped Export Request Contract

| Request Field | Required Value | Derivation |
|---|---|---|
| TaskCode | GL_SPECIFY_LEDGER_OPTIONS | Exact catalog task |
| SetupTaskCSVExportCriteria.TaskCode | GL_SPECIFY_LEDGER_OPTIONS | Same task |
| SetupTaskCSVExportCriteria.BusinessObjectCode | GL_PRIMARY_LEDGER | Primary scope for either target category |
| SetupTaskCSVExportCriteria.AttributeSet | Set1 | Task scope attribute set |
| SetupTaskCSVExportCriteria.AttributeName | PRIMARY_LEDGER_ID | Primary scope attribute |
| SetupTaskCSVExportCriteria.AttributeValue | ScopePrimaryLedgerId as a string | TargetLedgerId for PRIMARY; authoritative owning-primary ID for SECONDARY |
| SetupTaskCSVExportProcess.TaskCode | GL_SPECIFY_LEDGER_OPTIONS | Same task |

Serialize request properties in the exact order `TaskCode`, `SetupTaskCSVExportCriteria`, then `SetupTaskCSVExportProcess`. The shared exporter owns the external operation. Reject template-only mode or process-before-criteria ordering before submission; neither is the supported scoped-data contract. Validate the returned scope even after a successful export process.

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Current exact evidence already meets the condition | Reuse without changing the value |
| Lookup | Declared live read is needed | Read only through the selected core client |
| Verify | Local evidence must be checked | Local read only; no implicit export/import submission |
| Blocked | Required scope, artifact, format or triggered reference is unavailable | Stop the affected path; no alternate execution route |
| Manual handoff | Requested optional behavior lacks a supported direct CSV contract | Record the named task/section; no automatic UI execution |
| Not required | Conditional feature not requested | No lookup and no baseline question |

For a Subledger-level SL retain the applicable SLA prerequisite evidence from its creation/design flow. Never copy the PL's accounting method or account into an SL merely because it is the parent. Pending handoffs prevent claiming that the whole requested setup is complete; they do not authorize inventing fields.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SLO.DEPENDENCIES | decision | 30 | resolve_dependency | ready->SLO.DEFAULTS;blocked->SLO.ERROR | SLO.REFERENCES | stop | Evaluate role-specific prerequisites and conditional evidence; retained-earnings account existence is not a dependency |
