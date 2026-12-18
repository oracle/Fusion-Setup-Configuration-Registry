# Typed contributor intake and qualification gaps

Use `scripts/cap_criteria_intake.py` before selecting a contributor workflow for
reviewed conversational criteria. This is private, local planning, not an executor
or a natural-language parser. Workbook integration remains a separate delivery.

Call `plan` with `version: "1"` and 1..50 `criteria` rows. Every row has a unique
`row_ref`, explicit existing `cap_number`, `type`, `selector` (kind/value), and
`source` (kind conversation/file and reference). Preserve exact text and leading
zeros. Do not infer type from a label, turn names into IDs, or discard blocked
rows. New CAPs must first reach verified creation and then acquire their actual
CAP number; no generated association or positional zip of unrelated results.

Supported planning types and selectors:

| Type | Selectors | Execution readiness |
| --- | --- | --- |
| individual | person_id, person_number, full_name, partial_name | Existing direct-person preflight |
| individual | work_email | Resolver gap |
| person_number_file, work_email_file | private_file | Native attachment route gap |
| worker_assignment_filter, learning_assignment_filter | name, number, id | CAP-specific qualification gap |
| analysis_report | name, path, id | CAP-specific qualification gap |
| manager_hierarchy, directs | person_id, person_number, full_name | CAP-specific qualification gap |
| user_group | name, number, id | CAP-specific qualification gap |

These selector labels record requested intent, not assertions that the target
provides a name/number finder for each type. `write_eligible` is always false.
For individual rows with a route, construct the existing direct-person request
using that row's CAP number and exact selector, then follow
[direct-person contributors](direct-person-contributors.md) for current target,
person resolution, privileges, duplicate checks, preparation and exact approval.
Intake is not evidence for those checks. Partial names still require selection.

For a mixed request, retain every row and report partial readiness. Do not execute
an implicitly reduced request. Present any supported subset as a concrete separate
preview before its owning workflow approval. Native person-number files must not
be converted into individual-person criteria without an explicit request for that
changed behavior; the existing [CSV intake](csv-contributor-intake.md) contract
owns that separately selected route.

Keep plans and source references private and ephemeral. Only `summarize(plan)` is
suitable for project persistence; it contains type counts, readiness counts and
status, without names, IDs, paths, input excerpts or people.

## Evidence and next qualification

Live UI inspection on 2026-11-03 confirmed User group under Add by Criteria
and successful lookup of the reported group. The UI also exposed both filtered
lists, Analysis report criteria, Hierarchy manager and Directs. This confirms
UI availability, not successful save, API mapping or effective contributors.
The local UI snapshot below is older and incomplete relative to that deployment;
do not describe its three choices as the current product's complete capability.
For the group execution gap, follow [User group qualification](user-group-qualification.md).

The local CAP UI snapshot's `catalog-administration-profile-details-page.json`
`sourceTypeArray` lists ORA_PERSON, ORA_PERSON_LIST, ORA_PERSON_EMAIL_LIST.
Its `saveContributorsChain.js` links non-person criteria to attachment
`AsyncTrackerId`; a path or person ID is not a substitute for that identifier.
Backend `LearningCatalogAdminProfilesCriteriaVO.xml` includes display-name cases
for ORA_HCM_LIST, ORA_LEARNING_RECORD_LIST and ORA_ANALYSIS. This shared backend
support alone does not establish a CAP UI feature or a working target write route.
Neither snapshot is current-target deployment certification.

Before enabling native files, qualify the shared upload adapter, input format,
attachment lifecycle/linkage, current metadata, approval scope, failure recovery
and criterion/member readback. Before enabling filters/reports/hierarchy/groups,
obtain current CAP-specific product evidence and then qualify the resolver,
sourceType/sourceId mapping, declared client, payload, processing and readback.
Do not borrow another Learning object's source codes or bypass missing steps with
browser actions or raw REST. Record the workflow gap and stop dependent execution.
