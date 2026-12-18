# Manage Burden Cost Bases Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target native artifacts | Resolve artifact identities and baseline availability before row matching |
| 2 | Type | Resolve a usable native Cost Base Type before composite-key comparison |
| 3 | Baseline | Resolve each requested identity before merge or create defaulting |
| 4 | Readiness evidence | Check the completed resolver results before design/preview; do not repeat live calls |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| native_artifacts | Task template and data-export outcome | Yes | Every candidate package | Verify | Downloaded target-task FSM artifacts and owning export outcome | inspect_cost_base_fsm_artifacts | Correct scope and native format | Obtain valid template and attempt data export | Native metadata/schema and available baseline or recorded fallback |
| type_parent | Existing type lookup | Yes | Every candidate package | Lookup | Apps Common standard lookup | resolve_cost_base_type_parent | Fixed lookup parent must exist | Correct target/access; do not create parent | Parent identity |
| active_type | Uniquely resolved, date-eligible Cost Base Type | Yes | Every requested identity including new environment | Lookup | Apps Common lookup-code result | resolve_active_cost_base_type | Native code with verified effectiveness or explicitly deferred bounded effectiveness; retain EnabledFlag without rejecting N alone | Select/configure type through its owning setup if invalid; carry deferred effectiveness to normal preview/native validation | Native code, enabled flag, complete-read evidence, date_check and any effectiveness_deferred warning |
| baseline_identity | Verified identity and intent-compatible operation | Yes | Every requested identity | Verify | Current FSM CSV plus create/update/reconcile intent; fallback only for reconcile | find_cost_base_in_fsm_baseline | Prevent duplicate explicit create and accidental creation from an absent update | Correct duplicate/missing identity; unknown baseline blocks explicit create/update | Exact match count, retained intent and permitted decision or specific rejection |
| create_start | Supplied date or confirmed-business-timezone default | Conditional | New row with omitted start | Verify | Confirmed workflow business IANA timezone and one shared aware capture | resolve_cost_base_create_start | FSCR business-date policy does not establish UI parity | Request missing timezone context or an explicit date | Frozen date, timezone, captured instant and supplied/defaulted provenance |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable resolvers passed with retained intent, required new-start evidence, reconcile-only fallback and effectiveness_deferred when applicable | Continue with all warnings; no write authorization or claim of verified effectiveness for deferred types |
| Blocked | Template, target, type, intent-compatible identity state or required new-start evidence missing/invalid | Hold the requested batch; no duplicate create, implicit update-to-create, inferred default or invented absence |
| Dependency Required | TYPE returned confirmed missing_custom before this readiness node | Return unresolved facts to invoking workflow; no creation or cross-task execution inside validation; rerun validation after prerequisite resolution |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBCB.DEPENDENCIES | step | 70 | resolve_dependency | satisfied->PJFBCB.DESIGN;issues->PJFBCB.ERROR | PJFBCB.FINAL | stop | Evaluate completed artifact, type and baseline resolver evidence; no duplicate lookup calls |

## Missing-type handoff and resumption

| Situation | Codex directive and required evidence |
|---|---|
| Normalize business request | Retain all normalized rows with stable row references, field presence, purpose and operation intent. Preserve exact code-versus-meaning context. Resolve contradictory envelope/row definitions or purpose before continuing. |
| Omitted create/reconcile type | Clear burden-calculation purpose selects the validated INDIRECT COST candidate; unresolved purpose needs one grouped clarification. Existing explicit updates follow the saved-identity resolver, not this default. |
| Existing custom type | Reuse the exact resolved existing code; do not offer creation. Retain explicit non-burden intent; do not treat a custom type as a substitute for standard burden calculation. |
| Missing custom type | Consume the reference resource's complete batch findings. Group dependencies by target/PJF_COST_BASE_TYPE/exact code and retain every affected row. Unresolved meaning needs a code choice, not an invented fingerprint. Mixed invalid types return issues with all findings, not a partial package. |
| Grouped resolution choice | Ask once per unique missing identity whether to use a compatible existing type or create the supplied custom type. Retain separate choices and affected rows. Offer complete-snapshot exact code/meaning choices appropriate to business purpose; no equivalent-looking substitution. |
| New custom type requested | Require non-burden purpose, exact valid LookupCode/Meaning and the owner's complete definition. A burden-purpose conflict is blocked; missing purpose/definition is clarified. This choice is intent, not approval. |
| Route prerequisite | Invoking project workflow must already select both exact tasks, same target, active Run Book and supported catalog route. A missing route returns a hold; do not add a Run Book task or choose direct REST as a fallback. |
| Owner execution | Return dependency_required with dependency_id active_type, missing_custom findings, requested identities, grouped row references and original request/presence fingerprint. Only the invoking workflow may dispatch the existing Cost Base Types owner through its declared route. Owner pre-write read, exact preview/approval and all postconditions remain mandatory. |
| Pre-dispatch evidence | Through project services retain the original normalized request, grouped dependency facts/choices, complete absence evidence, intended route and expected owner postconditions before owner mutation. A reconstructed later plan cannot prove the initial handoff. Follow the installed Loader's protected upload-artifact and preflight/Task Hook envelope persistence policy; never construct substitute approval evidence. |
| Unknown or failed owner action | Preserve confirmed partial effects; require owner reconciliation through exact reads. Never turn submitted/unknown/failed into an automatic new create or rollback. If an equivalent appears before dispatch, cancel the obsolete proposal and revalidate reuse; conflicting values require review. |
| Resume prerequisite | Compare exact original target, rows, purpose, presence and intent. A changed request needs fresh planning. Require separately verified owner readback matching every approved field; a string, caller boolean or fingerprint alone does not authenticate it. |
| Refresh and restart | After all prerequisite work settles, refresh one complete parent lookup snapshot for every selected and previously resolved type. Verify source/target/parent/code/completion/date context and retain any deferral. Obtain a fresh baseline and restart the entire unchanged parent batch at PJFBCB.INPUT; rebuild through the owning package workflow and obtain normal Data Loader preview/approval. |
| Completion boundary | Owner type success is partial progress, not cost-base success or FSM_READY. The dependency terminal never dispatches a task or grants mutation approval. |

The existing Cost Base Types skill is the sole prerequisite owner for its
lookup creation. No local dependency processor, signed approval envelope,
new cross-task executor or private Python function is required by these
directives. Preserve successful prerequisites and unresolved rows separately.
