# PJB Value Set Handoff and Error Handling

## Task Contract and Evidence Boundary

Apply the supported operations, field-presence rules, validation, safeguards and
core handoffs with this task's own identity and reviewed module associations.
The task-local resources are authoritative at runtime; do not dispatch to
another task, borrow its native metadata, or relabel their packages.

Historical imports, UI observations, fixture counts and verified-contract
sections retained below describe **PJC baseline evidence**, including any named
Cost Collection owner, PJC_YES_NO source or PJC project evidence path. They are
source-qualified common-framework contracts adopted for this task, not claims
that those campaigns ran under PJB. Test settings are never customer defaults.
The 2026-10-29 local inspection found matching six CSV headers and XML field,
type and path definitions in the generic export and all four task templates.
The generic export included this task's owners. Native NodeSequence differs
between the inspected PJC source and PJB templates: retain the selected task's
original metadata, scope, service version and object sequence unchanged.
Every operation still needs a current task plan, target-bound ownership and
baseline evidence, applicable field contracts and the selected core approval.
Unverified variants remain held exactly as in the baseline; source adoption is
not target-specific live acceptance or publication clearance.
Latest public framework documentation checked on 2026-10-29 is Oracle 26D.
The current Overview of Value Sets and FSM package/export guidance were retrieved;
retained 26C/26B topic references identify historical source evidence. The 26D
taxonomy GET and detailed planning/validation topic pages could not be retrieved,
so their older accessible references and target-response caveats remain explicit.

Source: reviewed PJC design v0.2, sections 9–10.
Core execution diagnostics, approval, retry and status behavior remain with the
owning capability. A successful task-rule graph means validated preparation or
handoff information, not successful Fusion configuration.

Additional source: developer-approved 2026-09-25 native bulk smoke-test
diagnostics and complete readback. A failed business-object load left five
definitions and their fifteen choices persisted, while three definitions were
absent. A package-level failure therefore does not prove that every row rolled back.

Additional source: developer-approved isolated native FSM negative test on
2026-09-25, revision 11.13.27.01.0. Fusion rejected FromClause abc_x with
FND-2789 / FND_VS_INVALID_FROM_CLAUSE and ORA-00942 during commit; complete
exact-code REST readback returned no matching test definition. This establishes
invalid-FROM enforcement for the tested import route, not all TABLE validations
or successful creation. Environment-specific logs and reconciliation remain in
the project workspace, not in this reusable skill.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJB.VS.HANDOFF | step | 60 | execution_gate | ready->PJB.VS.DONE_VALIDATION;issues->PJB.VS.ERROR | PJB.VS.DESIGN | stop | Confirm request/artifact, applicable checks and selected core route; return findings without invoking a write |
| PJB.VS.DONE_VALIDATION | terminal | 70 | terminal | none | PJB.VS.HANDOFF | stop | Return preparation/validation findings or verified no change; never report Fusion mutation success from this terminal |
| PJB.VS.ERROR | step | 80 | error_handler | reported->PJB.VS.RETURN_ISSUES | none | stop | Any declared issue transition |
| PJB.VS.RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return exact blockers, affected sets and safe next action without a mutation |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Ambiguous or conflicting interpreted input | Identify the affected set, field, source references and candidate meanings. Ask a focused business question such as which projection supplies the stored value, or which conflicting FROM source is intended. Keep all other resolved facts; do not ask for the whole request again or silently choose an input by position/order |
| Unsupported or malformed SQL requirement | Identify the unsupported construct or uncertain boundary and request explicit source/column/clause settings or a reviewed query revision. Do not execute SQL to test the interpretation, remove semantics to manufacture support, or describe a local structural hold as a Fusion rejection |
| Same-package new controlling set reports IndependentValueSetCodeLOV no match | Preserve the matching JBO-25072 diagnostic and verify each parent and child through the owning reconciliation workflow. The recorded child-first tests saved parents but rejected children. Do not infer rollback or replay saved parents; only verified absent children with freshly verified parent/member state may enter a separately validated and approved correction |
| Business decision missing | Ask the exact unresolved business question for the affected set; preserve complete requirements for other sets |
| Authoring mapping or source authority unresolved | Name the owning resource and unresolved field; stop before presenting the task as ready. Do not ask the customer to invent technical mappings |
| Generic preparation contract unresolved | Identify whether the gap is native requiredness, identifier/audit handling, blank/update semantics or a conditional shared reference. Distinguish it from a PJB business decision; request the applicable shared contract or implementation-owner evidence, not a new PJB business restriction. A core import handoff does not itself resolve missing preparation rules |
| Shared/core validation or execution fails | Preserve the owning capability's actual status and actionable finding; follow its recovery contract without a fallback execution route |
| Partial or uncertain result | Preserve core status and logs. When the owning workflow selects reconciliation, use find_pjb_value_set and find_pjb_value_set_values from ora_reference_lookups.md for every requested code and each persisted parent's requested choices. Compare definitions, ownership, settings and choices with the approved request; classify each as verified desired state, verified absent, partial/conflicting state or unknown. An incomplete/failed read is unknown, never absence. Do not initiate a new read or retry outside that workflow |
| Failed bulk import reports business-object counts | Label the count unit explicitly. A failed business object is not proof of zero persisted sets, and its loaded/failed counts are not set or choice counts. Report those counts only from reconciled per-set/per-choice evidence |
| Readback omits native-only fields | Separate requested/exposed field verification from unexposed fields. Stage B returned all requested definition/choice settings but not native ValueSetIdentifier or the six unused FlexValueAttribute columns. Do not invent their stored values or call them mismatches solely because REST omits them; a requested nonblank value in an unexposed field still needs another declared evidence route |
| Native number/date validation failure | Preserve the affected set, field, rejected representation and Fusion diagnostic. Apply the evidence-qualified checks in ora_input_validation.md; do not substitute REST/XML type validation for native canonical validation or call a proposed correction proven |
| Conditional input versus implementation gap | Ask the customer only for the missing applicable business decision, such as the parent association or intended source. If input exists but TABLE native metadata/mapping, usage lookup, mutability or native null behavior is unresolved, name that specific implementation gap and hold the dependent action. Do not reintroduce a separate table-existence/SQL-validation lookup or a new-security-resource pre-existence gate, or ask the customer for guessed IDs or technical rules |
| Mixed valid and invalid customer input | Preserve all requested sets and choices in the findings, including valid rows. Report set/value identity, field, reason and correction for each issue; block submission of the whole requested batch. Revalidate after corrections or an explicit customer-approved scope reduction. Do not submit the valid subset automatically or describe an import failure as the normal way to validate customer input |
| Native TABLE source rejection | When the selected core status workflow reports FND-2789 / FND_VS_INVALID_FROM_CLAUSE, preserve the affected set, supplied source and actionable Fusion diagnostic. Explain that Fusion rejected the FROM clause; ORA-00942 alone does not distinguish a missing object from an inaccessible one. Do not guess a replacement source, change access, rewrite clauses or retry automatically. Apply the reconciliation and correction rules in this file; a failed import alone is not proof of rollback |
| Negative TABLE validation test | Report expected rejection only when the intended source diagnostic is present; an unrelated required-field error is inconclusive. Verify absence through the declared readback when selected by the owning workflow. Partial persistence, failed reads or incomplete results require reconciliation, not a passed test, automatic deletion or a new import |
| Preparing a correction after reconciliation | Exclude verified successful rows from a create retry. Only verified absent intended creates are create candidates; partial/conflicting existing sets need an explicit supported corrective delta, and unknown state blocks retry. Show the reduced scope and its relationship to the original request. Revalidate the corrected immutable artifact and obtain its own core Data Loader approval; prior-package approval does not transfer. Do not automatically retry or delete persisted rows |
| Import accepted | Report initiation/in-progress according to Data Loader; do not automatically poll or begin separate child changes |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Missing business facts, duplicate choices or invalid dates | Correct the affected input and revalidate |
| Catalog mismatch | Wrong task/package or non-PJB ownership | Resolve exact scope before any handoff |
| Approval blocker | Selected core workflow lacks valid approval for its exact request/artifact | Follow that workflow's approval gate, without a second PJB approval |
| Auth/authz, transport/environment or Fusion API | Owning common/core capability reports the failure | Preserve its classification and prescribed recovery; no PJB credential or retry engine |
| Process timeout or process failed | Owning import/status workflow reports this state | Report actual state and its safe next-check/recovery action |
| Artifact persistence | Required artifact/evidence cannot be safely retained | Stop the affected preparation/handoff; do not claim a usable package exists |
| Authoring contract gap | Required native rule, lookup or authority is incomplete | Resolve source evidence, re-author, recompile and re-plan; do not override readiness implicitly |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Preparation/handoff | Exact task and target, affected set/module, requested delta/proposal, source/artifact references, unresolved items and selected capability |
| Native preparation readiness | Per-set create/change/no-change/blocked outcome; requested set/choice counts; native files, metadata and applicable columns; source of each supplied/proposed/preserved value; relationship checks; unresolved business decisions versus authoring gaps; artifact reference and core approval state. Say explicitly when no import-ready package exists |
| COA-adapted proposal review | Show proposed naming/description/flags in business language, supplied values retained, and decisions awaiting acceptance. Separately show unverified native-contract items; accepting a proposal is neither technical validation nor approval to import |
| Validation terminal | Completed rule path, findings and next action; explicitly distinguish validated preparation, no change, submitted import and verified configuration |
| Core execution result | Actual core status and safe next action; successful submission alone is not proof of created/updated configuration |
| Bulk reconciliation and correction | Per-set and per-choice verified outcomes, remaining unknowns, original count units, rows excluded as already successful, exact proposed correction scope and evidence status. Reuse the core approval workflow, not a second PJB approval |
| Conditional-rule evidence | Selected validation/data type/subtype, applicable versus not-applicable fields, required/optional/derived/inherited classification, parent/reference evidence and conflicts. Label HTML-sourced rules separately from live-tested profiles; display unresolved mutability, null/default and resolver contracts. A recognized option or completed local check is not proof of native support |
| TABLE validation ownership | Distinguish completed required-input/package checks from database-level validation deferred to Fusion's approved FSM import. After import, report the actual diagnostic and reconciled state; do not claim that every TABLE variant is tested or that a failed package rolled back all rows |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Unresolved rule or reference | Do not remove the incomplete node, invent a default or bypass the task plan |
| Native or core failure | Do not substitute direct REST, browser, ESS or an alternative loader |
| Mutation uncertain | Do not automatically replay writes or claim full success |
| Diagnostics | Do not expose credentials, tokens, private values or sensitive payloads in reusable skill artifacts |
