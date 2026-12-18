# Performance Templates Read-only REST Execution

## Execution policy

Performance Template creation and updates use a validated FSM CSV archive through
`core.data-loader`. This applies to the root and all template-owned child records. REST writes are disabled; there is no approval
or explicit-request exception. If FSM cannot express the effect, record an
execution-route blocker and stop instead of switching to REST or browser edits.
FSM omission does not delete existing rows.

The same restriction covers related document types, Section Definitions,
performance roles and review periods in `related_fixture_rest.py`. Route their
creation/updates through their owning setup task's validated FSM import workflow.
Core authentication, FSM export/import, and ESS monitoring remain available
under their own contracts; no template resource CRUD is permitted. Other prerequisite
categories are handed to their owning skills and supported routes as declared in
[Dependency orchestration](../SKILL.md#dependency-orchestration); they are never
created by either template adapter.

## Allowed reads

The machine-readable authority is `ora_rest_execution.json`.
Use `scripts/performance_template_rest.py` with Python 3.10 or newer for:

- Collection GET and item GET in all twelve declared template/child contexts,
  only when the target Describe declares that read action.
- Root `getFastFormulaList` and `findByAdvancedSearchQuery` read-only POST actions.
  Advanced-search sort accepts only Name, DateFrom or DateTo with asc/desc order.

`related_fixture_rest.py` supports only declared metadata, reference lookup/list,
setup-item GET, duplicate-probe operations, and `profile_capability` as described above. Fetch all lookup pages and require
one exact eligible match when resolving a reference. Use the
[UI Date Selection Contract](ora_reference_lookups.md#ui-date-selection-contract)
for route-specific template dates and the distinct period document-type lookup.

POST is not permission to create: only the named template read-only actions are
allowlisted by that adapter. The related adapter separately permits only the fixed
no-input `isProfileV2Enabled` capability action after fresh target Describe validation. Standard create/update/delete, upsert, section_upsert,
atomic_role_delete, duplicatePerformanceTemplate, deletePerformanceTemplate and
submitEssRequestForTemplate are rejected before authentication and dispatch.

## Preview and execution

`preview` is offline. It binds the exact environment, method, relative path,
query, headers, body, target Describe digest and contract digest. Reads require
no mutation approval. `execute` revalidates the read-only operation, exact route,
method, headers and preview digests before acquiring OAuth or making one request
through the shared client's `request_bytes` primitive.

Saved mutation previews and approvals cannot be replayed. Relabeling a write as
`mutation: false`, changing its HTTP method/path/headers, or supplying a fresh
approval does not bypass the read-only allowlist. The legacy `--approval` option
is accepted for compatibility and cannot authorize a REST write.

Every read includes REST-Framework-Version: 9. GET uses the resource item media
type; the two read-only actions use the ADF action media type. Preserve exact
parent/child identities and use the declared scalar or composite item key.

## Import and verification

Prepare the complete final FSM parent/child graph, validate setup data and
references, run the task CSV validator and offering foreign-key gate against
the exact final archive, then use `core.data-loader` and its approval workflow.
After terminal import success, use fresh declared reads or exports to compare
all requested fields and preserved parent/child state. Do not claim success from
submission alone. Report unsupported deletion/effects as blockers rather than
claiming that missing CSV rows removed them.
