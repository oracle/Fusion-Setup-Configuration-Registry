# Talent Review notification execution contract

## Source and scope

Behavior is adapted from the existing repository Profile Management FSM notification execution/selection contract, selected by the developer as the implementation reference. The developer explicitly supplies Talent Review ProductCode `HRR`. The reference provider is not a runtime dependency and remains unchanged. Its HRT-only scope must not be inherited. These instructions define the local HRR extension; live target export and import validation remain required.

Only delivered rows with exact `ProductCode=HRR` are eligible. Maintain the shared catalog task `HRT_MANAGE_TALENT_NOTIFICATIONS` and native `HRT_NOTIF_SETUP.csv`; HRR is not a replacement task/member prefix. Required semantic fields are NotifName, ViewInstanceName, GroupingKey, Description, NotifEnabled, NotifLabel, ProductCode, NotifId. Preserve additional target-native columns.

## Live export gate

Read the selected shared task-level export and validation skills and their prerequisites before dispatch. Target and authenticated identity come from their configured environment, not a pasted URL or uploaded archive. Run the task-local preflight with the project-owned workflow environment context for effective catalog flags, selected target, active Run Book/task context, and safe project paths. The offline helper does not inspect OAuth configuration or validate trust. Before dispatch, the shared executor must bind the same selected profile and configured target to the preflight target and active Run Book; Core validates configuration and OAuth trust and establishes authentication through that executor. A local success or context document does not replace those checks. Missing/mismatched binding or failed Core validation blocks dispatch. Retain the same binding through Data Loader import and independent readback export. Do not require a role list, administrator attestation, or a speculative privilege probe. Fusion enforces privileges when the approved export/import runs; a 401/403 is not evidence of success.

Present exact target and request before each export, including readback:
- `TaskCode=HRT_MANAGE_TALENT_NOTIFICATIONS`
- Current data: `SetupTaskCSVExportProcess=[{"TaskCode":"HRT_MANAGE_TALENT_NOTIFICATIONS"}]`, without notification filters.
- Native template, only if valid native metadata/schema is missing: `SetupTaskCSVTemplateExportProcess=[{"TaskCode":"HRT_MANAGE_TALENT_NOTIFICATIONS"}]`.

Approval is required immediately before job dispatch, because export initiation creates a Fusion process. Reuse valid same-target native template metadata when available; age alone does not invalidate it. Poll/download using shared export's declared adapter; persist job IDs and completion evidence. No direct talentNotifications REST substitute. Missing/disabled routes block.

Validate the downloaded artifact with shared setup-data-validator first. Offline helper checks are additional, not a replacement: immutable SHA-256; unique safe ZIP paths; required notification CSV and ASM_SETUP_CSV_METADATA.xml; TASK, task code, COMPLETED and ProcessEnv matching configured target; unique headers and row widths. Record original export hash in trusted run context.

## Identity, intent and scope

Resolve supplied NotifId or NotifName using that explicitly identified field. For plain English, exact NotifLabel matching is the initial path; do not guess from numeric shape. Exact matching is case-sensitive. For semantic wording, present candidates from HRR labels/descriptions, ask which one, and only then normalize the selected target identity.

Prefer nonblank globally unique NotifId; fallback to globally unique NotifName only when ID is blank and disclose provisional key status. Never synthesize IDs. A matching other-product row is out_of_scope_notification; no delivered HRR match is unsupported_by_current_fsm_provider; multiple exact matches require candidate_selection_required.

Inspection has no requested state, import, loader approval or implicit mutation. Implementation requires explicit enabled/disabled state and selected notifications. Y/Yes/true/enabled/on and N/No/false/disabled/off normalize to Y/N; nothing is defaulted. A narrow scope needs an evidence-backed include/exclude decision for every eligible HRR row; grouping by event/recipient cannot silently omit candidates.

## Minimal import and verification

The offline package contains only selected changed notification rows. Change only NotifEnabled, retaining original row bytes otherwise, headers, BOM, quoting, native line endings, metadata, ZIP members and additional native fields. Preserve unrelated required CSV members header-only, following the reference provider contract. Omission is not deletion. No selected changes means no ZIP/import.

Record the immutable package hash and exact keys/current-to-desired states. Read core/data-loader and invoke its FSM validation and preview with catalog task/import mode; its approval workflow is authoritative. Do not claim business-scope confirmation approves upload. Accepted initiation is pending_readback. Monitor the existing request using core status handling (30-second interval, 1800-second bound unless its contract or user stop/submission-only choice dictates otherwise); never repeat initiation automatically.

After import completes successfully, dispatch a separately approved current-data export and validate it. Keep original review and normalized selection hashes in trusted run state. Use the same provider keys, no fallback to a similarly named row. Independent fresh export cannot be the original archive. Report verified only if every selected row still belongs to HRR and matches desired state. Missing/ambiguous identities or mismatched values are readback_failed, not success. A byte-identical export cannot prove an independent readback through this helper; retain the blocker rather than claim verification.

On failed jobs persist available status and ProcessLog; on timeout report target, task, process/request ID, elapsed wait and last status. Classify auth/authz, transport/environment, Fusion API, timeout/failed process, validation/catalog, persistence and approval blockers. Retry only according to the selected shared/core contract, with no unapproved live write replay.
