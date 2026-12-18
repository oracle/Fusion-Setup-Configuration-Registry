# Private Learning Path Person and User Group audiences

## Route and scope

Use Core Data Loader for both Private visibility (`learningPaths`) and selected
Person and User Group associations (`learningItemAudiences`). This route supports Learning
Paths / ORA_SPECIALIZATION only, even though the audience resource supports other
item types. Keep Courses and Self-Paced Learning on their existing workflows.
Do not issue direct audience REST writes; reads resolve identities and verify
results. This adds catalog audience links, not learner enrollment or CAP access.

The audience BO is standalone. It produces `learningItemAudiences.xlsx` (and Core
serializes `learningItemAudiences.dat` after approval); do not put these rows in
`learningPaths.dat` or invent a nested audience component. For an explicit single
DAT creation request, follow [single-DAT creation](single-dat-creation.md); this
standalone publication does not satisfy that request by itself.

## Prepare and execute

Audiences are optional. Private visibility does not require a Person or User
Group selection. With no selections, omit this workflow, its BO dependency and
audience-specific reads. Never silently discard supplied selections.

Direct requests and spreadsheets have the same capability. For a direct request,
normalize the supplied exact reference, for example:

```python
request = learning_path_audience.normalize(
    request, "P1001", audience_type="Person", reference_kind="number")
```

For mixed selections, pass a list such as
`[{"type": "Person", "reference": {"kind": "email", "value": "learner@example.invalid"}},
{"type": "User Group", "reference": {"kind": "number", "value": "GROUP100"}}]`.
These are synthetic intake examples, not payloads or verified identities.
Person names remain one reference even when they contain a comma. Template
Person Name/Number/Email aliases must resolve to the same accessible person;
the number is a person number, not an assumed PersonId. Preserve the distinction.
Do not require a template upload or re-confirmation of supplied business choices
for a direct request. For a new path retain the selections until the parent is
verified; for an existing Private path prepare only missing audience links.

1. Normalize Private visibility and exact Person/User Group selections with
   `learning_path_audience.normalize`. Preserve `audience_intent` outside parent
   scalar columns. Open plus selected audiences is invalid. Resolve exact people and active,
   processed groups, permissions and metadata through the foundation collector.
2. Resolve the current target's standalone BO and UCM template through
   `core.data-loader`. Require ADF_REST, exact root `learningItemAudiences`, create
   support, and the five columns below. Never reuse a saved schema as live proof.
3. For an existing Private path, prepare audience rows without any parent or
   section rows. For an existing Open path, first set PRIVATE through the normal
   Learning Paths loader workflow and verify it. For a new path, first create
   and verify the full Private parent/section/activity graph. Show the dependent
   audience load in the initial plan; do not report the parent as full completion.
4. Bind the verified path number as `object_key`, recollect request-bound audience
   evidence and call `learning_path_audience.plan(request, fact, envelope, reads,
   schema=audience_schema)`. It rechecks the Private ORA_SPECIALIZATION parent,
   current person/group evidence, and existing associations, then returns `rows` and
   `business_object=learningItemAudiences`, not REST operations. Existing links
   are skipped; ambiguous duplicate links fail. Empty rows are a verified no-op.
5. Pass the returned rows to Core sample/workbook preparation using the fresh
   schema's exact column names/labels. Include only the requested missing links.
   Bind the original task CUSTOM_LEARNING_PATHS and both declared BOs in task
   context; refresh stale local task context through Core, never edit server
   runbook state or substitute a different task. Complete task validation and
   Core's captured-artifact approval before submission. Each dependent captured
   load uses Core's own approval; no separate REST approval exists.
6. After accepted initiation, continue in the active turn under
   [automatic Learning monitoring](../../../learning-management-common/references/data-loader-monitoring.md):
   check every 30 seconds for up to 30 minutes unless the user requests submit-only
   or stops monitoring. Do not end at the Core receipt or require another status
   prompt. After successful load, independently re-read the exact Private path and all
   requested links using `findAudienceByLearningItemId` (excludes CAP contributor
   rows). Preserve unrelated audiences. Only then report completion. On timeout
   or uncertain load, reconcile status/associations before preparing missing rows
   again; do not blindly replay the parent or the audience load.

| Column | Value |
|---|---|
| RestAction | POST |
| learningItemId | Resolved existing path ID, as text in XLSX |
| learningItemType | ORA_SPECIALIZATION |
| sourceTypeId | Resolved PersonId or User Group ID, as text in XLSX |
| sourceType | ORA_PERSON for people; ORA_LEARNING_ORGANIZATION for groups |

## Registration and generated fields

Resolve the standalone `learningItemAudiences` registration and template from the
selected environment on every preparation. Require ADF_REST, the five create
columns above and create support. Resolve registration IDs dynamically; never
copy them from a prior run. The relation ID is server generated; a registered
learnRelationNumber user key is not a composite association key. Generic loader
Create/update/delete wording does not authorize PATCH or association updates.

For POST, omit learnRelationId, learnRelationNumber, createdById and creationDate;
never invent a generated identity or reuse a creator from a browser payload.
The reviewed creation behavior generates the relation number/ID and defaults
creator from the executing user. Core does not treat mandatory metadata as a
blanket input requirement. Existing-path creation with these fields omitted has
been verified through Data Loader and independent readback; retain run-specific
results only in sanitized project audit records. Validate each selected target's
registration before execution. If Fusion rejects missing keys, capture a
sanitized failure and fix the registration/create-key contract; never fall back
to direct REST writes.

Atomic parent-plus-audience creation and generated-parent correlation remain
unsupported by this standalone route.

## Fusion-enforced audience permission

Use `learning_path_audience_access.assess` for this task. A valid exact
security-owner audit may establish grants. Otherwise use the packaged assessed
role/access policy with current verified identity, complete active exact-user
SCIM roles and the required parent scope and directory reads. Disclose
`grantsVerified: false` and the assessment basis; readable metadata or parent
access is not an audience-create grant. Core's approved load is enforced by
Fusion. Invalid audits, stale evidence, explicit denials and failed reads block;
never ask users to approve a technical readiness flag or fabricate an audit.
This policy does not authorize any direct REST write or bypass Core approval.

## Response handling

Keep current metadata, identity/group responses, association readback and
request-bound validation facts in memory for the active preparation only.
Do not serialize raw responses, schema snapshots or approval state into files,
logs or project artifacts, or reload them as authority in another run. Recollect
live evidence after restart or expiry and whenever target, principal or request
changes. Same-collection read reuse does not authorize cross-run caching.

Persist only sanitized status, counts, verification outcomes and the receipt
identifiers required for monitoring/reconciliation. The approved input workbook
is an execution artifact, not a cache of API responses. Core owns its token cache
and captured-artifact lifecycle; do not copy authentication data into the project.

## User Groups on the Path sheet

The shipped template includes User Group Name and User Group Number on Path.
For Private visibility, accept either column. Multiple groups use commas;
when both columns are populated, pair by position and require equal list lengths.
Each pair must resolve to the same active, successfully processed User Group.
Names-only and numbers-only choices still require one exact live match. Empty
list entries, duplicates, unavailable groups, mismatched pairs and contradictory
retained intent block before linking. Never create or choose a group implicitly.

Normalize each Path row with learning_path_audience.normalize_path_row before
binding/qualification. The foundation collector automatically normalizes a
retained request.path_workbook_row before identity reads; retain the Path Key
association for bulk intake. For Open/Public rows, ignore both group columns and
report user_group_columns_ignored; no audience intent or loader rows come from
those cells. Do not silently discard an independently retained audience request
when changing a previously Private path to Open.

Group names/numbers are business intake, never learningPaths scalar loader fields.
Private rows populate audience_intent and optional user_group_pairs. The existing
Core-backed group resolver verifies exact references and active/processed state;
paired choices additionally compare name and number with the same resolved ID.
The fresh pair proof is fingerprinted and required by assessment and planning.
The existing independent parent/standalone audience loads, exact approvals,
no-replay policy and post-load readback remain unchanged.


For new paths, an invalid, ambiguous, inactive or mismatched group is a correction
request, not a blocker for otherwise valid parent creation. Explain the affected
reference (or paired cells) and ask the user for a correction while continuing
independent path validation/creation through its normal exact approval. Retain
requested audience intent as pending; collect returns pending_correction,
correction_required=true and audience_linking_ready=false with no audience rows.
Expose the pending audience in the parent preview and completion report. Prepare
parent/section/activity rows only; no audience payload may be inferred from the
pending selections. Do not claim the full access setup is complete.
After a correction, freshly normalize and validate the groups, resolve the created
path's authoritative identity and run the separate audience load/readback. Never
recreate the path to repair an audience. All supplied associations stay pending
until the corrected selection is valid; no silent partial linking.
Auth, transport, missing metadata and privilege failures remain technical blockers;
this deferral applies only to confirmed business-reference failures during create.
For group names containing commas, use their User Group Numbers instead. Multiple
name and number lists pair positionally; users must not use semicolons as separators.


## Executable audience-access assessment

The Learning Path audience owner now calls learning_path_audience_access.assess.
A fresh attributable security-owner audit for the exact principal, target,
learningItemAudiences/create still takes precedence. Explicit relevant denials,
malformed supplied audits, known denials, stale evidence and failed reads block.
Do not fabricate an access_audit to satisfy the older manual-audit gate.

Without an exact audit, the existing Core identity reader must supply complete,
active, exact-user SCIM roles. Accept only ORA_WLF_LEARNING_SPECIALIST_JOB or
ORA_WLF_MANAGE_ALL_DIGITAL_LEARNING through the documented audience-specific JAZN
chain to WLF_MANAGE_ALL_DIGITAL_LEARNING_PRIV. The source basis is
[reviewed audience grant evidence](../../manage-self-paced-learning/references/audience-source-evidence.md#exact-audience-permission).
Parent all-items REST access, readable Describe, prior successful associations,
and other generic integration roles do not establish this chain.

This is an assisted documented-role assessment, not a target-policy export or
human security-owner sign-off: grantsVerified and deploymentVerified remain false.
Carry the assessment warning into the exact Data Loader preview and final report.
Metadata, directory scope, valid active/processed groups, verified Private parent,
loader access and current registered schema remain separate requirements. Core
and Fusion enforce the approved operation; stop on denial without retrying a
write. Unknown audience-specific role chains use the bounded Fusion-enforced policy below when parent access and scope are established.
Both new-path follow-up associations and existing Private-path additions use
this assessment. It grants no roles and introduces no external write route.


## Fusion-enforced audience permission

Missing independent audience-grant evidence alone is not a workflow blocker.
For a fresh authenticated create/update request with complete active exact-user
roles, independently satisfied path access/scope and no explicit denial or failed
read, learning_path_audience_access returns fusion_enforced_assessment when the
audience grant chain cannot be mapped. This permits continuing validation, not a
claim of permission: grantsVerified=false, deploymentVerified=false and
knownDenial=false; enforcement remains core.data-loader.

Complete the existing current schema, group readiness, selected parent, duplicate
association, full captured-row and loader checks. Present the assessment warning
in the single exact Core preview. After valid approval, allow the operation and
let Fusion enforce the actual audience permission. If Fusion denies it, report
the actual denial and preserve any independently completed parent. Never replay
an association automatically or route around a denial with REST/browser writes.
Do not ask the user to obtain an audit merely because the role-to-audience mapping
is unavailable. An explicit relevant denial, invalid supplied audit, stale or
wrong-user evidence, incomplete identity/role evidence, or unknown parent scope
still requires resolution. This is consistent with the existing Data Loader and
Self-Paced Fusion-enforcement model and does not change their approval ownership.

## Person audiences and conversation intake

Use `Person` with reference kind `number`, `name` or `email`. The existing shared
SPL resolver describes publicWorkers, requires the selected field to be queryable,
and performs a bounded, completely paginated exact GET by PersonNumber,
DisplayName or WorkEmail. Require one exact match and a positive PersonId. Zero
or multiple matches require a correction or a more specific reference; never
pick the first match, use fuzzy identity or invent a person number. Respect
current scoped visibility and explicit person-read/security denials. Directory
read access is not an audience-create grant; retain the independent existing
Learning Path audience-access assessment and current loader metadata checks.

People map to sourceType=ORA_PERSON and sourceTypeId=the resolved PersonId.
Groups keep ORA_LEARNING_ORGANIZATION. Detect repeated resolved identities even
when supplied by different references. Person and Group IDs are distinct typed
namespaces. Name/number pairing applies only to the User Group Path columns.

For an existing Private Learning Path, use this Learning-owned entry point:

```text
python3 -B pillars/hcm/learning-management/learning-catalog/scripts/learning_path_audience_session.py \
  --path-number <exact-learning-path-number> --person-name '<exact-display-name>' \
  --task-context <project-task-context.json> --sequence <sequence> \
  --properties <target-properties> --run-config <run-config>
```

Use `--person-number` or `--person-email` instead for those reference kinds.
Repeat selection flags for distinct people; `--group-name` and `--group-number`
allow mixed group/person requests. Do not repeat the same person by multiple
identifiers as if those were separate audience selections.

The session retains conversation intake as an explicitly in-memory JSON source;
no request file or intermediate workbook is written. It uses the existing Core
Member/Load and LoadSession, exact task rules and registered audience columns.
At awaiting_task_rules send rules, then preview; present Core's Markdown and
obtain its contextual approval. Core alone serializes, uploads and initiates.
The Learning host automatically monitors and verifies the requested links. An
already-associated audience is a verified no-op. Preserve all unrelated groups
and people. Audience-only operations create no content-index or access-process
job. They do not enroll the person or change CAP access.

Reference: Oracle [Access Worker Directories](https://docs.oracle.com/en/cloud/saas/human-resources/farws/Accessing_Worker_Directories.html)
and [Get all public workers](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-publicworkers-get.html).
Always use the selected target's current Describe/query flags and scoped results.

## Audience Type and Person columns on Path

The template places Audience Type in F (User Group or Person), followed by
User Group Name in G and User Group Number in H, Person Name in I, Person Number in J
and Person Email in K. Use audience fields only for Private visibility. For
User Group, keep the existing comma-separated group lists and positional
name/number validation. Person columns are ignored and reported. For Person,
select one person by any of the three fields; if several are supplied, verify
all references identify the same accessible PersonId. Person Name is one exact
display name and can contain a comma. Do not split it into several people.
User Group fields are ignored and reported when Person is selected.

Blank Audience Type remains compatible with legacy group-only workbooks. Person
values with no Audience Type require selection of Person. Open/Public visibility
ignores all audience fields and reports them. Invalid references retain the
existing correction workflow; no invalid association is emitted. The Examples
sheet includes group, paired group, and separate person name/number/email cases.
