# Trace defaults

| Field | Rule |
|---|---|
| Request mode | No default to implementation; distinguish an inspection, question, draft, and explicit change. |
| Missing draft value | An open question, not an invented value or validation failure. |
| Input method/source | direct_conversation and the actual message reference when no file was provided. |
| Alerts Composer handoff | not_requested unless explicit alert requirements were supplied. |
| Selected | Blank in every generated selection CSV. Never infer selection from candidate rank or matching recipients. |
| Requested Enabled | Prefill only from explicit change intent; blank for inspection. |
| Recipient/event | Ground in exported descriptions; retain qualifiers. If unclear, display not specified. |
| Identity, scope, environment, release | No default. Use validated evidence; disclose provisional NotifName in required technical preview, keep routine business output concise. |
| Confirmation | A user-explicit selection is sufficient target confirmation. Export, selection, and import approval remain distinct. |

No policy recommendation or model-specific behavior is introduced by defaulting.

## Task Nodes

| Task Code | Task Name | Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|---|---|
| HRT_MANAGE_TALENT_NOTIFICATIONS | Talent Notifications | TPN.APPLY_TRACE_DEFAULTS | step | 7 | apply_default | applied->TPN.ENFORCE_DESIGN;not_needed->TPN.ENFORCE_DESIGN | TPN.RESOLVE_TARGETS | stop | Apply trace-only defaults after confirmed eligible target resolution; never invent selected rows or desired state |
