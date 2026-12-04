# Workbook preparation and Core Data Loader handoff

Use the canonical implementation router, active project and Run Book. Read the six task resources. Core owns authentication, export, read-only lookup capture, task-hook lifecycle and import approval. These local helpers cannot substitute for a missing core route.

## Input and evidence

The workbook has one `Mapping Inputs` sheet. B4 and B5 contain the selected environment and exact base URL. A8:G8 are Action, Business Unit, Expense Template, Card Expense Type Code, Mapped Expense Type, Automatic Itemization, and Default Itemization Expense Type. Rows 9–28 are literal input rows. Create/Update is explicit. Empty update cells preserve values. This format cannot request clearing. Formulas, numeric identifiers, external relationships and duplicate identities are rejected.

Acquire a complete same-task current export and template export using the declared shared export route. Store both in the active project's exports directory. Capture enabled card-code evidence independently using the declared core read route in ora_reference_lookups.md. The reference JSON contains:

- task_code, environment and base_url matching the active context;
- baseline_sha256, baseline_complete=true, baseline_source_ref and a timezone-aware captured_at;
- card_codes with lookup_type=EXM_CARD_EXPENSE_TYPE, status=succeeded, complete=true, source_ref and rows containing LookupCode and EnabledFlag.

Record source references to actual core capture artifacts. A hand-written success assertion or workbook value is not lookup evidence. Evidence must be complete and at most one hour old at preparation. Resolve source errors through core; never change unavailable into an empty successful lookup.

## Prepare or validate

Invoke `scripts/prepare_mapping.py --workbook <input.xlsx> --baseline <current.zip> --template <template.zip> --references <capture.json> --environment <name> --base-url <origin> --project-root <active-project-root> --output <new-project-artifact-directory>`.

The helper validates exact package/environment identity and schema, input cells, reference freshness, mapping existence and contextual relationships before supplying resolver prerequisites to the adapter. It writes the intent, normalized design, blueprint, requirements, candidate and preparation report. The report binds all input hashes and the environment. A no-op update writes no candidate. A failed run cannot be imported; correct the issue and use a new output directory.

For Task Hook validation before the final import approval, add `--candidate <candidate.zip>` and use a new output directory. This reconstructs intent from the workbook and independently captured references, then verifies that the candidate has precisely those operations. A changed workbook or baseline invalidates the prior review. Require PASS, no unresolved blocking warning, and review template-enablement warnings with the user. This task never silently enables corporate-card mapping on a cash-only template.

The generic adapter commands are package primitives, not a substitute for this contextual input path. Core must evaluate the six task-rule nodes and complete its own immutable preview/approval checks. Supply candidate and task-validation results through the current core contract. After approval, submit the already-reviewed artifact through core; do not regenerate or recapture in the approval-to-submit interval.

## Verification and failures

Return accepted initiation exactly as required by core. Do not auto-poll or resubmit. On an authorized verification request, use the original accepted ID, preserve status/log evidence and export fresh same-task data. Run adapter `reconcile` with the original baseline, candidate, blueprint, requirements and fresh export. Its requirement matrix must show exact requested business values and unchanged baseline non-target values; extra concurrent rows may be reported independently. A process success alone is insufficient.

Classify input, catalog, auth/authz, transport, Fusion API/process, timeout, persistence and approval failures separately. Keep permitted diagnostics in the active project, with environment, stage, external IDs, artifact references and next action; exclude credentials. No automatic import retry or physical deletion is implemented. Update rollback requires a fresh current export, adapter rollback validation, and a new core preview/approval.

## Required package ancestry

Serialize each requested mapping with its unique existing template ancestor from the fresh baseline, deduplicated by BU and template. Preserve every ancestor business field and blank system audit fields. Do not include expense-type, itemization, policy, or unrelated template rows. Missing or ambiguous baseline parents and missing, extra, or changed candidate parents block validation. An FSM success counter does not prove child persistence: inspect process warnings and reconcile the fresh export before recording success.
