# System options input validation

Identify the setting and its scope before preparing a change. For application processing, match exactly one exported VrmSystemOptions value. Resolve a ledger option by LedgerName, an application source by LedgerName and DocumentTypeCode, and a Receivables source by LedgerName, SetCode and Name. Require a fresh matching row for an update. Return a no-op if the requested value is already present. Reject conflicting instructions for the same row and preflight the entire batch before handoff.

For InvalidLineHandlingCode, distinguish suspending contract identification until every line is valid from identifying a contract using only valid lines. Resolve the requested business choice to a release-qualified code before candidate creation. For a Receivables transaction source, capture both extraction start date and optional end date. If Save reports VRM-3765409, check the ledger periods and record both dates. Qualify bounded and open-ended rows separately. A rejection for a bounded range does not establish that the same start date will be rejected with an empty end date. Check account combinations against the selected ledger's chart of accounts. A start date for a source whose revenue basis has already been extracted is locked. Verify eligibility before changing a date and check the end date against the start date.

For Receivables start dates, resolve the exact ledger, calendar and non-adjustment period. Check Revenue Management period status as well as Receivables status. An open Receivables period alone did not predict acceptance. VRM-3765409 occurred even with a blank end date. After a rejected save, discard the draft and reopen to confirm persistence. On an eligible saved row, a date update and its reversal each raised the confirmation VRM-3765334. Verify each saved value on reopen. Compare the final export with the baseline using all four members and the full Receivables key (LedgerName, SetCode, Name).

For a Receivables end date, require a valid calendar date on or after the effective start date. Equal dates persisted on the tested row. After reopening that bounded row, both dates appeared as display text. Inspect the current controls and exported state before proposing further changes; a display-only date establishes UI behavior only.

For alternate-key cleanup, verify absence of the full temporary key and equality of the four CSVs against the pre-fixture baseline. The qualified cleanup preserved all 28 rows, including the original bounded Chargeback row. To test the extraction lock, select an existing Receivables row with positive extraction evidence in ORA_VRM_NEW_AR_SOURCE and inspect Extraction Start Date on that exact key. The bounded Chargeback row displayed its dates as text with ExtractFlag N. Record the lock case as unverified when the export contains no extracted Receivables row.

For an eligible Source Document Types row, the UI can display VRM-3765334 on Save and Close when changing Extraction Start Date in either direction. Record the warning and confirm only the approved change. Reopen and query the exact ledger and document type. Compare a fresh successful export against the immediate baseline across the application-source, Receivables-source, ledger-option and system-option CSVs. Match full business keys, preserve row membership and compare every column. Require exactly the approved StartDate business change and report each audit-field difference separately. Apply the same checks to rollback against the verified forward export. This UI qualification leaves the FSM field allowlist unchanged.

When the exported InvalidLineHandlingCode is blank, disclose that selecting a nonblank choice can remove the blank option from the UI. Cancel can discard an unsaved draft. Restoring a persisted blank requires separate evidence for the intended execution route. For a live test that requires restoration, use a baseline with a verified reverse change or stop before saving. Record the original value and cleanup decision in the approval preview.

<!-- fscr-supported-operations: update -->

For Revenue Accounting and Thresholds, compare the exact primary ledger name with the current ledger-option rows before proposing creation. An existing row blocks creation with VRM-3765368. The ledger lookup can return both an exact name and similarly named ledgers. Verify the exact ledger before resolving account combinations. Check the current row again before an update or deletion.

For Currency Conversion, resolve the requested conversion rate type to a configured lookup value. Text remaining in the field after tabbing out is insufficient evidence of a match. For a document source, resolve its ledger first, then its document type and clearing account for that ledger. For Processing Options, Currency Conversion and Reference Currency, change the existing application-wide settings. These sections share one exported system-options row.
<!-- fscr-update-fields: ORA_VRM_LEDGER_OPTION::ReviewThresholdAmt, ORA_VRM_LEDGER_OPTION::TrxPriceExempThresholdAmt, ORA_VRM_LEDGER_OPTION::DiscountExempThresholdAmt, ORA_VRM_NEW_SYSTEM_OPTION::InvalidLineHandlingCode, ORA_VRM_NEW_SYSTEM_OPTION::DisableSourceExchangeFlag, ORA_VRM_NEW_AR_SOURCE::EndDate, ORA_VRM_NEW_APP_SOURCE::EndDate -->

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SYSOPT.INPUT | decision | 10 | validate_input | valid->SYSOPT.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every request |
