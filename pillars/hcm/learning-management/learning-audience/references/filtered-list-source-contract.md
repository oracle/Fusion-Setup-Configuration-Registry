# Filtered-list participant source contract v1

Contract ID: `learning-audience.filtered-list-source.v1`.

`ListId` maps directly to participantCriteria `sourceId`, as a decimal string.
Worker-assignment lists use `ORA_HCM_LIST`, finder scope Subscriber `LEARNING`
and ObjectName `WORKER_ASSIGNMENT_EXTRACT`. Learning-record lists use
`ORA_LEARNING_RECORD_LIST`, scope `LEARNING_AUDIENCE` / `LEARNING_RECORDS`.
Lists are not supported for managers. Name and derived Rule Name are intake
provenance; do not emit an invented rule-name REST attribute.

## Declared preparation route

After target identity and privileges are checked, inspect target hcmLists
metadata through the existing Core REST client; require the collection path,
findByWord finder and required response fields. Use only the target-observed
`/hcmRestApi/resources/<version>/hcmLists` or
`/hcmRestApi/rest/<runtime-context>/hcmLists` path. Never guess a path/version
or substitute another service after a failed read. SharedFilteredListReads
continues to verify origin and environment against the selected properties.

Call `filtered_list_lookup.resolve(intake, reader.get, target=target)`.
It requires complete pagination, one exact trimmed name in the proper scope,
Active Y and a lossless decimal ListId. It returns input-bound, target-bound,
timestamped list identity plus the source contract mapping automatically.
Call `prepare_criterion(item, evidence, target=target)` for Changes workbook
references; user_group_changes invokes it automatically. Evidence expires after
30 minutes and a supplied sourceId differing from ListId is rejected.

For new groups, call `prepare_intake_children(intake, resolved_members,
target=target, filtered_list_evidence=list_resolution)`. This combines the
shared list preparation with independently resolved people and Analysis,
retaining row_ref/parent_ref and accounting for each input exactly once. Then
use the normal prepare_groups/prepare_group_workbooks step.

This semantic contract replaces requests for a new independent mapping proof
on every run. It does not replace active-list identity checks, current loader
schema, registration, opaque parent key, duplicate detection, input accounting,
immutable Core preview/approval, Data Loader execution or post-load readback.
Creating or modifying filtered-list definitions remains unsupported here.
