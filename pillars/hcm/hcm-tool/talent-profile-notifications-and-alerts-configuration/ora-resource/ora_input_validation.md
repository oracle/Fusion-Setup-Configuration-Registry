# Request and selection validation

Classify the requested outcome before live dependencies. Use contextual intent,
not a keyword classifier. See [business workflow](../SKILL.md) for dialogue and
[review interface](../references/selection-review.md) for the offline helper.

## Validation Rules

| Input | Required behavior |
|---|---|
| Guidance, blank template, draft | No authentication or Fusion access. Preserve the existing blank workbook and user-supplied draft values; missing draft values are open questions. |
| Runbook creation only | Hand back to router/core.runbook; do not execute notification configuration. |
| Live inspection | Require a durable project/run, explicit inspection intent, and authenticated environment; do not require or prefill a desired state. |
| Implementation | Require explicit change intent and an explicit enabled value per selected row. Supplied files alone are not authority. |
| Business ambiguity | Reuse known context. Clarify conflicting product/event scope; broad manager/employee scope is valid and is not a feedback default. |
| Source | Accept conversation, XLSX, CSV, DOCX, PDF, and text unchanged. Never force XLSX conversion. Preserve original intent and source locations. |
| State aliases | Normalize Yes/No, Y/N, true/false, Enabled/Disabled, On/Off. Retain legacy target header aliases. Reject separate Worklist/Email columns; do not merge them. |
| Review CSV | Exact seven business columns; first five reference-only; Selected accepts Yes/No/blank. Require requested state only for Yes rows. Reordering/omission allowed. Unknown IDs, changed references, or duplicate/conflicting choices block the complete selection. |
| Chat | Resolve numbers, exact names, and explicit event groups against the displayed inventory. A single recorded proposal can accept Yes; multiple options or an open selection cannot. |
| Multiple sources | Identical choices reconcile. Conflicting enabled values, selections, or deselections require clarification or an explicit replacement; never silently merge. |
| Continuation | Bind project, run, environment, reviewed export, provider identities, and source intent. A changed export fingerprint invalidates the review. Retain unrelated confirmed choices when correcting business input. |
| Whole set | Unsupported, out-of-scope, ambiguous, or invalid selected rows fail the complete set before preview or package preparation. |

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.CLASSIFY_REQUEST | decision | 1 | evaluate_result | guidance_only->TPN.RETURN_GUIDANCE;blank_template->TPN.RETURN_BLANK_TEMPLATE;draft_questionnaire->TPN.RETURN_DRAFT_QUESTIONNAIRE;runbook_only->TPN.RETURN_RUNBOOK_HANDOFF;continuation->TPN.RESUME_EXECUTION;inspect_current_settings->TPN.VALIDATE_INPUT;implementation->TPN.VALIDATE_INPUT | none | stop | Classify intent before project or Fusion work; inspection is not configuration and runbook creation is not execution |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.VALIDATE_INPUT | step | 2 | validate_input | valid->TPN.CHECK_DEPENDENCIES;diagnostics_requested->TPN.CHECK_REST_CAPABILITY;clarification->TPN.RETURN_INPUT_CLARIFICATION;invalid->TPN.RETURN_VALIDATION_FAILED | TPN.CLASSIFY_REQUEST | stop | Validate mode-specific input and trusted environment without release intake; resolve material user ambiguity before exports; valid skips auxiliary REST and diagnostics_requested requires a separate explicit diagnostic request after validation |
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.RESUME_EXECUTION | decision | 9 | evaluate_result | valid->TPN.EXECUTION_GATE;invalid->TPN.RETURN_READBACK_FAILED | TPN.CLASSIFY_REQUEST | stop | Resume an accepted pending_readback run only after verifying saved environment, runbook binding, approved archive and execution reference; restore prior validation evidence, do not re-export, reselect, upload, or initiate |
