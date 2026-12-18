# User Group Changes workbook mapping

Use `scripts/user_group_changes.py::prepare_spreadsheet` after the declared
identity, current-state and registration reads. It reads the exact private
workbook, binds its digest and source rows to resolution evidence, and returns
sparse `loader_rows`. It makes no network calls and grants no load approval.
Do not send the business-facing Changes columns directly to Core conversion.

## Intake and resolution

`user_group_intake.py read --input <private.xlsx>` returns `change_requests`,
`resolution_requests` keyed by physical row number, and filtered-list requests
compatible with `filtered_list_lookup.resolve`. Keep that output in private
runtime storage. Resolve every expanded reference through its existing owner:
people through Audience person lookup; existing lists through filtered-list
lookup; report names through the Analysis contract. Lists of person numbers or
emails expand into separate person criteria. File references use the same
explicit attachment registry as creation. Managers remain person-only.

For Participant Add, Selection Method offers Person, Person number list, Person
work email list, Worker assignments filtered list, Learning assignments filtered
list, and Analysis report criteria. Person uses Person Identifier Type and
Person; other choices use Details. Remove a non-person rule by exact Criterion
ID. Older seven-column Changes workbooks retain their person-only semantics.

Supply `prepare_spreadsheet(path, evidence, schema, target=target,
registration=registration, attachments=registered_paths)` with the current Core
`BusinessObjectSchema` and the following evidence contract:

- Envelope: `target` (origin/environment), exact workbook `source_sha256`,
  `source_ref`, `checked_at`, and `rows` keyed by physical row string.
- Each row: exact parsed `input`, `parent` with numeric learningOrganizationId,
  learningOrganizationNumber when used, and literal returned
  learningOrganizationItemKey. `snapshot` contains target, group_key, role,
  complete=true, source_ref, checked_at and all current criterion items for that
  role. Current manager rows in one group must share one baseline.
- `references` covers expanded resolution_requests in order, each with exact
  `input`. Person evidence contains the verified `person`; name selection also
  retains selected_person_id and id_verified. Analysis needs only its exact
  typed input. Filtered lists contain the matched active `list` and a generated
  `source_mapping` with sourceType, ListId, sourceId and its source_ref. Use the resolver result with its target and checked_at; the v1 source contract
  automatically supplies sourceId=ListId. Changes input bindings retain only
  sourceType, filtered_list_name and rule_name; the envelope binds workbook/row identity.
- `registration[component][POST or DELETE]`: saved/published `url` and
  `excluded_payload`, validated against the current child schema. DELETE uses
  the registered item/PATCH URL. The parent transport key remains excluded
  from the REST body and distinct from the numeric surrogate.

The adapter verifies binding and field mapping; the workflow still owns evidence
freshness, authenticity, enabled values, effective access and business readiness.
Never manufacture successful evidence merely to satisfy the adapter.

## Output and submission

| Request | Loader component and fields |
|---|---|
| Add person | managerCriteria or participantCriteria; sourceType=ORA_PERSON, resolved sourceId, RestAction=POST |
| Add Analysis | participantCriteria; sourceType=ORA_ANALYSIS, exact reportName, RestAction=POST; no sourceId |
| Add existing filtered list | participantCriteria; exact sourceType and separately verified sourceId, RestAction=POST |
| Remove participant criterion | participantCriteria; exact criteriaId, RestAction=DELETE |
| Remove manager criterion | Deferred guarded single-removal preparation, never a generic batch delete |

Every row contains the exact learningOrganizationItemKey. No root row is added.
Unexpected fields, duplicates, stale input bindings or unregistered mappings
block the proposal instead of silently dropping values.

Manager removals return `manager_plans` and `deferred_manager_removals`. Load and
verify any additions first. Before **each** removal, refresh the manager snapshot
and call `prepare_manager_removal(plan, snapshot, criteria_id, schema,
registration)`. It reuses the existing last-manager/concurrent-change guard and
returns at most one DELETE row. Do not combine separately prepared manager
removals into one load. Already-absent outcomes require readback/reconciliation,
not another delete.

Use Core's current template writer/converter to serialize returned fields,
preserving child-only rows and separating loads per parent as required by the
existing workflow. `payload_prepared` is not execution readiness. Run fresh
Task Hook and all required checks against captured rows, show the exact artifact
and eligible follow-up jobs, obtain the single load approval, then monitor,
read back and reconcile through the existing automatic continuation.


## Existing filtered-list mapping (v1)

Apply the [source-backed filtered-list contract](filtered-list-source-contract.md). It supersedes
older statements below or above that ListId-to-sourceId equivalence is unknown
or requires independent per-run proof. Resolve the unique active list on the
selected target, then map sourceId=ListId through the shared preparation helper.
Use the target-observed versioned resources or runtime hcmLists collection.
Preserve all live schema, registration, duplicate, approval and readback checks.
