# Payables lookup errors and verification

- **Unsupported at intake.** Reject Payables lookup-type creation, deletion of
  a type or code, and an explicit Payables view other than 200 before signing in
  or looking up the record. Confirm the category first if it is ambiguous.
- **Unverified parent.** Confirm the exact lookup type belongs to Payables and
  was seeded by Oracle before preparing a change.
- **Unresolved identity, audit, baseline, uniqueness or package evidence.**
  Report the exact missing or conflicting evidence and block approval.
- **Existing code missing from the current FSM export.** Block the update and
  explain that the export omitted the exact code and reference set. Direct the
  user to Manage Payables Lookups in the UI if the requested field is editable.
- **Code last updated by Oracle seed data, or last updater unknown.** Block the
  FSM update. Explain the reason and direct the user to Manage Payables Lookups
  for fields editable on that code.
- **Field unsupported for the configuration.** Report the field and its UI rule.
- **Blocked rows in a supplied FSM ZIP.** Report every blocked row and why it
  is blocked. Hold the full ZIP until the user approves specific exclusions.
  Review the revised ZIP and obtain separate approval before importing it.
- **Authentication or authorization failure.** Report the failure and keep
  resource existence unresolved.
- **Row or process failure, or a timeout.** Follow the selected Core workflow's
  diagnostics and reconcile the retained request before considering another
  submission.
- **Successful process with missing or conflicting readback.** Report the process
  result separately from any unverified or partially verified row effects.

For saved-value verification, use an independent authoritative read after
PATCH or import completion. Compare exact identities, requested values and the
unrequested business values the package had to preserve. Record sanitized
details, process/request identifiers, the archive hash, and the safe resume
stage. Keep credentials and server response bodies out of durable reports.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APLKP.GATE | decision | 60 | execution_gate | ready->APLKP.RETURN_VALIDATION;blocked->APLKP.ERROR | APLKP.DESIGN | stop | Return evidence readiness to the selected Core Lookups or Data Loader workflow |
| APLKP.RETURN_VALIDATION | terminal | 65 | terminal | none | APLKP.GATE | stop | Return validation results for approval, execution and verification by the selected workflow |
| APLKP.ERROR | step | 70 | error_handler | disclosed->APLKP.RETURN_ISSUES | none | stop | Disclose the exact rule, evidence, approval or execution failure |
| APLKP.RETURN_ISSUES | terminal | 80 | terminal | none | none | stop | Return blocking issues and the safe resume stage |
