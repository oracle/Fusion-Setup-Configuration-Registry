# Remove an Absence Category association with ZAP

## Scope and evidence

This task-owned route removes **all effective-dated slices of one existing
category/type association**. The category, its other associations and the
underlying absence type are outside the mutation. It does not send a parent
PATCH, a Data Loader DAT, a batch request or `DELETE_CHANGES`.

Bug 40183684 reported Not Found for the registered scalar-ID Data Loader
association DELETE. Source inspection indicates that the loader's generic
child path can omit date-key components; the exact emitted failing URI was
not captured, so that server-side cause remains probable. Changing numeric
DAT IDs to composite strings or dropping dates is not a demonstrated fix.

The 27A Redwood `manage-absence-categories-page.js` source at revision
`c963c7f76c89ee560c5cf107b433b0a7086aca2b` constructs a parent `ID,date` and
association `ID,start,end` path in `createCorrectPayload` and
`createUpdatePayload`. Its mode is `DELETE_CHANGES`, which this route does
not substitute for ZAP. The standard resource item GET with these dated keys
and `REST-Framework-Version: 9` returned HTTP 200 in test-environment
verification; scalar child GET returned 404. The Redwood delete confirmation
was cancelled during that initial inspection. A later 27A single-slice test
returned HTTP 204 for queryless ZAP. Complete exported history and dated reads
confirmed the target association absent with the captured category and sibling
association unchanged; the underlying types' checked LOV values were unchanged.
**Live multi-slice ZAP remains unverified.**

The 27A fresh-fixture retest of bug 40183684 returned HTTP 400 when the DELETE
included `effectiveDate`: "URL request parameter effectiveDate cannot be used
in this context." Keep that query parameter on the identity GETs only. The
DELETE uses the returned dated path keys and `Effective-Of: RangeMode=ZAP`,
with an empty query and a null body. This resolved the observed parameter
rejection in the single-slice test. Every execution still requires its own
complete-history readback before success can be reported.

Source reference: 27A Redwood category page.
This is release-specific evidence; a different or unsupported target contract
must stop at the read-only resolution gate.

## Reuse boundaries

| Existing capability | Use in this route |
|---|---|
| `core/fusion-api/rest-api-client/scripts/rest_client_common.py` and `trusted_http.py` | Reuse OAuth, one-shot HTTP, destination enforcement and HTTPS origin validation/normalization. The task adapter supplies only association identity and scope. |
| `absence/scripts/prepare_absence_source.py`, `absence_task_contracts.py` and `absence_source_io.py` | Retain these for registered DAT preparation. They do not execute dated REST item deletion; composite keys remain separate from numeric DAT identifiers. |
| `absences-additional/absence-certifications/scripts/resolve_certification_delete_record.py` | Keep its certification-specific physical-row DELETE_CHANGES contract separate. It does not implement category-association full-history ZAP. |
| Existing Absence Categories tests | Extend the task contract tests; the adapter's behavior tests use the task's existing tests directory. |

The task-local script and reference follow the existing nested task layout.
Do not introduce a second HTTP/authentication service or duplicate a domain
resolver when the repository already provides the same operation and contract.

## Required workflow

1. Use the selected implementation project and active Run Book. Verify task
   identity `ORA_ANC_MANAGE_ABSENCE_CATEGORIES`, configured environment and
   principal, catalog support and the configured Site profile prerequisite.
   Verify the principal's authorized Absence Categories maintenance access
   using the project's privilege evidence; successful GET alone is insufficient.
2. Resolve one exact category and existing association. Obtain complete
   effective-dated association history through the declared task-level export.
   Resolve the returned framework-9 keys through the task's read-only resolver.
   Read every collection page and reconcile it with the export. If the export
   cannot establish complete history, stop with a catalog/input blocker; a
   dated collection or a caller's completeness flag alone is insufficient.
3. Capture the normalized snapshot below in the project artifacts directory.
   Retain raw export/read provenance locally under that project, subject to
   its data-handling policy; do not commit tenant data. Obtain explicit intent
   to remove the selected association's **entire history**, then run `prepare`.
4. Follow the association-ZAP graph to `AC.DONE_ASSOCIATION_ZAP_READY`. Check
   history, identity, profile, access and scope evidence before presenting
   the immutable preview. Show the exact environment and principal, category
   and type, all removed slices, other associations retained, method, full URL
   including query, headers, null body and request SHA-256.
5. **Immediately before execution**, obtain explicit approval of this exact
   preview and full-history effect. Record the approval reference. A prior
   Data Loader, profile, plan or different-mode approval does not qualify.
   Refresh the complete snapshot after a delay; material drift invalidates
   approval. The executor requires a fresh capture within 15 minutes, matching
   approved state, and rechecks the parent and selected child immediately
   before its single DELETE. No automatic mutation retry, including 401/403.
   Preview schema version 2 binds the identity GETs' `lookup_query` separately
   from the DELETE's empty `request.query`. Version-1 previews are invalid for
   this executor; prepare and approve the changed request rather than reusing
   an earlier approval.
6. Submit once with `execute` through the existing core OAuth and
   `request_bytes` transport. Use a unique execution-result path. A durable
   pending journal precedes DELETE; an existing journal blocks replay. A 2xx
   response means `submitted_requires_readback`, not success. Auth, transport,
   business-rule and persistence failures stop the run. Preserve the status
   and safe core diagnostic in the project; never persist a token or raw
   credential-bearing error. Reconcile any uncertain attempt through reads
   before proposing a new, separately approved attempt.
7. Refresh complete history after the execution finishes, using the same
   resolver and export route. Run `validate-readback` with the execution
   record. Require every target-ID slice absent, the captured parent fields
   unchanged and every other association slice unchanged. A 404 for the old
   item or a view on today's date alone cannot establish full-history removal.
   Report the validation result, environment, request hash, approval reference
   and safe next action; register artifacts and update Run Book/project state
   and the project's token-usage log. Do not claim verified success on a
   failed/incomplete readback or silently replay the request.

If the executor was interrupted with a `pending` journal, first establish that
it has stopped, then capture fresh complete history. `validate-readback` can
reconcile that journal without another DELETE. Keep the original journal and
report that the acknowledgement was unavailable.

The adapter is specific to this task. HTTP origin checks, OAuth, token storage
and transport remain in `core.fusion-api.rest-api-client`; the adapter calls
its one-shot primitive rather than the generic CLI's authentication retry loop.
Do not edit core services or the loader registration for this workaround.

The adapter's transport boundary accepts only the exact dated parent/association
identity GETs and the dated association DELETE. It validates real ISO dates,
the lookup date's inclusion in the selected child slice, framework-9 headers,
and the queryless `RangeMode=ZAP` request before requesting or reusing a token.
Parent DELETEs, alternate children, path suffixes, encoded keys and other modes
are rejected. Both identity GETs must return HTTP 200 before DELETE is attempted.

## Snapshot and commands

The snapshot is a normalized join of authoritative export/history evidence
and dated GET responses. `history_complete: true` records a completed evidence
check by the selected workflow; the script cannot prove an export's coverage.

| Field | Contract |
|---|---|
| `environment`, `origin` | Exact configured environment name and HTTPS service origin; execution checks both against core properties |
| `captured_at` | Timezone-qualified ISO timestamp of the latest complete capture |
| `history_complete`, `history_evidence` | Verified full-history coverage and the local evidence artifact reference; never infer coverage from `hasMore=false` on a dated collection |
| `parent` | AbsenceCategoryId, Name, Status, LegislationCode, EffectiveStartDate, EffectiveEndDate and returned `@context.key` containing `ID,lookupDate` |
| `associations` | All historical slices for this category, each with AbsenceTypeCateId, AbsenceTypeId, Status, EffectiveStartDate, EffectiveEndDate and returned `@context.key` containing `ID,start,end` |

Preserve numeric identifiers separately from REST keys. The parent key's date
is the returned lookup context, which may differ from its physical start date.
The selected lookup context must cover both parent and selected child slice.
Inactive historical associations remain valid removal targets. The readback
compares the listed parent fields and full normalized association history;
it does not claim an audit of uncollected flexfields or other parent history.
See the synthetic multi-slice fixture in `tests/test_association_delete.py`.

Run from the repository root. Paths below are placeholders for the selected
project's artifacts; actual files must already contain verified evidence.

```sh
python3 pillars/hcm/workforce-absence-management/absence/absence-categories/scripts/association_delete.py prepare \
  --snapshot project/<project_id>/artifacts/<run>/before.json \
  --association-key '<returned-ID,start,end>' --destructive-intent \
  --output project/<project_id>/artifacts/<run>/preview.json

python3 pillars/hcm/workforce-absence-management/absence/absence-categories/scripts/association_delete.py execute \
  --plan project/<project_id>/artifacts/<run>/preview.json \
  --fresh-snapshot project/<project_id>/artifacts/<run>/fresh-before.json \
  --approved-sha256 '<approved preview SHA-256>' --approval-ref '<exact approval record>' \
  --properties core/auth/fusionEnv.properties \
  --output project/<project_id>/artifacts/<run>/execution.json

python3 pillars/hcm/workforce-absence-management/absence/absence-categories/scripts/association_delete.py validate-readback \
  --plan project/<project_id>/artifacts/<run>/preview.json \
  --execution-result project/<project_id>/artifacts/<run>/execution.json \
  --after project/<project_id>/artifacts/<run>/after.json \
  --output project/<project_id>/artifacts/<run>/validation.json
```

`prepare` and `validate-readback` perform no external calls. `execute` has
side effects and is permitted only at step 6 after the exact approval gate.
Errors return nonzero; a failed/uncertain record is retained. Do not delete or
rename an execution journal to rerun an attempt.

All CLI inputs and outputs must belong to the same project. Artifact paths
reject traversal, symlinks and Windows junction/reparse points, and input or
journal files must be regular single-link files. Initial outputs use exclusive
creation; journal transitions use an atomic replacement after checking the
existing journal. POSIX files are created with mode `0600`; on Windows the
project's access controls continue to apply. Directory-handle runtimes also
pin parent directories with no-follow opens. The portable fallback repeats
canonical-path, reparse-point and file-identity checks around IO; it does not
claim protection against concurrent hostile filesystem changes. Use the
user-controlled project workspace on either platform.

Executable helpers come only from the running FSCR installation's core paths,
independently of the working directory or properties-file location. Conflicting
cached helpers are rejected. The client pins the selected environment and
complete profile before acquiring or reusing a token; a changed client, scope,
origin or environment requires a fresh invocation and approval workflow.
