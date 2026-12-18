# Enrollment Authorizations Best Practices

These recommendations are advisory. A failed best practice does not block the
load after an explicit decision and acknowledgement of the displayed warning.
Schema, identity, access, artifact integrity, and Core Data Loader approval
remain separate gates. Edit means Update; compare the submitted changes with
the current record and evaluate its resulting values, including unchanged dates.
Delete and read-only requests skip these recommendations.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Gather evidence | Complete name resolution and resolve_disclaimer_overlaps before evaluating create or edit recommendations. |
| 2 | Present recommendations | Evaluate all applicable best practices; display each failure using the Recommendation Presentation Contract before asking for a decision. |
| 3 | Record decision | Record Apply, Keep as configured, or Skip for each recommendation; absence of a decision remains pending. |
| 4 | Revalidate | Apply only the exact displayed and selected changes, then recheck all affected rules, references, and overlap evidence. Keep as configured and Skip retain submitted values. |
| 5 | Acknowledge final warnings | Show a fresh warning only for final evidence not already acknowledged; allow explicit acceptance before the loader preview. |
| 6 | Handoff | Return the final values, decision record, and acknowledged warnings to core.data-loader for its preview and separate approval. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create, or edit explicitly changes StartDate or EndDate | Advisory warning | | Only a missing decision or unacknowledged final warning pauses handoff; StartDate greater than or equal to a populated EndDate is overridable | Suggest exact date-only values with StartDate strictly before EndDate, using the submitted interval and verified context; preserve an optional blank EndDate | Apply only the exact displayed values selected by the user; otherwise retain submitted values |
| Create, or edit | Advisory warning | resolve_disclaimer_overlaps | Only a missing decision or unacknowledged final warning pauses handoff; overlap among proposed records is overridable | Compare resulting intervals for records with the same resolved ProgramId or PlanId; suggest exact nonoverlapping dates based on the conflicting intervals | Apply only the exact displayed dates selected by the user; otherwise retain submitted values |
| Create, or edit explicitly changes the program or plan | Advisory warning | | Only a missing decision or unacknowledged final warning pauses handoff; both or neither Program and Plan is overridable | Ask which Program or Plan should be retained; show the exact retained association and fields to clear before Apply. If neither exists, ask for the intended association; do not invent one | Apply only the exact displayed association changes selected by the user; Keep as configured and Skip preserve both submitted associations or their absence |
| Create, or edit | Advisory warning | resolve_disclaimer_overlaps | Only a missing decision or unacknowledged final warning pauses handoff; overlap with an existing application record is overridable | After resolving ProgramId or PlanId, compare proposed intervals with existing benefitLegalDisclaimers records and suggest exact nonoverlapping dates | Apply only the exact displayed dates selected by the user; otherwise retain submitted values |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_disclaimer_overlaps | Create or edit; refresh after affected Apply changes | Resolved association context, existing intervals, record identity, and lookup completeness | ora_reference_lookups.md |

## Recommendation Presentation Contract

| Required Display Item | Presentation Rule |
|---|---|
| Affected configuration | Identify the operation, affected row, Enrollment Authorization, and affected fields using supplied or verified values. |
| Current state | Show submitted values and, for edit, verified current values and resulting values; identify conflicting records and their intervals using safe record references. |
| Why the recommendation is shown | Name the failed best practice and show the comparison or overlap evidence; distinguish a confirmed conflict from an unavailable check. |
| Resolved context | Show the selected environment, verified Program or Plan association, lookup status, and evidence reference. Never invent names, IDs, naming patterns, dates, or business values. |
| Exact recommended changes | Show each original and proposed field value, including explicit clears, and why the proposed interval passes the relevant checks. Obtain the user's retained Program or Plan choice before proposing a clear. If evidence cannot support a proposal, request the missing values; do not offer an unspecified Apply. |
| No change has been made | State exactly: No change has been made. Show this before the initial decision; after Apply distinguish staged input changes from application changes, which still require loader approval. |
| Decision choices | Present Apply, Keep as configured, and Skip. Explain that Apply changes only the exact proposal shown and rechecks it; the other choices retain submitted values and allow acceptance of the displayed warning before loader preview. |

## Evaluation and Resume Rules

| Situation | What Happens |
|---|---|
| Date and interval evaluation | Use normalized date-only values. A blank optional EndDate is open-ended for overlap comparison, not a missing-date error. Treat intervals as overlapping when each starts on or before the other's end; equal boundary dates conflict. Do not impose a synthetic end date. |
| Proposed date correction | Use the verified conflicting interval boundaries to propose a concrete free interval, such as a start after the conflicting end or an end before its start. Recheck strict date ordering and every relevant proposed and existing interval before presenting it. Do not arbitrarily change duration, move other records, or invent a business-effective date. If no supported interval can be proposed, ask for dates or allow Keep as configured or Skip with acknowledgement. |
| Edit identity | Exclude only the exact current record from its own overlap results; include all other application records and proposed rows. Merge unchanged current values for evaluation only; never expand the submitted update fields silently. |
| Persisted decision | Record the displayed recommendation, exact proposed field changes, original and resulting values, selected decision, affected row, rule, environment/context, and sanitized evidence reference in the invoking project's decision/run record. Do not persist secrets or protected application payloads. |
| Apply | Stage only the exact selected proposal. Revalidate changed values, including schema/date shape, Program or Plan reference resolution when changed, date-sensitive reference checks, and all applicable best practices. Refresh resolve_disclaimer_overlaps for changed associations or intervals before final review. A new proposal requires a new decision; never auto-adjust again. |
| Keep as configured or Skip | Retain submitted values. Record the choice and explicitly accept the displayed warning before loader preview; a decision counts as acknowledgement only if that exact warning was displayed and acceptance was explicit. |
| Final review or resume | Compare each final warning's rule, row, resulting values, resolved association, environment, conflicting intervals, and lookup completeness with its acknowledged evidence. Reuse acknowledgement only when these match. Changed evidence requires a fresh displayed warning and explicit acknowledgement; unchanged acknowledged evidence must not prompt again. |
| Still failing after Apply | Present any unacknowledged final warning and allow Keep as configured or Skip with acceptance. If another Apply is requested, persist a new proposal and start a new validation pass with no loader handoff until final review completes. |
| Lookup unavailable | An unavailable advisory overlap check produces an explicit unverified warning, never a no-overlap result. Allow a decision and acknowledgement for this best practice; retain independent identity, reference-verification, and workflow/access gates. |
| Core Data Loader handoff | Finish decisions, revalidation, and final acknowledgements before core.data-loader preview. Pass final values and safe evidence references; regenerate changed artifacts. These decisions authorize no upload or initiation and never replace or duplicate Core Data Loader's separate approval. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ENROLL_AUTH.REVIEW_PRACTICES | decision | 18 | design_enforcement | clear->ENROLL_AUTH.RECHECK_DECISION;apply->ENROLL_AUTH.RECHECK_DECISION;keep->ENROLL_AUTH.RECHECK_DECISION;skip->ENROLL_AUTH.RECHECK_DECISION;pending->ENROLL_AUTH.HANDLE_ISSUE | ENROLL_AUTH.LOOKUP_OVERLAPS | stop | Evaluate all applicable Design Rules and display the Recommendation Presentation Contract; record each exact proposal and explicit decision before handoff; clear only when no recommendation applies or fails |
| ENROLL_AUTH.FINAL_WARNINGS | decision | 22 | design_enforcement | clear->ENROLL_AUTH.GATE_EXECUTION;acknowledged->ENROLL_AUTH.GATE_EXECUTION;pending->ENROLL_AUTH.HANDLE_ISSUE | ENROLL_AUTH.REFRESH_OVERLAPS | stop | Evaluate final evidence after decision and revalidation; show only unacknowledged warnings and accept explicit acknowledgement of remaining best-practice failures before loader preview; another Apply starts a new persisted validation pass |
