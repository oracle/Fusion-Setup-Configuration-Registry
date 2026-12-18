# Job Mapping Defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Three jobs and job sets | No business default | A genuinely unknown business choice is absent, blank or null | No; collect only the missing choice; a requested retained edit value follows the saved-value rule below | |
| To Job | Explicit verified selected To Job; compare with any established shared target | CSV create or update, including a relationship the UI could derive | No; a conflict is held rather than silently replacing the request | resolve_job_mapping_baseline |
| Three portable job codes and paired set codes | Resolved selected target reference values | Building each complete native row | No; derive only from the exact resolved identities | resolve_job_mapping_jobs |
| Six source job-version dates | Actual verified current job-version start/end values, serialized as YYYY/MM/DD | Building each complete native row | No requester-supplied migration date override | resolve_job_mapping_jobs |
| Retained edit choice and expected current pair | Obtain the saved job pair and retained desired choice through the baseline resolver, then independently resolve them before materializing the complete helper request | Business request changes only one job or omits known current values | Never override an explicit expected-current value or infer blank/null clearing; no omitted native cells | resolve_job_mapping_baseline |
| System effective context | Use populated baseline row SysEffectiveDate, or the calendar date of the completed zero-row FSM baseline ProcessDate as YYYY/MM/DD | Preparing all changed native rows from the same current bound originals | No; require the bound complete data export; missing, malformed, duplicate or conflicting owner date evidence holds preparation | resolve_job_mapping_native_context |

The mapping itself has no user-managed effective-date field. Date values in a
native row do not establish historical/future mapping eligibility or a change
to an HCM job definition. An accepted native blank To Job code on an existing
key does not define creation defaulting or clearing for this scope.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJM.DEFAULTS | step | 40 | apply_default | resolved->MJM.MATCH;issues->MJM.ERROR | MJM.DEPENDENCIES | stop | Resolve portable identities from established references and preserve explicit business choices; native write context is required only on the changed-row branch |
