# Job Mapping Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Selected environment and task | Establish the same selected target/task context across the request and owner reads |
| 2 | Export framework qualification | Require resolve_job_mapping_fscm_framework before the export owner's first request in each acquisition phase |
| 3 | Job references | Resolve all desired and expected-current job/set pairs per record and their current active/effective eligibility |
| 4 | Saved mapping baseline | Acquire the complete current exact-task data export, including verified zero rows before matching or absence decisions |
| 5 | Native package context | For a create or update package, establish original native shape, hashes, release and date context |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| MJM.FSCM_EXPORT_VERSION | Qualified export workflow policy | Yes | Before any delegated export-acquisition phase, including later saved-state verification | Lookup | Selected target current FSCM catalog and declared export owner contract | resolve_job_mapping_fscm_framework | Missing version evidence cannot be treated as a successful or empty export | Implementation owner resolves catalog/access or adapter compatibility; retain business choices | Bound catalog, effective version, intentional owner default policy and actual header evidence |
| MJM.JOB_REFERENCES | Three jobs and sets | Yes | Every requested mapping | Lookup | Selected target current job reference collection | resolve_job_mapping_jobs | Each job must resolve in its corresponding set with verified eligibility | Supply only a genuinely missing business choice; read failures belong to the implementation owner | Three exact job identities, three sets, active status and source-version dates per record |
| MJM.CURRENT_MAPPINGS | Complete saved mappings | Yes | Before matching and preservation checks | Verify | Completed exact-task data export through its owner, including verified zero rows | resolve_job_mapping_baseline | A partial list cannot establish absence or consistency | Implementation owner completes the read; preserve the supplied choices | Every existing key, complete request key index, shared targets, cross-set destinations and original baseline |
| MJM.NATIVE_CONTEXT | Original template and current baseline | Conditional | A new native package will be prepared | Verify | Completed original owner exports and their bindings | resolve_job_mapping_native_context | Required native fields and date context must be established without inventing values | Implementation owner obtains the original context or reports the precise unsupported case | Native fields/types, current original hashes and verified date context |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready | Required current references and context are established | Continue the selected task checks; runtime approval belongs to Data Loader |
| Not assessed | An upstream read or evidence contract failed | Continue only independent checks and report the shared cause |
| Missing business choice | One of the six required values is genuinely unknown | Ask only for that business choice |
| Blocked | Missing, ambiguous, inactive, mismatched or unverifiable prerequisite | No native package or mapping submission; do not create job or set prerequisites here |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJM.DEPENDENCIES | step | 30 | resolve_dependency | ready->MJM.DEFAULTS;issues->MJM.ERROR | MJM.JOBS | stop | Evaluate current reference and complete mapping prerequisites; retain unresolved owner actions without attempting prerequisite configuration |
