# FSM saved-settings readback

Use `ptcs.fsm-saved-settings-readback` only when the user selects a saved-settings
check for one imported section. This is separate from the GET-only diagnostic,
empty-template download, candidate validation and import-status check. The
local comparator never contacts Fusion, writes files, or starts an export.

## Guided sequence and approval

1. Before submission, explain which requested settings the public LOVs cannot
   verify: active state, field presentation, and (Person only) subscriber
   assignment and `SyncSectionPropFlag`. Model profiles do not support
   subscribers; their candidate must pass closure validation with zero subscriber
   rows, without a subscriber selection or synchronization question.
   Confirm that the candidate fits the comparator's
   supported section graph. Unsupported populated CSV members require a
   separately supported verifier; do not promise full coverage.
2. Keep the normal immutable candidate, Task Hook and Core Data Loader approval
   gates. After accepted submission, automatically monitor the same request
   every 30 seconds for up to 1800 seconds, announcing the limit and stop option.
   An explicit submission-only request ends with Core's unchanged receipt; a
   standalone status request gets one snapshot. Preserve user overrides across
   approval without another monitoring question. Follow [status continuation](status-continuation.md)
   through the existing Core status operations; never repeat the upload.
3. Run the local FSM outcome inspector specified in Status Continuation and
   require confirmed successful import of the exact candidate in the exact
   target environment, including inspection of the applicable detailed FSM log.
   An accepted request, aggregate `Succeeded`, completion flag, zero error count
   or local package check is not proof that the requested section was created.
   Missing-parent messages, skipped required rows or zero processed objects for
   a nonempty creation block successful-import evidence; unavailable logs leave
   the business result unverified. Preserve partial results and diagnose without
   resubmitting. Do not begin the saved-settings success-verification sequence
   for a failed or unverified import.
4. Reuse an earlier explicit saved-settings verification request; do not ask the
   user to approve that intent again. If verification was not requested,
   state that saved settings remain unverified and finish without an optional
   follow-up question. For requested verification, include its required
   download in the single approval below; do not add a preparatory question.
5. Select the existing current-data export route in this skill and
   `shared.setup-export.task-level-export`. Complete its environment, task,
   privilege, catalog, scope, destination and approval gates. Explain which
   saved Profile Types settings must be downloaded from the selected environment
   to verify the requested section, including any other sections in scope.
   Keep task codes, mode flags, technical criteria and destination binding
   internal; obtain explicit approval
   immediately before process creation. Never invent single-section filters,
   silently broaden scope, or use this export to check creation duplicates.
6. The export must start strictly after that import succeeded. Download the
   unchanged archive only through the shared workflow; require explicit export
   success, task identity, hash and safe persistence. On timeout, offer the
   existing status-now/bounded-poll/later choices. Do not resubmit automatically.
7. Compare locally with the exact imported candidate and workflow provenance.
   Report matches, differences and remaining limitations. Do not update,
   re-import or repair the section automatically. A difference needs a new
   supported, separately approved change workflow; this skill's create-only
   route does not become an update route.

## Local comparison

```text
python3 scripts/verify_fsm_section_readback.py \
  --candidate-zip <exact-imported-candidate.zip> \
  --readback-zip <fresh-current-data-export.zip> \
  --environment <exact-environment-alias> \
  --evidence <sanitized-workflow-evidence.json>
```

Use only the exact previously validated builder candidate approved and imported
through Core Data Loader. The comparator does not replace native archive or
pre-import provider validation. Only one candidate section is supported. The comparison uses portable profile,
content-type-context and section-context keys, then stable property,
translation and subscriber identities. It compares native CSV values without
converting blank into No: `SyncSectionPropFlag=N` must read back as `N`.
Subscriber catalog presence or subscriber-property rows never substitute for
the section's `ORA_HRT_PROFILE_TYPE_CONTENT_SOURCE.csv` assignment.

The comparator can inspect a historical candidate whose owning-profile CSV is
header-only: it validates seeded profile identity from section keys and reports
owner-field comparison as not requested. That local comparison capability is
not evidence that Fusion accepts such a package, and must not bypass the
current package/submission gates or a missing-parent import failure. Candidates
with a populated owner row require that row and its saved-value comparison;
do not use historical section-only behavior to conceal a missing owner readback.

Unrelated exported sections are not displayed or compared. Missing expected
rows/columns, changed nontechnical native header sets, duplicate scoped identities, extra scoped rows, mismatching
values, unsupported populated members and unsafe/malformed ZIPs cannot produce
verified success. Surrogate IDs are not business match keys. Known provider
normalization may cause a conservative difference; never invent an equivalence
or discard a difference just to obtain a match. This check does not prove
employee visibility/security, effective scheduling, global synchronization,
or a model parent's current eligibility.

## Provenance contract

The optional evidence JSON uses schema version `1` with these required fields:

- Top level: `schema_version`, `task_code`, `environment`, `candidate_sha256`,
  `readback_sha256`, `import`, `export`.
- Both operation objects: exact `environment`, `task_code`, `status=SUCCEEDED`,
  `operation_id`, `id_type`, `artifact_sha256`, `completed_at`, `evidence_ref`.
  Import `id_type` is `RequestId` or `ProcessId` as actually returned by the
  selected adapter; export uses `ProcessId`. Never substitute one ID for another.
- Export additionally requires `template_only=false` and `initiated_at`.
  Timestamps are timezone-qualified ISO 8601. Export initiation must be after
  import completion, and export completion cannot precede its initiation.

Build this evidence only from the actual Core Data Loader and shared export
records: normalize import status to `SUCCEEDED` only after the owning adapter's
success and the required detailed-log inspection both support successful
processing of the requested creation. A raw success label with skipped required
rows, a missing parent, zero processed creation objects or unavailable logs
cannot supply successful-import provenance. Normalize export status only when
its owning adapter confirms success. Do not ask the PM to attest success,
fabricate IDs/timestamps, or use the candidate/empty template as downloaded
readback. Both archive hashes must
match the exact files and differ from each other. Environment/task bindings
must match independently for both operations. Evidence references identify
trusted workflow records; the comparator never dereferences arbitrary paths or
URLs. Its validation proves consistency of supplied evidence, not authenticity
of user-authored JSON. If those records cannot be trusted, omit evidence and
report the comparison as unverified.

`status=verified` and exit 0 require matching supported settings **and** valid
trusted provenance. Without evidence, a local match is `unverified` (exit 1),
never proof of saved state. Inconsistent or stale provenance also stays
`unverified` unless the local comparison differs. Differences return `differs`
(exit 1); malformed input/evidence JSON or unsupported comparison returns
`blocked` (exit 2).
`saved_state_verified` must remain false for every non-verified result.

## Data handling

Keep sensitive archives in the approved local location selected by the export
workflow; never put raw customer configuration in tracked files or project
diagnostics. Persist only sanitized statuses, field/member names, counts,
hashes, operation bindings and safe evidence references when continuity is
needed. The comparator prints no actual field values and changes neither ZIP.
Its report is a snapshot of the exported state, not a guarantee against later
configuration changes or approval to resume a model creation automatically.
