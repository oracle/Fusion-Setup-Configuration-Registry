# Virtual Card Program Design Enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_IBY_FINANCING_PROGRAM::EndDate, ORA_IBY_FINANCING_PROGRAM::ExtCompanyId, ORA_IBY_FINANCING_PROGRAM::SeededFlag, ORA_IBY_FINANCING_PROGRAM::StartDate, ORA_IBY_FINANCING_PROGRAM::VcardIssuerTypeCode, ORA_IBY_FINANCING_PROGRAM::VcardProgramCode, ORA_IBY_FINANCING_PROGRAM::VcardProgramDesc, ORA_IBY_FINANCING_PROGRAM::VcardProgramName, ORA_IBY_FINANCING_PROGRAM::VcardTypeCode, ORA_IBY_FINANCING_PROGRAM::BankName, ORA_IBY_FINANCING_PROGRAM::BepName, ORA_IBY_FINANCING_PROGRAM::Key1, ORA_IBY_FINANCING_PROGRAM::Ownertype, ORA_IBY_FINANCING_PROGRAM::HomeCountry, ORA_IBY_FINANCING_PROGRAM_USAGE::EndDate, ORA_IBY_FINANCING_PROGRAM_USAGE::PurposeCode, ORA_IBY_FINANCING_PROGRAM_USAGE::StartDate, ORA_IBY_FINANCING_PROGRAM_USAGE::PaymentInstrumentAlias, ORA_IBY_FINANCING_PROGRAM_USAGE::ORA_IBY_FINANCING_PROGRAM.VcardProgramCode -->
<!-- fscr-update-fields: ORA_IBY_FINANCING_PROGRAM::EndDate, ORA_IBY_FINANCING_PROGRAM::ExtCompanyId, ORA_IBY_FINANCING_PROGRAM::SeededFlag, ORA_IBY_FINANCING_PROGRAM::StartDate, ORA_IBY_FINANCING_PROGRAM::VcardIssuerTypeCode, ORA_IBY_FINANCING_PROGRAM::VcardProgramDesc, ORA_IBY_FINANCING_PROGRAM::VcardProgramName, ORA_IBY_FINANCING_PROGRAM::VcardTypeCode, ORA_IBY_FINANCING_PROGRAM_USAGE::EndDate, ORA_IBY_FINANCING_PROGRAM_USAGE::StartDate -->

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Task and ownership boundary | Validate only this selected program and its own assignments. |
| 2 | Candidate integrity | Preserve exact package headers, parent relationship, metadata and unrelated data. |
| 3 | Completion boundary | Agree the mandatory post-import UI completion; never present CSV success as operational readiness. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| All requests | Error |  | Request edits prerequisites or independent CE/DD setup | Route other setup through its owning task; do not create it here | No |
| Usage rows | Error |  | Blank alias, duplicate key, conflicting instrument owner, or requested reparent | Require explicit per-row alias and verified ownership; preserve identity | No |
| Update | Error |  | Physical delete, unqualified explicit clear, or unapproved unresolved-field behavior | Explain supported update/end-date and governed unresolved-field boundary | No |
| Candidate package | Error |  | Headers/order/metadata drift, short or extra CSV fields, unsafe ZIP paths, unrelated changes | Rebuild from exact same-task template and fresh baseline; preserve explicit trailing empty fields | No |
| Every import | Error |  | Manual completion omitted or reported as already complete | Report Imported—manual completion required; implementor must open each affected program and click Save and Close, resolve validation/provider errors, and provide completion evidence | No |
| Completion evidence | Error |  | Financing/template/provider state assumed from import status alone | Verify applicable state using supported evidence; legacy VC ID and CE ID need not be identical | No |

## Completion Semantics

Save and Close is a manual post-import step for every created or updated program, including end-date changes. It can conditionally invoke provider transmissions. Do not automate it or invoke provider services from task rules. Record the exact affected program and successful completion evidence; an incomplete/error state remains incomplete. No historical maintenance job or direct CE write substitutes for this step. The task graph validates import preparation; its successful terminal means ready for the governed Data Loader handoff, not operationally complete.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| VC.DESIGN | step | 50 | design_enforcement | pass->VC.GATE;fail->VC.ISSUES | VC.DEFAULTS | stop | For this task |

## Evidence

| Source ID | Source | Location |
|---|---|---|
| SRC-VC-IMPORT-DESIGN | Export Import of Virtual Card Program Setup Screens | Reviewed design evidence retained in developer source register |
| SRC-UI-BEAN | VirtualCardProgramBean.java | fin/components/payables/iby/sharedSetup/paymentSystems/ui/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/ui/bean/VirtualCardProgramBean.java |
| SRC-VC-CONVERGENCE | Maintenance Stream Job for Syncing Virtual Card and Financing Program Tables | Reviewed design evidence retained in developer source register |
| SRC-FSM-AMIMPL | VirtualCardProgramServiceAMImpl.java | fin/components/payables/iby/sharedSetup/paymentSystems/publicModel/src/oracle/apps/financials/payments/sharedSetup/paymentSystems/virtualCardProgramService/applicationModule/VirtualCardProgramServiceAMImpl.java |
