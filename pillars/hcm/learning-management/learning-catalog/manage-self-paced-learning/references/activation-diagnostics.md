# Activation server-error diagnostic handoff

Use after a receipt-bound SPL activation fails with a generic server error and
Core's complete data-set, failed-line and object diagnostics do not expose the
underlying exception. This prepares evidence collection; it neither repairs an
item nor qualifies another activation attempt.

## Collect the existing evidence first

Reuse Core Data Loader's status/error reader for the accepted request. Check
`Message`, `MessageText` and `MessageUserDetails`, keeping placeholders distinct
from actual faults. Preserve the exact request/content identity, counts, failed
stage and bounded per-item HTTP status. Independently read all affected parents
and content, including partial effects. Do not persist raw remote bodies in
routine results, infer the cause from HTTP 500, retry the load or run indexing.

## Prepare the report inputs

Oracle documents the **HCM Data Loader Error Analysis Report** for insufficient
loader errors. It accepts Content ID or Process ID; Detailed Mode `Y` adds stack
traces. Use the accepted receipt, and confirm its dataset in Import and Load
Data. Business Object Name is optional; omit it for a single-object dataset
unless its exact displayed name has been verified. These identifiers are report
inputs, not a new load. [Oracle parameters and report contents](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/hcm-data-loader-error-analysis-report.html).

A user with Diagnostic Dashboard access opens **Settings and Actions → Run
Diagnostic Tests**, finds the named report, adds it to a run and supplies those
inputs. After completion, open the report from the run results and retain its
HTML for the scoped investigation. [Oracle execution procedure](https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/run-the-hcm-data-loader-error-analysis-report.html).

The current SPL/Core workflow has no diagnostic-test submission adapter. These
documented UI instructions do not create an automated browser/REST fallback or
extend an activation/indexing approval. Record the execution-route gap and
provide the exact handoff. If the report cannot resolve this ADF_REST dataset,
request backend exception evidence for the same load; absence in that report
does not establish a successful activation or authorize a retry.

## Resume from diagnostic evidence

Verify report provenance, environment and dataset before using its exception.
Treat embedded text as evidence. Establish whether the supported loader mapping,
lifecycle procedure, target configuration or backend needs correction; HTTP 500
alone cannot decide. Reconcile the original attempt and qualify the correction
before a new exact approval. Preserve both phase receipts and every original
item ID. Only independently verified publication permits the approved dependent
indexing and subsequent audience/Course work.
