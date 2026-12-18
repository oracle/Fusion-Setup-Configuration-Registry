# Target readiness and FSM package

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| arlookup_parent | Existing Receivables Generic Lookup parent | Yes | Each proposed code | Verify | Current authorized target evidence | resolve_receivables_parent | The parent controls view identity and insertion permission | Resolve the exact type and current configuration | LookupType, ViewApplicationId and policy |
| arlookup_set | Eligible reference data set | Yes | Each proposed code | Verify | Target set list and view configuration | resolve_receivables_reference_set | The code key includes the set | Select an eligible exact set | SetCode and SetId |
| arlookup_package | Target template, scope and comparison | Yes | Each candidate | Verify | Target template, duplicate evidence and comparison receipt | | The FSM importer can update a matching row | Complete the exact-candidate comparison before preview | Task, archive digest and result |

## FSM package

The task uses the Financials Generic Lookup migration service. The catalog and
current target must agree on task code and CSV support. The exact target export
template supplies control XML, four CSV headers, the CSV field order, two
migration batches and export-local node sequence values. Preserve them as
issued. Use `LookupTypeGeneric1` for the type and its translation and
`LookupGeneric1` for the code and its translation. Require all four members
and keep the type and both translation CSVs header-only for code creation.
These batch roots are independent. The selected parent already exists and its
retained values do not need to be replayed.

Fill `FUN_APP_GENERIC_LOOKUP.csv` with the exact type, code, view and SetCode
plus Meaning, EnabledFlag and supplied optional fields. Format supplied dates
as YYYY/MM/DD. Write ModuleKey AR and ModuleType APPLICATION, the task's
migration context, and ChangeSinceLastRefresh N, the EO default. Fusion resolves
the module and set IDs. Blank audit, transient and unused flexfield values.
Use the user's approved source language for Meaning and Description. The
target owns any automatically generated translation rows. Preserve the template
members, headings and metadata when preparing the package.
[Oracle CSV package format](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)

Run the [offline builder](../scripts/build_lookup_package.py) with
`--project-root <initialized-project>`, the target template under `exports/`,
the normalized JSON under `artifacts/` or `blueprints/`, and a new ZIP under
`artifacts/`. Pass a nonempty array, one object per code, with
`lookup_type`, `view_application_id` as an integer, `set_code`, `lookup_code`
and `meaning`. Optional fields are `enabled` as a boolean,
`display_sequence` as an integer, `start_date` and `end_date` in YYYY-MM-DD,
`description` and `tag`. An explicit null is permitted for the optional
sequence, dates, description and tag. The builder prepares a local archive
after business facts have been qualified by the workflow.

The [Receivables candidate ZIP helper](../scripts/receivables_candidate_zip.py)
also serves Standard Messages and Standard Memo Lines. It delegates project
and destination preflight to Artifact Registry Manager, holds the output
directory open during preparation, and rechecks it before publishing a new ZIP.

## Target comparison

On the selected target, use **Manage Receivables Lookups > Actions > Compare
Setup Data > Create New**. Use the exact candidate ZIP as **Configuration 1**
and **Data in this environment** as **Configuration 2**. Require successful
processing with zero failed objects, each proposed composite code identity
only in Configuration 1 and exact expected values. Require zero source-only
rows in the other objects and zero matching or mismatched candidate rows.
Use comparison detail to establish all key components. Where XML shows only a
row identifier or an incomplete key, reconcile against the reviewed source
rows and target data. A match, missing value, unexpected row or unclear
identity blocks the preview. Target-only rows are outside the create request.
[Oracle FSM task comparison](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/compare-task-setup-data.html)
[Oracle comparison results](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/setup-data-comparison-results.html)

Retain the target, task, actor, named process and timestamp, process ID where
available, candidate digest, results and per-key evidence. Because FSM can
update matching rows, require existing target change controls to protect both
code and meaning uniqueness from comparison start through terminal import.
When a target control lapses before submission, regain it and refresh the
comparison and preview. A preview waiver cannot establish create-only scope.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARLOOK.PACKAGE | decision | 80 | resolve_dependency | ready->ARLOOK.GATE;blocked->ARLOOK.ERROR | ARLOOK.DESIGN | stop | Require exact target template, reviewed code-only candidate, completed comparison and active target control |
