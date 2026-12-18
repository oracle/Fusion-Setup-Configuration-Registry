# Submit a Learning Path business workbook

The supported input uses Path, Sections and Activities sheets. Users do not need
to rename sheets, replace business labels with API fields or prepare DAT files.
The original workbook is preserved.

## One executable route

Use the existing Learning import launcher with the selected active project's
current task context, exact Manage Learning Paths task, target properties and
Run Book configuration. No new approval or submission command is introduced:

```text
python3 -B pillars/hcm/learning-management/learning-management-common/scripts/learning_import.py \
  --source <user-workbook.xlsx> --business-object learningPaths \
  --task-context <project-task-context.json> --task-name 'Manage Learning Paths' \
  --sequence <task-sequence> --properties <target-properties> --run-config <run-config>
```

Common's factory automatically selects learning_path_workbook_session for a
single XLSX whose first visible sheet is Path and whose selected task is
CUSTOM_LEARNING_PATHS. All other existing sources retain the unchanged Core
preparation path. The adapter cannot select a different business object, target,
Run Book, specialized import route or arbitrary mapping override.

## Read and normalize the supplied workbook

Core captures the source bytes once. The adapter reuses Core's XLSX reader on
that snapshot; it does not reopen the file or implement another ZIP/XML parser.
Read actual rows from Path, Sections and Activities. Ignore known Instructions
and Examples reference sheets. Changes must be empty for creation; mixed changes,
unknown sheets, malformed headers and unsupported columns return actionable errors.

The business adapter currently supports one Private/Open Draft path, all-required
sections, section-defined completion and Anytime access. It resolves section keys
and activity After keys as display ordering, not access prerequisites. Other
choices require their declared owner adapter; never discard them or guess codes.

Normalize Path Key to PathImportKey; Section Key to PathSectionImportKey;
In Section to the registered parent-section key; exact existing item selections
to elearnId; and completion/access labels to their documented codes. Preserve
all supplied titles, descriptions and visibility. Verify every code against
current owner lookup membership and enabled/effective dates. Keep generated
Fusion IDs/numbers omitted. Reject cycles, self/dangling/cross-section references,
duplicate keys, inconsistent display order and completion counts/flags.

User Group Name/Number are intake values, not parent loader fields. Use their
existing comma-separated Private-only validation and name/number matching.
For invalid groups, ask for correction and retain association intent as pending;
otherwise valid path creation may continue under the existing policy. Do not link
an invalid group or silently claim access setup complete.

## Prepare Core's canonical rows in memory

Through the existing Core reader and verified identity, collect current
learningPaths Describe, exact ADF_REST registration and UCM template. Validate
component ancestry, create support, registered import user keys, every selected
field/control and typed/length constraints. Root, section and activity rows use
learningPaths, activitySections and activities respectively. Current DFF and any
other requested features retain their separate qualification gates.

Core validates the resulting canonical SourceSections. The adapter supplies them
as existing Core Member(rows=...) and Load objects; it does not serialize DAT,
create a ZIP, write an intermediate workbook or save payload copies. Core retains
both original source bytes and canonical rows in the live session, exposes those
rows for task validation, and materializes DAT/ZIP only after approval.

Server-side PostUrl, ObjectUserKeys/ParentUserKeys and SQL derivation details are
owned by Fusion's registered loader. They are not a second client evidence gate.
Public schema validation is source/payload qualification, not proof that a live
load succeeded. Report actual API/job failures and verify generated identities,
field values and graph relationships after processing. Do not change registration
or issue direct writes to repair a failure.

## Task checks, preview and approval

1. Keep the same process connection. At awaiting_task_rules, send
   {"command":"rules"}. The task-owned session computes the rule results;
   externally supplied results must exactly match them. Do not mark rules passed
   manually or waive missing checks.
2. The adapter binds the actual canonical capture, refreshes foundations and checks
   that the live schema still matches preparation. It validates every captured
   header, row, action and value against retained intent. Changed, extra, omitted,
   duplicate, native or stale captures fail before preview. Schema drift requires
   a fresh session.
3. After rulesAccepted, send {"command":"preview"}. Present Core's Markdown
   unchanged under its existing contract. Missing independent permission proof
   uses the disclosed Fusion-enforced assessment where permitted; explicit denials
   and invalid identity/metadata remain blockers.
4. After contextual approval of that exact preview, send approve with its exact
   previewId on the same connection. Core enforces order, expiry, immutable
   execution state, approval and no-replay behavior. The adapter performs no
   network reads or source/schema refresh between approval and submission.

## Continue after the submission receipt

The Core session ends at accepted initiation; the Learning host must continue in
the same active turn. Its process exit is not completion of the requested setup.
Follow [automatic Learning monitoring](../../../learning-management-common/references/data-loader-monitoring.md),
whose Learning-specific orchestration policy takes precedence over Core's
standalone no-poll default. Do not ask for another status prompt.

Track these separate outcomes until each requested stage is verified or has a
specific blocker:

1. Monitor the accepted request to terminal status and retrieve error diagnostics.
2. Resolve the created parent and verify its fields, sections, activity identities,
   display order and completion/access settings against the original intent.
3. Run the approved one-time content-index follow-up after terminal successful
   Learning Path creation and exact hierarchy verification, before audience
   processing. `learning_path_post_import.index_plan` applies only to
   manage-learning-paths/create; audience-only updates return no indexing plan.
   Group validity, load completion and audience readback are not prerequisites
   for the creation index. Reuse SPL's exact payload and Common's consent/client.
   Disclose the job's global scope immediately before the unchanged parent Core
   preview. `include_followups=false` defers indexing. A creation receipt without
   disclosed ESS consent requires one exact remaining-creation-job preview;
   never obtain indexing consent from an audience-only approval.
4. Bind indexing consent, duplicate checks and the ESS journal to the original
   parent creation receipt/time. Audience receipts cannot replace this binding.
   Reuse the existing Course duplicate classifier and ESS monitor. Track an
   applicable existing ingest instead of submitting another; stop on unknown,
   overlapping or uncertain requests. Preserve reservations across restarts.
   Poll only within the active approved workflow and honor stop instructions.
5. After creation indexing is complete or explicitly deferred, prepare valid
   Private User Group associations with the existing standalone audience planner.
   Present its own Core preview, submit after contextual approval, monitor and
   read back requested links. An existing-path audience-only operation performs
   only these steps: it neither schedules content ingestion nor asks for index
   consent. Audience association never repeats a completed creation ingest.
6. Reuse SPL's specialist catalog search read after successful creation indexing.
   Search status, content ingestion and learner access remain separate outcomes.
   Audience changes may rely on normal access/ACL background processing; do not
   substitute content ingestion or introduce an unrequested access-processing job.

Retain the original user-group intent across these stages. Preserve partial
successes and pending group corrections; never recreate a successful path.
Report parent processing, hierarchy verification, audience association and search
processing separately. A successful parent load must not be reported as completion
of the entire workbook request.
Record redacted receipts/status/diagnostics in the project, not source snapshots,
captured rows, integrity values, payloads or approval proofs.

## Checks and limits

Use the same Python runtime as the other Learning workflows, with dependencies
from `learning-management-common/requirements.txt` installed. This declares the
existing Common/Core ESS `jsonschema` requirement; no Core code is changed.

Tests exercise Core's actual reader on a friendly workbook, canonical Core rows
without early serialization, launcher dispatch before the generic root-sheet
check, graph/mapping/capture failures, and same-session approval ordering. These
are offline tests, not a claim of successful tenant submission. Auth, transport,
metadata or API failures retain Core's classifications and recovery rules.

## Resume an accepted load

`learning_path_resume.py` is the Learning-owned receipt continuation entry point.
It captures the business workbook once, recollects live access/reference/mapping
evidence for readback, and selects the existing parent by its exact title. The
expected title collision is excluded only from readback planning; no parent
load or member is created. The Core status read must match all three receipt
identifiers before readback or remaining work. Missing/ambiguous structure stops
without recreating anything. Already-present audience links are preserved and
excluded by the existing audience planner.

```text
python3 -B pillars/hcm/learning-management/learning-catalog/scripts/learning_path_resume.py \
  --source <business-workbook.xlsx> --task-context <project-task-context.json> \
  --sequence <task-sequence> --properties <target-properties> --run-config <run-config> \
  --request-id <accepted-request-id> --content-id <accepted-content-id> \
  --dataset-name <accepted-data-set-name> --accepted-at <accepted-UTC-time> \
  --checkpoint <original-workflow-checkpoint.json>
```

The same entry point accepts compact multi-path and customer bulk workbooks.
Retain `--ignore-path-numbers` when that was the accepted creation choice; the
source file is never modified. Resume builds readback plans for every path and
never constructs a parent load. The original checkpoint is updated in place.
Restore separate ESS consent only when its target, principal, parent receipt,
operation and reconstructed immutable capture match. Missing consent still
requires the exact remaining-job preview. Retained ESS request IDs and accepted
audience receipts are reconciled before remaining operations; uncertain dispatches
stop without replay. Remaining audience rows retain their own live Core preview.

Keep this process connection. Remaining audience loads expose their own Core
preview without an indexing follow-up. A pending creation-index job with no retained consent exposes
`awaiting_index_approval`; display its exact Markdown and approve its current
preview ID only after the contextual affirmative. Never restore Core approvals
from checkpoints. `cancel` stops local monitoring and remaining work, not jobs
already running in Fusion. `submit_only=true` on the parent approve command
honors explicit submit-only requests; no continuation runs in that case.

Sanitized workflow checkpoints under `state/manage-learning-paths/workflows`
contain accepted receipts, stage results, verified item identities and separate
receipt-bound ESS consent. They never contain source bytes, canonical rows,
Core preview IDs, Core approvals, tokens, DAT or ZIP content. The ESS journal
retains exclusive reservations before submission. Restarting requires current
readback and fresh Core approvals for any remaining load; never replay a parent,
a successful association, an old Core approval or an uncertain ESS submission.

The one-time global index payload follows the existing SPL source evidence in
[OSCS Learning ingest](../../manage-self-paced-learning/references/oscs-learningitem-ingest.md).
Oracle's [Learning background processes](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
distinguishes pending-content ingestion and access-list processing. A successful
index job does not prove learner visibility, enable a profile or publish a Draft.

## Content indexing versus access processing

Content ingestion is a creation follow-up, not a prerequisite for storing or
verifying User Group associations. Oracle's
[Learning background-process guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
describes Process User Access and its Process Access Control Lists for Learning
Items for OSCS processing separately from content ingestion. This workflow does
not submit either access process automatically for an association. Use its own
owner workflow if the user requests access expansion/reconciliation.

## Customer bulk workbook

The Learning import launcher accepts both the compact Path/Sections/Activities
layout and customer Learning paths/Sections/Activities/Audience layout. Start
here is reference only and never an instruction source. Detect the exact data
header row below worksheet titles. Keep the source workbook unchanged; retain
source/canonical rows in Core memory and serialize only after exact approval.

The customer reader preserves supplied path numbers, summary/objective/long
 description/ideal learner, effort converted from hours/minutes to seconds,
publisher, instruction languages, CAP selection, start date and visibility.
No status column means the existing Draft creation default; no activation is
implied. Verify supplied path numbers are unused, resolve exact active CAP
names through the CAP owner and enabled language names through the existing
language owner. Validate every field/type/length against current REST metadata
and the registered Data Loader template before preview.

Preserve sections and activities exactly. Namespace local section/activity keys
by path to avoid cross-path collisions, derive section display order from the
explicit display predecessor and preserve independently selected access rules.
Support section All/None/integer completion counts and activity Required/Optional
completion. Current owner lookups must confirm Anytime and Previous access codes;
Previous requires a prior sibling. Never invent generated predecessor numbers.
Specific predecessor input returns an actionable finding until its declared
separate owner contract is qualified; never substitute Previous or drop it.

An existing item number is resolved through its exact owner finder, with type
and optional title consistency, then current selector availability is verified.
Typographic dash/spacing differences in the supplied label do not override the
number: retain a warning and use the exact owner title for selector checks.
Contradictory title/number pairs stop preparation. No source record is dropped.

Audience rows may mix Person and User group on each Private path. Person number
is a business PersonNumber, never inferred to be PersonId. Resolve the combined
group title-or-number column against both exact fields; one unique group identity
is required. Confirmed absent/ambiguous audience references remain pending
correction under the existing creation policy; technical/permission failures
remain blockers. Associate only verified missing links after parent verification,
under the separate Core audience preview, and preserve unrelated audiences.

All parent rows share one Core load; independent per-path metadata/graph evidence
is reconciled with the entire captured batch before approval. Refresh phase-local
read caches at capture binding and before post-write readback. Verify every path,
section/activity and supplied field after terminal processing. Preserve partial
successes and receipts; never replay the entire workbook to repair a failed row.
Use one creation-only global Learning index follow-up for the verified creation
batch. Audience-only loads never trigger another index job. On any unresolved
path, do not report the whole batch complete or index unverified creations as
successful. Core sources, task/approval protocol and transport remain unchanged.

### Path numbers for new creations

Preserve populated Learning item numbers in the customer workbook by default.
Blank numbers select Fusion-generated creation. Verify supplied numbers are unused
and apply [parent-number linkage](explicit-parent-number.md). Preserve local Path
keys, existing activity numbers and audience references without changing the file.
A renamed creation does not repair an earlier partial load; retain existing
parents and reconcile their original receipts.

Use `--ignore-path-numbers` only on an explicit user request. For a requested
correction, the launcher accepts repeatable `--path-number-override PATH_KEY=NEW_NUMBER`.
Do not combine overrides with `--ignore-path-numbers`, invent replacement numbers
or silently omit a supplied value to pass validation. Existing-path maintenance
continues to resolve exact target numbers/IDs.
