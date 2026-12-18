# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing input, inconsistent life, unsupported type or overlength code | Classify input validation; show only the affected business fields and request the correction. Do not truncate or replace supplied values. |
| Catalog task absent, disabled, or unsupported mode | Classify catalog mismatch; stop rather than selecting REST, SQL, browser, FBDI, or another task. |
| Existing-method BOSS endpoint unavailable, errors, or returns incomplete evidence | Use the existing-method export fallback in ora_reference_lookups.md through the governed shared task exporter. Retain sanitized BOSS and export diagnostics; a failed read never proves absence. If export cannot complete, stop with the owning failure class and next action. |
| Required verification cannot be completed | Report the affected request, check, observed result, and next action. Stop the affected operation without inventing an endpoint or treating missing evidence as success. |
| DFF metadata, context, value-set membership or import mapping is incomplete | Classify the owning lookup/catalog/transport failure; stop readiness as unverified. A failed or partial read is not proof that no DFF is configured. |
| Required DFF input is missing or a supplied value is invalid | Classify input validation; name only the affected method or rate pair and segment business prompt. Recover current supplied values before asking for correction; do not create values or substitute contexts. |
| A DFF scope is empty or has no applicable enabled segments in a successful complete definition export, with no input supplied for that scope | Return NO_CONFIGURED_DFF for that scope through Method DFF Resolution; leave only its fields blank and continue validating configured scopes. Other DFFs may have rows. Do not repeat the export or classify this as a lookup failure. |
| Exact identity exists with different or missing requested parent/child values | Show the business differences. Existing-definition changes and detail additions are out of scope; request a different identity for creation without silently renaming the request. |
| Existing-definition mutation is requested | Return the Creation Scope restriction before live calls or packaging; do not perform an eligibility investigation or infer permission from asset data. |
| Formula representation or import validation fails | Stop the affected creation; preserve the supplied formula and report the exact issue. Do not rewrite the formula or run depreciation automatically. |
| Business formula has no maintained import-conversion profile | Classify catalog_or_metadata_mismatch and report a framework capability gap owned by the skill maintainer. Preserve complete business inputs and any local calculation results; stop affected packaging. Do not request customer-authored JSON, parsed expressions or a donor as a mandatory input. |
| A separately requested formula calculation test fails or is unavailable | Report that test result separately. Do not claim calculation correctness from import success or readback. |
| Local Formula Calculation Checks return missing input, an error, mismatch or unsupported | Follow the outcome handling in Formula Calculation Checks. Ask for missing business test inputs; retain failing samples and unsupported context/functions without rewriting the expression or claiming a pass. Local success is not Fusion execution evidence. |
| Export/import API or job fails | Classify Fusion API, process failed, timeout, or transport/environment as appropriate; use the owning shared/core workflow for status/log retrieval. No blind resubmission. |
| Partial or uncertain import | Preserve the initiation receipt and affected method identities. Parent reconciles terminal status, ProcessLog, and fresh target evidence before any separately approved retry. |
| Artifact cannot be saved, unsafe path, or overwrite conflict | Classify artifact persistence; stop before package creation/handoff. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Required values or field shape invalid | Correct the affected input and rerun applicable checks |
| Catalog mismatch | Task or route conflicts with catalog | Resolve catalog/task selection; do not substitute another route |
| Auth/authz | Identity, scope, or privilege failure | Use selected core client/auth behavior; one refresh for a known recoverable read rejection |
| Transport/environment | Connectivity, callback, or unavailable service | Report target/stage and safe resume point; do not replay uncertain writes |
| Fusion API | Rejected supported API request or returned contract mismatch | Preserve redacted status/error and fix the contract before retry |
| Process timeout | Owning workflow's bounded polling expires | Report target, task, request/process ID, last status, elapsed wait, and next-check path |
| Process failed | Owning workflow reports terminal failure | Retrieve status/ProcessLog through that workflow and preserve partial successes/errors |
| Artifact persistence | Required metadata/artifact cannot be safely retained | Fix destination/permissions without recreating a live operation |
| Approval blocker | Required preview, artifact hash, or current approval missing | Follow parent/Data Loader approval workflow once the concrete artifact is reviewable |

## Disclosure Rules

Apply Customer-Facing Preview Rules in ora_design_enforcement.md to messages
and previews. Keep detailed failure classes, mappings and diagnostics in the
project record; explain the affected business value and next action in chat.

The rule graph validates task rules and returns to the invoking parent/runbook.
It contains no mutation action. FSM submission is performed only by
core.data-loader after its checks and approvals; do not add a parallel approval.
The parent's design approval remains required before ZIP creation.

| Gate | What Must Be Shown |
|---|---|
| Input and reference preview | Confirm target, action, code, description, life, type, basis, reference set, applicable options, and exact business differences. Technical keys remain internal. |
| Design and artifact review | Parent shows all resolved defaults, intended parent/child changes and counts, final immutable artifact/hash, and unresolved issues through its established previews. |
| Submission receipt | Accepted initiation is pending parent verification; capture the receipt through Data Loader. Never equate upload success with method creation. |
| Verification criteria for parent | Require terminal process success and ProcessLog review, then fresh exact code/life/set parent comparison and all applicable child rate/formula values, including every approved DFF context/value through its per-owner field map. Verify intended flags using Disabled State Verification in ora_defaulting_rules.md: an omitted Enabled/Disabled choice with blank/null read-back is not a finding; explicitly disabled values and conflicting or unresolved requested states still require disclosure. Incomplete reads cannot establish success. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Database table definitions are available | Do not fabricate CSV files, writable endpoints, identifiers, parsed formulas, or import flags from database columns. |
| Existing target values differ | Do not overwrite, rename, or silently switch create to update. |
| Token/cache or Fusion payload contains protected material | Do not print or persist secrets or sensitive payloads in repository guidance or project artifacts. |
| User requested skill creation | Do not run live target setup, sample imports, or depreciation jobs as authoring validation. |

## Approved Import Execution and Handoff

Return validated_for_import only for the validated current scope. The parent
owns package-creation preview/approval and immutable artifact review;
core.data-loader owns its authoritative submission approval and execution route.
Do not add an approval for the same action or treat a gate as a submission.

Only after actual approved submission is accepted, report accepted — pending
parent verification. Hand off archive/hash, target, exact code-life-set scope,
requested details and request ID. This child does not poll accepted imports,
perform post-import read-back or start dependent tasks. Reuse only parent-verified
configuration.

Before package handoff, verify the applicable rate/flag encoding, formula representations,
selected basis rule, and subtype batch mapping. Report
actual check results for the requested scope.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DEPM.IMPORT_GATE | decision | 60 | execution_gate | validated->DEPM.HANDED_OFF_TO_PARENT;approval_or_readiness_missing->DEPM.HANDLE_APPROVAL | DEPM.ENFORCE_DESIGN | stop | Validated scope ready for parent/Data Loader gate; graph performs no submission and cannot infer accepted status. |
| DEPM.HANDLE_INPUT | step | 70 | error_handler | handled->DEPM.ISSUES | none | stop | Input invalid. |
| DEPM.HANDLE_DEPENDENCY | step | 80 | error_handler | handled->DEPM.ISSUES | none | stop | Dependency or package source blocked. |
| DEPM.HANDLE_LOOKUP | step | 90 | error_handler | handled->DEPM.ISSUES | none | stop | Existing identity/evidence differs, is ambiguous, incomplete or unavailable. |
| DEPM.HANDLE_DETAILS | step | 95 | error_handler | handled->DEPM.ISSUES | none | stop | Requested rate/formula scope cannot be verified or safely changed. |
| DEPM.HANDLE_DESIGN | step | 100 | error_handler | handled->DEPM.ISSUES | none | stop | Design or schema policy blocks the package. |
| DEPM.HANDLE_APPROVAL | step | 110 | error_handler | handled->DEPM.ISSUES | none | stop | Readiness or required parent/Data Loader approval absent or stale. |
| DEPM.HANDED_OFF_TO_PARENT | terminal | 120 | terminal | none | DEPM.IMPORT_GATE | stop | Return validated_for_import for current scope. An actual accepted submission is pending parent verification; no completion inferred. |
| DEPM.DONE_MATCH | terminal | 125 | terminal | none | DEPM.CHECK_DETAIL_SCOPE | stop | Existing definition matches; definition-only scope; no import. |
| DEPM.DONE_DETAILS | terminal | 126 | terminal | none | DEPM.CHECK_DETAIL_SCOPE | stop | Existing definition and all requested details/material fields match complete current evidence; no import. |
| DEPM.ISSUES | terminal | 130 | terminal | none | none | stop | Blocker disclosed with failure class, retained scope and one safe next action. |
