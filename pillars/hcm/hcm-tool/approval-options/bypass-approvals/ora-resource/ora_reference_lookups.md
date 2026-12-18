# Reference Lookups

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_approval_process_by_name | approval_process passed input validation | approval_process unchanged and URL encoded only for transport | GET /hcmRestApi/resources/11.13.18.05/businessProcessApprovalOptions?finder=findByProcessName;Name={url_encoded_approval_process} | Name,ArchivePeriod,PurgePeriod,ProcessId,ApprovalDisabledFlag,AsyncBypassEnabledFlag,AlertEnabledFlag,SendToUsersFlag,BypassSupportedFlag,AsyncBypassSupportedFlag,ApprovalOverrideSupportedFlag,ApprovalDisabledValue,IsParallelTransactionSupported,RuleFileName,IsTaskConfigSupported,IsParallelTransactionEnabled,isOverallParallelTransactionEnabled | Accept one nonblank Name equal to approval_process only when the finder returns a single record. Multiple records always require the user to choose a Process Name or ProcessId from the current returned candidates, even if one Name exactly matches the prompt. Never use chat history or a previous selection to resolve ambiguity. Match a reply only against the pending lookup candidates and require exactly one record; do not use partial or case-normalized matching. | Canonical Process Name, ProcessId, Bypass Approvals setting from ApprovalDisabledFlag, raw AsyncBypassEnabledFlag and AsyncBypassSupportedFlag for resolve_async_bypass_flags, Alert Initiator On Error setting from AlertEnabledFlag, and Archive Period setting from ArchivePeriod | Zero records: return APPROVAL_PROCESS_NOT_FOUND. Multiple records: return APPROVAL_PROCESS_AMBIGUOUS, list candidate Names and ProcessIds, and ask for a fresh choice. Stop before reporting settings or proceeding with configuration or verification; do not reuse earlier selections. |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_async_bypass_flags | An approval-options or Bypass Approvals report includes Async Bypass | Exact resolved process identity; AsyncBypassSupportedFlag and AsyncBypassEnabledFlag from the same fresh finder record | Retain the literal Boolean support flag and Boolean or explicit JSON null enabled flag without coercion. Check field presence separately so an omitted field is not treated as null. Both values must belong to the same exact process and environment. | Support/enabled flag pair, field-presence evidence, and verification status for the reporting policy | Preserve missing or inconsistent values for disclosure; do not infer a null or Boolean, require a UI check, invent a field, or select another process. |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| findByProcessName returns one exact Process Name | Continue to the approval-process scope gate. |
| Finder returns no result | Stop and return APPROVAL_PROCESS_NOT_FOUND. Do not choose a similar process. |
| Finder returns multiple records | Stop and return APPROVAL_PROCESS_AMBIGUOUS. Display Names and ProcessIds and ask the user to choose every time multiple matches result; ignore previous selections and chat history. |
| User replies to the current pending choice question | Continue only when the reply identifies exactly one displayed candidate by Process Name or ProcessId. This choice resolves only this pending lookup, never a later lookup or request. Do not rerun the lookup solely to process this reply. |
| Async Bypass reporting values are required | Use resolve_async_bypass_flags after the exact process lookup. Apply the reporting policy to the returned pair without a UI check. This local resolver consumes the finder record only and does not authorize additional Fusion calls. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_PROCESS.FIND_BY_PROCESS_NAME | decision | 2 | reference_lookup | found->APPROVAL_PROCESS.ENFORCE_SCOPE;not_found->APPROVAL_PROCESS.NOT_FOUND;ambiguous->APPROVAL_PROCESS.NOT_FOUND | APPROVAL_PROCESS.VALIDATE_INPUT | stop | approval_process is present |
