# Job Mapping Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and task | Selected project, environment and exact task | MJM.CONTEXT_MISMATCH; hold | Implementation owner resolves the same current target across the request and evidence | Every request | |
| Complete mappings | A nonempty records list; every record contains From Job Set, Intermediate Job Set, To Job Set, From Job, Intermediate Job, To Job | MJM.MISSING_BUSINESS_INPUT naming every missing choice and affected record; malformed or empty lists are MJM.SCOPE_HELD | Reuse known business choices; ask the requester only for genuinely missing values | Each requested create | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Operation and cardinality | Accept create or update with one or more record objects using one operation throughout. Hold other operations, additional attributes, empty lists or non-object records with MJM.SCOPE_HELD; never silently select a subset | Every request | |
| Required business values | Each identity, desired or expected-current value is a nonblank string; null, missing and blank are missing business inputs, not native clearing instructions | Before reference reads | |
| Update shape | Four identity fields (From Job and three sets), plus expected_current and changes; each nested object contains exactly intermediate_job and to_job as nonblank strings; hold additional fields and mixed shapes | Every update | |
| Complete request validation | Collect record-indexed errors for every input; any invalid record holds the whole package before file creation | One or more requested records | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Job lookup is unavailable or incomplete | Dependent identity, eligibility, matching and consistency checks are Not assessed | Report one established read cause with all affected roles; implementation owner repairs the read | resolve_job_mapping_jobs |
| Mapping baseline is unavailable or incomplete | Absence, destination consistency and preservation checks are Not assessed | Complete the exact-task export; do not infer an empty mapping collection | resolve_job_mapping_baseline |
| Jobs and baseline are complete | Evaluate all established independent business blockers once | Run the task-local planning CLI; a validated proposal has NOT_SUBMITTED execution state | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJM.INPUT | step | 10 | validate_input | passed->MJM.FSCM_FRAMEWORK;issues->MJM.ERROR | none | stop | Check the exact selected context, a nonempty create or update request and its complete business values per record; reject the whole malformed request |
