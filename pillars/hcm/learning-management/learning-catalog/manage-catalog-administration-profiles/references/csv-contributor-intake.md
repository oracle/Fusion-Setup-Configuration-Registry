# CSV intake for individual contributors

Execution uses [current session route](../../references/session-import.md). Stage only private transient native input; core owns in-memory packaging and the same-process exact preview/approval. Saved file-based previews cannot authorize execution.

Use this route only when the user selects CSV as intake for additive individual
contributors. It creates ORA_PERSON criteria through the existing shared contributor
loader; it does not attach a file as a native contributor source, replace a roster,
remove contributors, grant roles or keep a CSV synchronized.

## Input

An owner-only UTF-8 CSV (BOM accepted) outside the repository/project, beneath an
owner-only private directory. Exactly one case-sensitive header, `personNumber`:

```csv
personNumber
000123
000456
```

Keep person numbers as text when exporting from spreadsheets. Leading zeros and
case are preserved; surrounding whitespace is invalid. Maximum 1 MiB, 10,000 input
rows and 20 unique person numbers (the existing local loader bound). Exact repeats
are deduplicated. Empty files, invalid rows, additional columns and excess unique
people block the whole preparation; do not silently drop rows or split batches.
For an explicit request of 21..50 unique person numbers, use the separate
[capacity planning route](capacity-planning.md) before any per-load preparation.

The local parser can validate an `email` column, but this execution route has no
qualified email resolver. Explain that gap and request a person-number file;
never infer a person number from email or substitute name searches. Mixed columns
are unsupported. Native file-source requests retain their existing qualification
requirements and must not silently become individual additions.

## Preparation and approval

1. Resolve one existing active, non-default CAP and the selected project/target.
   For a new CAP, first create and verify it through the existing two-stage flow.
2. Apply the [security prerequisite report](security-prerequisites.md), including
   CAP management, existing CAP scope, person-selection and loader assessments.
3. Parse the private CSV with `cap_contributors.parse_csv` and review its
   person-number selectors. Resolve every person through the existing PublicPerson
   workflow. Missing or ambiguous identities block the group; never submit a subset.
4. Build the exact private request with the resolved people, qualify the current
   child schema and stage only additive child fields through `catalog_intake_source`.
   Deduplicate canonical identities and disclose existing criteria as no-ops.
5. Start the Catalog/Core session. At `awaiting_task_rules`, call
   `cap_contributor_session.evaluate(event, request=..., project_root=...,
   privileges=..., schema=..., config=..., run_id=...)`. This is a Python API,
   not the retired loader CLI. Compare captured rows, evaluate current evidence,
   then send rule results and request the Core preview.
6. Present the exact session preview and obtain its shared approval. Send the
   approved preview ID to the same process. Changed rosters need fresh validation;
   do not reuse saved approvals or repeat an uncertain load. Keep raw CSV and
   identities private and discard staged input after Core captures it.
7. Report initiation separately from confirmed criteria/member presence, processing
   and effective access. Apply automatic Learning load monitoring every 30 seconds
   after the submission helper returns; no permission grants or inferred access.

CLI failures retain the existing sanitized preparation error; detailed local
syntax diagnosis can use `cap_contributors.parse_csv` and its count-only `summarize`
projection. Never print the raw file or person payload in diagnostics.

This route reuses the existing shared transport, schema, preflight and approval
services. Offline tests qualify the adapter, not target acceptance of a live load.
