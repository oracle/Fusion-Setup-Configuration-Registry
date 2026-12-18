# Catalog visibility and Private audiences

Use this contract for new Self-Paced Learning with selected Person/User Group
audiences. Existing metadata/visibility changes use [existing-item updates](existing-item-updates.md).
Audience removal and general existing-item audience editing remain unsupported.
All audience association writes use **Core Data Loader**, through the standalone
`learningItemAudiences` business object. Direct audience REST writes are disabled,
including old prepared plans. REST GETs remain the declared resolution/readback route.

## Business choices

Show **Visibility in the Learning Catalog** as **Open** or **Private**. Open maps
to `learningItemVisibility=PUBLIC`; Public is an input alias. Omitted visibility
defaults to Open for creation; existing updates preserve the current value.
CAP visibility controls administration separately.

**Learning Items That Can Override the Selected Visibility** accepts
**Specialization**, **Community**, both, or neither, independently mapping to
`learningItemLearningPathOverridesVisibility` and
`learningItemCommunityOverridesVisibility` as Y/N. Omission omits both fields;
an explicit empty selection sends N/N. These flags do not create associations.

For Private, accept exact User Group or Person references, including mixed
selections. Private can omit direct audiences. Open with audience selections is
invalid; retain the choices and request correction. Never silently discard them.

```json
[
  {"type":"User Group","reference":{"kind":"name","value":"Example group"}},
  {"type":"Person","reference":{"kind":"number","value":"P001"}}
]
```

Workbook columns are `Visibility in the Learning Catalog`,
`Learning Items That Can Override the Selected Visibility`, `Audience selection
criteria`, `Audience reference kind` and `Audience`. Use semicolons for multiple
references. Group reference defaults to name; Person defaults to number.
Group numbers and Person numbers/emails/names are supported. These are intake
choices, never scalar parent attributes.

## Readiness before parent submission

`catalog_foundations.collect` selects `self_paced_audience.collect` even when
scope hints are false. Resolve exact accessible `learningOrganizations` or
`publicWorkers` rows with current query metadata and complete bounded pagination.
Missing, ambiguous, duplicate or changed identities and denied/incomplete reads
block. Do not expand group participants or create groups/people.

### Empty lookup results and revalidation

Report zero candidates as `SPL-AUDIENCE-LOOKUP-EMPTY` (current availability
unverified), multiple candidates as `SPL-AUDIENCE-LOOKUP-AMBIGUOUS`, and a single
nonmatching reference as `SPL-AUDIENCE-LOOKUP-MISMATCH`. An empty result alone
does not establish deletion, missing privileges or a transient service defect.
Keep those causes unconfirmed unless separate evidence establishes them.

During receipt-bound SPL audience planning, `self_paced_audience.plan` uses
the original `learner_audience` fact for the same bounded collection. The historical
fact must pass its original timestamp, binding and fingerprint checks, retain
the exact selections, and match current audience REST metadata. Plain
`collect(previous=...)` also requires unchanged loader registration; the new
dependent-load requalification below is selected only after verified parent creation.
It is historical identity evidence only; it cannot renew access or replace the
current identity, target, privilege and queryability checks.

If an exact directory query then returns zero candidates, perform at most one
additional complete read of the **same path and query** under the same request,
environment and verified principal. Recheck current access and query metadata
before that read. Initial lookups without validated history get no automatic
repeat. A user's UI confirmation can prompt a fresh declared lookup, but is
never a substitute for API identity verification or historical evidence.

The repeated result must be one exact reference with the original source type
and ID. Otherwise stop: empty remains unverified, multiple results remain
ambiguous, and a changed ID is `SPL-AUDIENCE-IDENTITY-CHANGED`. There is no third
attempt, endpoint fallback, alternate identity, visibility widening or cached-ID
substitution. Explicit denials, authentication/transport failures and incomplete
pagination do not enter this empty-result revalidation path. The normal owning
authentication/error workflow remains authoritative for those failures.

Retain timestamped candidate counts and whether revalidation was attempted in
`lookup_diagnostics` or the sanitized `audience_lookup` error detail. Existing
request/evidence bindings carry target and principal; public diagnostics omit
names, email addresses, source IDs and raw responses. A recovered result records
the earlier contradiction without claiming its cause. Preserve original evidence
and receipts. Continue parent/content checks and the separately approved
audience-only Core load; recovery never replays a parent, audience write or job.

Groups must be active. `ORA_PROCESSING_SUCCEEDED` is ready;
`ORA_NEEDS_PROCESSING` permits the association with a warning that membership
readiness and learner visibility are unverified. Other processing states block.
Do not automatically submit group-processing jobs. Learning Paths retain their
separate processing policy.

Resolve the current standalone registration/template through
`FoundationReads.audience_loader`, using Core metadata. Require `ADF_REST`, root
`learningItemAudiences`, create support, and the five create columns below.
Missing, ambiguous, nested, unsupported or incomplete registration blocks before
parent submission. Recheck it immediately before approving the parent load.
Do not copy registration IDs from another environment or reuse cached schemas.

Read current `learningItemAudiences/describe`: require collection POST, writable
create fields, exact item filtering and `findAudienceByLearningItemId`.
Apply [the server-generated field mapping](audience-source-evidence.md).
Unknown required fields block; mandatory metadata alone does not require the
known server-generated relation and creator fields.

For these audience associations, successful exact scoped lookups under the
verified principal permit a bounded **Fusion-enforcement assessment** when a
manual security audit is absent. Label write privileges unverified; Core
validation and exact-load approval remain required and Fusion enforces writes.
A supplied invalid audit, explicit audience/directory/loader denial, failed read,
stale identity or changed target blocks. An attributable current allow audit may
verify audience-create access; readable metadata alone never does.

Audience-only Person selections use this scoped assessment instead of requiring
manual HCM data-role/person-profile mappings. Author/instructor and other person
references retain their ordinary person-data-scope owner checks. Parent functional
access, object/CAP scope, numbering, content, active Run Book and load validation
are unchanged. This is not a general security-check bypass.

## Dependent audience load and approval

### Requalifying registration for a new preview

A changed standalone loader hash after parent creation is not proof that the
audiences are missing, nor is the parent load an approval of an audience write.
After exact receipt-bound parent identity, lifecycle, content, changed and
preserved field verification, `self_paced_audience.plan` may qualify the **current**
registration for a new dependent load. It independently requires the current
standalone `ADF_REST` root, create support and published create columns, current
access assessment, unchanged audience REST Describe, the exact original selected
source types/IDs, and complete exact-item association readback. Unknown required
REST fields, identity drift, denials or unexpected associations still block.

The schema supplied for Core preparation must match the newly read schema;
another change during preparation blocks. Retain `registration_requalification`
with original/current loader fingerprints and the verification basis, preserve
the original facts and timestamps, and disclose the change as a warning before
the new Core preview. The host retains that sanitized review in its journal
before possible submission, separately from memory-only Core approval. This is
current qualification for a new, separately approved
audience-only operation; it does not assert that the old and new registrations
are identical or infer why the hash changed.

Core capture, Task Hook evaluation and exact-load approval remain mandatory.
Final pre-send checks must match the preview's rows, registration, access and
requalification record. A change after preview requires a fresh preview and
approval. The host's accepted/uncertain audience journal gates still take
precedence: this preparation never renews saved assent or authorizes replay.

### Execution

1. Create parent/content once through the ordinary Core Data Loader workflow.
   Disclose the dependent audience load during intake. Its approval is separate
   from the parent because its captured rows depend on the verified parent IDs.
2. After receipt-bound parent/content verification, `self_paced_audience.plan`
   re-resolves current references, access, metadata and standalone loader schema.
   It returns `business_object=learningItemAudiences`, `route=core.data-loader`
   and only missing association `rows`, never REST operations. Unexpected or
   duplicate links require reconciliation. No missing rows means no load.
3. Completion retains only sanitized handoff counts, route and status. It emits
   `audience_approval_required` for **one audience-only batch**, not one load per
   item or association. Current plans and schemas stay in memory.
4. Refresh stale local task artifacts through Core's project planner:
   `core/project-mgmt/project-workspace-initializer/scripts/create_project_runbook.py
   --project-root project/<project_id> --refresh-artifacts`. Use the original
   task/sequence and both declared BOs. Do not edit server Run Book state or
   substitute a different task.
5. Start `scripts/self_paced_audience_load.py` from the Learning Catalog folder
   with `--project`, `--parent-checkpoint`, `--task-context`, `--sequence`, and
   either the original `--batch-manifest` or original `--request`/`--evidence`.
   It recomputes the plans from accepted receipts and live independent reads,
   prepares a private temporary CSV and starts Core's retained load session.
   Core generates DAT/ZIP only after approval. Raw observations and schemas are
   not persisted by this audience host.
6. Evaluate the supplied Task Hook resources in order using only Core capture.
   `validate_capture` requires exactly the missing audience rows and no parent
   or other child writes. Send `rules`, then `preview`; display Core's Markdown
   unchanged. Present processing/security limitations before the preview.
   Show the `audience_prepared.expires_at` evidence deadline in the user's
   timezone. Core's independent idle timeout can end the session earlier;
   expiry retains the parent receipt and requires fresh preparation and approval.
7. After the user's contextual approval, send
   `{"command":"approve","user_authorized":true}` to this same retained host.
   It checks fresh parent/reference/schema/access evidence and freezes source
   dependencies before passing Core its pending preview ID. No REST approval or
   extra approval of the same audience load exists. Cancel/EOF/expiry/lost handle
   discards pending work; a new session needs fresh validation and approval.

| Column | Value |
|---|---|
| RestAction | POST |
| learningItemId | Independently verified created parent ID, as text |
| learningItemType | ORA_ELEARNING |
| sourceTypeId | Exact resolved Person/User Group ID, as text |
| sourceType | ORA_PERSON or ORA_LEARNING_ORGANIZATION |

Omit `learnRelationId`, `learnRelationNumber`, `createdById` and `creationDate`.
Do not nest these rows in `learningSelfPacedItems`, invent a composite association
key, or claim atomic parent-plus-audience creation.

## Monitoring, verification and recovery

The audience host submits sequentially once, retains the accepted audience
receipt separately, and polls Core every 30 seconds for at most 30 minutes.
Independent readback uses `findAudienceByLearningItemId` bound to the created
parent. This excludes CAP contributor relations. Require exactly the selected
source-type/source-ID set; preserve CAP administration relations. A load receipt
or successful status alone never establishes association completion or learner
catalog visibility.

Until status and independent readback match, report
`AWAITING_AUDIENCE_CONFIGURATION`. On success, the host resumes ordinary
completion on the **original parent receipt** and its existing ESS consent.
It never creates another parent load.

On failure, Warning, timeout or interruption retain sanitized status/counts,
required receipts and diagnostics. Core owns restricted error-log retrieval.
Use the same host inputs with `--resume` for read-only audience receipt/status
and association reconciliation. `--recover` is limited to a rechecked terminal
failed/Warning/cancelled audience receipt; it prepares only still-missing links
for a new Core preview and approval. Unknown or possibly submitted outcomes with
no attributable receipt remain blocked. Old direct-REST journals/plans never
authorize replay. Do not delete audiences, auto-retry writes or switch endpoints.
Record durable run and token usage under the selected project's ordinary policy.

## SPL metadata reader boundary

All SPL audience stages use `self_paced_audience.read_loader_schema`: intake,
the immediate parent-submission registration recheck, completion handoff and
standalone audience-load preparation. It accepts the shared reader's schema-only
result or `(schema, registration)` pair. A pair must have matching Business Object
ID, standalone root discriminators and `ADF_REST` type. The existing complete
schema, component ancestry, create-column and supported-action checks still apply.
Malformed or contradictory results remain `SPL-AUDIENCE-REGISTRATION` blockers.

The adapter changes only SPL's interpretation of current Core metadata. It does
not alter the shared reader, Events, Learning Audience or Core, nor enable a
Direct REST write. Test the actual `FoundationReads.audience_loader` boundary
through parent readiness, completion handoff and audience-only CSV preparation;
schema-only test doubles alone cannot establish this compatibility. Keep exact
Core capture, one current approval, receipt-bound monitoring and independent
association readback as separate required stages.

## Evidence

Reviewed on 28 October 2026 against current Oracle documentation and HCM Bronze
source indexed 26 October 2026. Target deployment correspondence is unverified;
qualify each selected environment's actual registration before execution.

- [Create a learning item audience](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningitemaudiences-post.html): Person/User Group mappings.
- [Get learning item audiences](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningitemaudiences-get.html): exact-item finder.
- [Private self-paced learning](https://docs.oracle.com/en/cloud/saas/talent-management/ladqa/how-can-i-make-imported-self-paced-learning-private-and-define-audiences-using-user-groups.html): separate parent and audience operations, `ORA_ELEARNING`.
- Audience validator (`DefaultAudiencesHelper.java:344`): Private item, exact source identity/type and duplicate checks; no group processing prerequisite.

Offline tests do not establish live audience-load acceptance.
