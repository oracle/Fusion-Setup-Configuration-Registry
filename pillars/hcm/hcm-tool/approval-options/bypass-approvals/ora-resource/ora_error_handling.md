# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| approval_process is missing or blank | Return APPROVAL_PROCESS_REQUIRED: Specify an approval process name. Stop before configuring approval options. |
| findByProcessName returns no exact Process Name | Return APPROVAL_PROCESS_NOT_FOUND: The specified approval process is not returned by the Approval Options REST finder. Stop before reporting or configuring approval options. |
| findByProcessName returns multiple records | Return APPROVAL_PROCESS_AMBIGUOUS. List the current candidate Process Names and ProcessIds and ask the user to choose a name or ID. Stop before reporting settings, configuring options, or continuing verification. Do not use chat history or a selection from an earlier lookup or request. |
| regular and asynchronous bypass are both enabled, or the requested mode leaves the other option enabled | Return BYPASS_OPTION_CONFLICT: Regular Bypass Approvals and Asynchronous Bypass Approvals are mutually exclusive. Disable one before enabling the other. Stop before configuring approval options. |
| Data Loader reports success or that a bypass mutation was initiated | Perform an exact read check through findByProcessName for the selected Process Name and compare ApprovalDisabledFlag and AsyncBypassEnabledFlag with the approved requested values before reporting that the change took effect. |
| The post-Data-Loader read check does not match the approved bypass values | Report the requested change as not yet verified, with the submitted Data Loader request ID and last observed bypass values. Do not infer load failure from an immediate mismatch. Stop without another mutation; inspect load status or errors only on a user-requested follow-up through core.data-loader. Any later corrective load requires fresh Data Loader validation and approval. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval process is missing, absent, or ambiguous | Do not configure an option, guess a process, use a similar Process Name, or create an approval process. |
| Bypass mode is conflicting or unspecified | Do not enable regular and asynchronous bypass approvals together or infer the requested bypass mode. |
| Configured Data Loader business object is unavailable or does not match bypassApprovalsCases | Do not substitute another business object. Stop and report the routing gap. |
| A Data Loader request has been submitted for the bypass change | Do not submit any manual REST write, manual retry, or direct fallback for that change, and do not request approval for such a fallback. This remains prohibited when readback differs or a fallback was previously approved. Read-only verification is allowed; any later corrective load must use the Data Loader workflow. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_PROCESS.MISSING | step | 5 | error_handler | disclosed->RETURN_ISSUES | none | stop | approval_process is missing or blank |
| APPROVAL_PROCESS.NOT_FOUND | step | 6 | error_handler | disclosed->RETURN_ISSUES | none | stop | Lookup has no exact result or multiple records requiring a fresh user choice; disclose the corresponding NOT_FOUND or AMBIGUOUS code |
| BYPASS_OPTION.CONFLICT | step | 7 | error_handler | disclosed->RETURN_ISSUES | none | stop | Regular and asynchronous bypass options conflict |
| APPROVAL_PROCESS.DONE | terminal | 8 | terminal | none | BYPASS_OPTION.ENFORCE_EXCLUSIVITY | stop | Approval process and bypass mode gates passed |
| RETURN_ISSUES | terminal | 9 | terminal | none | none | stop | Error disclosure complete |
