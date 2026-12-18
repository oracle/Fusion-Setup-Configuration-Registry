# Learning Path section deletion guidance

## Target-specific readiness

Section deletion uses Data Loader only. Read-only REST establishes exact target
identity and verifies results; it does not authorize a direct mutation.
Routine execution uses published Fusion metadata. Use current Fusion published
metadata, the generated child template and same-target operation evidence, not a
previous environment's successful load, as mapping evidence. Require the child
DELETE capability, parent/section keys, `effectiveOf`, and `RestAction`.
Follow [child registration checks](../ora-resource/ora_input_validation.md#child-update-and-delete-registration).

Use returned item links to confirm the section's number/ID mapping. A numeric
surrogate does not prove that the REST item URL accepts a numeric key. Verify
registered URL placeholders against the same row's available attributes and
ancestor mappings. Any transport-only attribute must survive publication and
attribute refresh, appear in the generated template, and have verified payload
exclusion. Do not replace genuine surrogate identities to retain a URL field.
An activity URL needs its own full path/section/activity ancestry; section
readiness does not establish activity-removal support.

Use operation-specific access evidence and the bounded section-delete assessment
in `learning_path_section_delete.py`. For a current verified operator with a
packaged all-catalog-items read role, complete SCIM evidence and current loader
metadata, missing child-delete grant mapping may be disclosed as assessed,
with `grantsVerified=false`. This does not extend activation grants to deletion.
Supplied audits, explicit denials, incomplete identity/role evidence and failed
safety checks cannot use this assessment. Other operations are unaffected.
Retain the zero-impact and graph checks; Fusion enforces the operation and
cleanup is verified afterward. Do not promise cascading cleanup from metadata
alone or change section status to force deletion.

Use one final Data Loader approval. Do not ask for a separate waiver merely
because the bounded permission assessment is unverified or because no archive
exists before approval. The final validator uses the live captured records for
section deletion. Disclose assessed permissions in the final preview context;
actual validation failures remain blockers.

## Data Loader section deletion

1. Bind the request to the active project, configured environment, exact path
   and section numbers/IDs. Read `@context.links` (or top-level `links`) and
   follow the path's section collection and exact section self link. Snapshot
   the complete section/activity graph and referenced catalog identities in
   memory. Require at least one section to remain, no surviving predecessor
   references to removed items, zero reported learner/enrollment counts, and
   empty where-used/change-request collections for this narrow attempt.
2. Resolve current `learningPaths` loader metadata. Require the section component
   to support DELETE and expose its parent/section keys, `effectiveOf`, and
   `RestAction`. Prepare an XLSX with an empty root sheet and one populated
   `activitySections` row identifying the existing parent and section, with
   `RestAction=DELETE` and `effectiveOf=RangeMode=DELETE_CHANGES`. Preserve all
   unspecified sections and omit activity deletion rows. Let Core validate and
   serialize the source; never inject HTTP headers or hand-edit DAT.
3. Start the Learning import launcher into the live `core.data-loader` session.
   Evaluate its captured records through Task Hook. Preserve exact identity,
   graph/impact and source/schema checks. Bind `capture_fingerprint` and the
   task's final-artifact proof to those live records; call `catalog_preflight.assess`
   with `captured_records`. Require one exact child DELETE and no parent rows.
   Core omits an empty root sheet from XLSX captures; accept that canonical
   omission. If the root is retained, require only its learningItemNumber header
   and no rows. Reject extra or duplicate components. Validate the child DELETE
   shape checked by `learning_path_section_delete.validate_capture`.
   Complete every `section_delete_safety` owner check from current reads and
   published registration, including exact identities, a remaining section,
   surviving predecessor integrity, zero learner/enrollment counts, empty usage
   and change requests, and preserved catalog identities. Assignment-impact
   validation is mandatory even when its scope flag is omitted or false.
   Do not use `--waive-task-readiness` for this supported flow or label assessed
   grants as verified. Advanced server cleanup remains an
   outcome to verify, not a precondition requiring a speculative guarantee.
4. Present Core's final preview and obtain its separate load approval. Submit
   only through that same live loader session. Do not upload or initiate twice,
   replay an uncertain request, or substitute a direct REST DELETE. Monitor and
   retrieve row/object errors through the declared Learning/Core status workflow.
5. On success, GET the path graph and target section again. Verify section and
   activity-association removal, unchanged remaining graph/lifecycle, and
   continued existence of referenced catalog items. A successful load alone
   is accepted but unverified. Partial cleanup or missing readback is incomplete;
   report it without another mutation. A loader URL/header rejection is evidence
   for a registration/adapter correction, not permission to switch routes.

## Diagnosing a rejected or incomplete load

Retrieve terminal object/row diagnostics and read back the exact target before
proposing a correction. A `Not Found` error can indicate a URL/key mismatch;
it does not by itself prove the attempted URL or a permission failure. A
date-effective deletion error requires checking the registered child control
mapping; do not inject HTTP headers or switch to direct REST.

Report any surviving section/association, changed remaining graph, or missing
referenced catalog item as incomplete verification. Do not automatically retry
an uncertain write. Revalidate refreshed metadata and obtain the existing
exact-artifact approval for a corrected submission. Publication or Update
Attributes success alone does not establish mutation success.
