# Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| approval_process is missing or blank | Return APPROVAL_PROCESS_REQUIRED: Specify an approval process name. Stop before configuring approval options. |
| findByProcessName returns no exact Process Name | Return APPROVAL_PROCESS_NOT_FOUND: The specified approval process is not returned by the Approval Options REST finder. Stop before reporting or configuring approval options. |
| findByProcessName returns multiple records | Return APPROVAL_PROCESS_AMBIGUOUS. List the current candidate Process Names and ProcessIds and ask the user to choose a name or ID. Stop before reporting settings, configuring options, or continuing verification. Do not use chat history or a selection from an earlier lookup or request. |
| Data Loader reports success or that an archive-period mutation was initiated | Perform an exact read check through findByProcessName for the selected Process Name and compare ArchivePeriod with the approved requested value before reporting that the change took effect. |
| The post-Data-Loader read check does not match the approved archive period | Report the requested change as not yet verified, with the submitted Data Loader request ID and last observed archive period. Do not infer load failure from an immediate mismatch. Stop without another mutation; inspect load status or errors only on a user-requested follow-up through core.data-loader. Any later corrective load requires fresh Data Loader validation and approval. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Approval process is missing, absent, or ambiguous | Do not configure an option, guess a process, use a similar Process Name, or create an approval process. |
| Configured Data Loader business object is unavailable or does not match archiveTransactions | Do not substitute another business object. Stop and report the routing gap. |
| A Data Loader request has been submitted for the archive-period change | Do not submit any manual REST write, manual retry, or direct fallback for that change, and do not request approval for such a fallback. This remains prohibited when readback differs or a fallback was previously approved. Read-only verification is allowed; any later corrective load must use the Data Loader workflow. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APPROVAL_PROCESS.MISSING | step | 4 | error_handler | disclosed->RETURN_ISSUES | none | stop | approval_process is missing or blank |
| APPROVAL_PROCESS.NOT_FOUND | step | 5 | error_handler | disclosed->RETURN_ISSUES | none | stop | Lookup has no exact result or multiple records requiring a fresh user choice; disclose the corresponding NOT_FOUND or AMBIGUOUS code |
| APPROVAL_PROCESS.DONE | terminal | 6 | terminal | none | APPROVAL_PROCESS.ENFORCE_SCOPE | stop | Approval process scope gate passed |
| RETURN_ISSUES | terminal | 7 | terminal | none | none | stop | Error disclosure complete |
