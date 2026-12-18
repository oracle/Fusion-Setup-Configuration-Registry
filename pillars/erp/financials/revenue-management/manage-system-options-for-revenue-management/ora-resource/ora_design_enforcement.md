# Preview and handoff

Show the requested field's previous and proposed values, the target scope and any ledger or source references. Preserve untouched settings. Validate task, release, candidate hash and row counts before invoking the routed Run Book or Data Loader. Require separately verified business intent, field semantics and restoration behavior for clearing, creation, end-dating or a flexfield change. Key or audit-field edits require a different documented operation. Reject ambiguous targets. Re-export after terminal completion and compare all four objects by business identity, including unchanged siblings.

### Design validation

The release 26.10 import service passes each of the four objects to the shared migration reader. Bind an existing application row by VrmSystemOptions, a ledger row by its resolved LedgerId, an application source by ledger and document type, and a Receivables source by ledger and batch-source ID resolved within the reference-data set. Compare every unchanged sibling after import. The service can discard invalid XML rows and still process other rows.

For conversion types the service resolves ExchangeRateTypeTrans and RefExchangeRateTypeTrans into stored codes. Preserve the paired code and display value when they are outside the design. Ledger and clearing-account resolvers use the flexfield structure and segment combination. Both write-off and currency revaluation offset read Segment1 through Segment30 in this release, with different structure inputs. Verify existing accounts in a fresh export before proposing a ledger threshold change. Keep account changes outside the direct field allowlist until their round trip is verified.

The direct update fields include the three ledger threshold amounts, the application processing choice and source-exchange override flag, and the end date on each integration object. Review rollback eligibility for blank original values. The task service delegates row insertion semantics to MigratorHelper.readXML. Its removeChild calls omit invalid XML rows from the import. No task-level persisted delete mechanism is declared.

For a prepared change, bind the proposed operation to the exact-task current export. Use the task adapter's declared normalize entry point with the structured design and baseline. Read its blueprint, preview, requirements and diagnostics before reporting the design as adapter-validated. When the inputs or execution route are unavailable, identify the outstanding check. Compare the prepared archive against the template, baseline and normalized design with the adapter's validate entry point.

Use a baseline with FSM process status `COMPLETED`. Confirm the preview’s `targetIdentity` (the export’s `ProcessEnv` and `ProcessRelease`) against the selected Run Book target before approving the design. Reconciliation checks all three packages against this identity before comparing rows. Re-normalize and approve older designs that lack it.

### Import handoff

Use the active Run Book task and the Data Loader FSM workflow. Follow the Task Hook's returned validation status and ordered rule results. Once the workflow permits preview, invoke `build-data-load-preview` for the final immutable ZIP. Show its environment, TaskCode, affected rows, previous and proposed values, warnings and `finalData.archiveSha256`. The implementor reviews this exact preview before the existing Data Loader approval step.

If a check blocks the handoff before preview, report the outstanding check and the remaining approval requirement together. Before Data Loader can upload or submit the ZIP, the Task Hook must produce its preview and the implementor must explicitly approve that preview for the same archive digest.

After explicit approval, record that preview with `approve-data-load-preview` and verify the same ZIP with `verify-approved-data-load-archive`. Supply the resulting verified envelope to Data Loader. A changed file, digest or target requires a new preview. For outcome verification, obtain a fresh exact-task export after terminal completion and compare it to both the baseline and the approved design across all four objects.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SYSOPT.DESIGN | decision | 40 | design_enforcement | ready->SYSOPT.END;blocked->RETURN_ISSUES | SYSOPT.READY | stop | Before handoff |
