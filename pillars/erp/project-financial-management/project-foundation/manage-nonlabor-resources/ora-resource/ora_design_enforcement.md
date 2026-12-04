# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Supported operation | Native create-or-update or supported end-date update |
| 2 | Supplied dates | Check intervals and child containment using supplied values |
| 3 | Preview disclosure | Explain alternate-key matching and Fusion-owned reference validation |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Resource/assignment dates | Error | | Start exceeds end, or supplied assignment falls outside supplied parent dates | Correct dates | Yes |
| New-key start | Error | | Complete resource or assignment candidate lacks a valid resolved business start, or final dates violate the merged parent interval | Apply the defaulting contract before interval checks. Never use an implicit host timezone or derive/clamp children to parent start | Yes |
| Date transition safety | Error | | Current children do not fit the candidate parent interval when native parent-before-child execution begins, or a stage child would not fit its saved parent | Prepare the ordered date stages below; complete final-state validation alone is insufficient | Yes |
| Repeated organization in requested assignments | Error | | Same organization assigned twice even with different dates | Supply one assignment per organization | Yes |
| No organization requested | Warning | | User has not accepted saving without assignment | Ask whether to continue without assignment | Yes |
| Delete | Error | | Request deletes a resource or assignment; native package has no delete operation | Explain unsupported deletion; do not simulate deletion with omission or an unrequested end date | No |
| Expenditure type and organization references | Information | | No rejection solely from an unperformed optional lookup; conflicting acquired evidence must be resolved | Disclose acquired checks and remaining unevaluated reference validity; Fusion validates names, Usage/rate rules, eligibility and existing state | No |
| Resource identity change | Error | | Request renames/replaces Nonlabor Resource NlrName, which is intentionally excluded from skill support, or silently converts create-another intent to an update | Reject rename as an explicit scope-policy difference; do not list it as a pending fix or infer an FSM defect. A distinct new name is creation only when that is the actual business intent | No |
| Assignment identity replacement | Error | | Explicit replacement of an existing organization key cannot be represented by the native columns without retaining or deleting the old assignment | Report the native-format gap; accept additive organization requests separately, never mislabel them as replacement | No |
| Mapped non-key change | Information | | None solely because description, equipment, resource/assignment dates or writable DFF values changed | Validate the complete baseline merge, submit through native FSM and verify saved values | Yes |
| Existing expenditure type change | Error | | Requested ExpenditureTypeName differs from the independently acquired existing resource value; verified native update retains the old value despite job success | Explain create-time reference limitation and block the affected request before ZIP; never silently drop the change or delete/recreate the resource | No |
| Required or constrained clearing | Error | | Required value would become empty or acquired DFF constraints forbid clearing | Reject before ZIP; explain the exact required field or constraint | No |
| Explicit optional clearing | Information | | None for optional unconstrained cells solely because clearing was requested | Preserve clear intent as an empty native cell; successful clearing requires post-import native export readback | Yes |
| Explicit create-only identity | Error | | An exact resource or assignment key already exists in the complete independently acquired baseline | Reject duplicate intent before ZIP; distinguish this persisted-key check from repeated rows within input | No |
| Non-key update preservation | Error | | Applicable baseline missing/incomplete/ambiguous, unchanged rows/cells cannot be carried forward, candidate changes fields outside the requested delta, or an earlier write is uncertain | Acquire baseline through the task workflow; explicitly merge non-key changes and preserve complete resource/translation/organization data. Do not block a complete merge solely because omission semantics are unverified | Yes |
| DFF scope isolation | Error | | Mapping or value targets the wrong CSV, resource or organization, or assumes matching Attribute numbers share meaning across scopes | Keep resource and assignment mappings independent; never write DFFs into translation CSV | Yes |
| Target DFF configuration | Error | | Known deployment/validation failure or active configuration deployment, or requested segment is ambiguous, disabled/read-only, not resolved by the declared metadata handoff or supplied verified mapping, or lacks applicable constraints | Resolve through read-only handoff; ask only for missing business choices. Do not create/deploy flexfields in this task | No |
| DFF context transition | Error | | Selector/ownership/affected final intents fail the bounded offline resolver contract | Retain the complete requested transition; resolve evidence or explicit business intents before ZIP. Never bypass a hold or silently clear/carry contextual values | No |
| DFF omission | Information | | None when DFFs are not requested | Continue base flow without DFF discovery; retain native Fusion validation and disclose that target-required segments may cause rejection | No |
| Customer mapping ownership | Error | | Customer configuration is being hardcoded as reusable defaults or reused for another target | Keep supplied customer configuration outside reusable skill files; do not infer mappings from sample data or flexfield code alone | Yes |

Description, equipment classification, effective dates and mapped DFF changes
under unchanged keys are update intent, not deletion or renaming. Validate the
complete merged intervals and existing child containment. Fusion may reject a
particular non-key change under its own business restrictions; report the native
result without inventing a blanket update ban. Unchanged opaque baseline DFFs
are carry-forward evidence, not requested DFF changes requiring new mappings.

## Date transition planning

Use the independently acquired current parent and all current assignments, plus
the complete desired merged rows. Treat blank end dates as open-ended calendar
intervals. Validate the final desired intervals first; no stage can repair an
invalid final business request. Native XML imports the parent before organization
rows, so its checks can observe the old children even when their candidate rows
have valid new dates.

| Situation | What Happens |
|---|---|
| Desired parent contains every current child and final children | One native package is date-safe: parent update first, then requested assignment updates |
| Desired parent excludes a current child, while current parent contains all final children | Child-first stage: retain baseline parent dates and apply final assignment dates. After terminal success and fresh saved export, prepare parent-final stage with desired parent dates and explicitly retained verified child rows |
| Neither current nor desired parent can contain the required child transition | Plan an explicit bridge-parent expansion covering both parent ranges and all current/final children, then a child-final stage, then a parent-final stage. Preview and authorize all intermediate dates; if expansion is not authorized or native restrictions prevent it, block the affected transition rather than bypassing FSM |
| Parent or child end date explicitly cleared | Evaluate the resulting open-ended interval against both current execution state and desired final state; optional clearing does not waive containment |
| Stage package preparation | Include one resource key and each assignment key at most once per stage; preserve unrelated fields and baseline translations. Each native stage still imports parent before children. Group independent resources only when their stage ordering and preservation are compatible |
| Stage boundary | Use Data Loader status/logs and a fresh task data export before the next stage. Validate the expected intermediate delta, unchanged fields and associations; do not prepare the next stage from predicted successful values |
| Partial import recovery | Reconcile current saved rows first. A child stage may have committed even when the parent failed. Build only the remaining requested changes from that new baseline; never replay already successful peers or assume atomic rollback |

This planner owns temporal business-design policy; defaulting owns copying and
overlaying the approved stage values. The preparation host acquires baselines and
creates stage artifacts before local Task Nodes evaluate each candidate. Core
Data Loader owns all approvals/submissions/status; no new importer is introduced.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| NLR.ENFORCE_DESIGN | decision | 5 | design_enforcement | pass->NLR.EXECUTION_GATE;blocked->NLR.RETURN_ISSUES | NLR.RESOLVE_DEPENDENCIES | stop | Supplied business rules |
