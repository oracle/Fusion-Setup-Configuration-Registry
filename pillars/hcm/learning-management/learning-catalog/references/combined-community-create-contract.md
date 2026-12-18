# Combined community creation with existing catalog targets

For new Official/Topic parents with Self-paced Learning, and new Categories with
an existing Official Community child, use workbook/session staged creation:
resolve the targets first, create and verify the parent, then add its children.
These are not qualified single-DAT nested creation scenarios. An explicit
single-DAT request remains blocked with that explanation; never silently split
it or report staged acceptance as combined-load acceptance.

Use scripts/community_combined_create_workflow.py for one new Official/Topic
community with existing Courses, or one new Category with existing Topics.
This is a separate preparation adapter. Parent-only and existing-parent
association adapters retain their contracts. Self-Paced, multiple new parents,
creating target objects, membership and removals are not
part of this combined operation. Explicit-number Official creation with one
Course was accepted in the smoke-test project on 2026-10-06. This does not certify
generated-number mode, other subtypes, multi-target loads or atomicity.

## Fusion generated number mode

Use `parent={row_id,number_mode:"fusion_generated",inputs}` at initialization.
The initialize command persists one `COM_` UUID routing key. Resume that exact
request; do not regenerate it or use it as a retry guarantee. Parent business
number/ID fields are forbidden. Both DAT sections use `TopicImportKey`, with
RestAction=POST. Child learningItemId identifies an existing target.

Require the key exactly once in each current template, correct component IDs,
ancestry, POST support and noncontradictory LOCAL/PARENT roles. Prefer complete
API user-key metadata. When API projections omit mappings, the adapter recognizes
only reviewed host/component bindings retained in the selected project’s
`decisions/community-import-key-evidence.json` (schema_version 1, records list).
Each record specifies environment, host, root_id, child_id, key, source, date and
basis; optional map IDs provide additional provenance. Complete API metadata
takes priority and does not depend on this file. Missing, mismatched or ambiguous
evidence cannot enable a fallback. It records
that evidence separately from the raw API and binds the current metadata
fingerprint into the proposal. API metadata is never synthesized. A null or omitted import-key DataLength does not make an otherwise complete
user-key mapping incomplete and does not require project evidence. The local
bounded import-key format remains enforced; no server limit is invented.
Exposed lengths must be valid positive integers and are enforced for each
component independently. Payload restrictions still apply. Wrong hosts, components, missing columns
and contradictory metadata block. Real core preflight remains authoritative;
its failures must never be bypassed or its approval envelope altered.

Environment-specific evidence and live acceptance results belong in project
artifacts. They are not reusable defaults or an indefinite runtime guarantee.
The selected evidence content is fingerprinted into the sealed proposal; changes
require fresh resolution and preparation. Existing accepted receipts stay intact.

Commands: initialize, plan, resolve, prepare, verify via
scripts/community_combined_create_workflow.py, with --project-root, --input and
--output. Preparation refreshes dependencies and the baseline and requires a
new output directory. Source changes invalidate old previews.

### Generated identity reconciliation

Before preparation, capture all exact-title/subtype matches using the existing
paginated read route. Bind their IDs/numbers into the sealed proposal and preview.
After the load, repeat discovery. Exactly one new ID permits exact item readback,
field/subtype/manager checks, full association checks and target preservation.
Category verification also checks retained Topic associations. Zero/multiple
new IDs or incomplete reads require reconciliation; never replay creation.

Title discovery and before/after differences are not authoritative creation
attribution. Report verified state separately from the core job outcome, and
keep creation_correlation=unverified even for a unique matching candidate.
A caller-authored receipt or aggregate job counts cannot establish provenance.
The adapter does not require a new backend creation-key persistence mechanism.
One immutable core Data Loader preview and its normal exact approval are still
required before any submission. No direct REST or two-load fallback is allowed.

## Source-backed linkage

The maintained parent/child linkage contract is:

- fusionapps/hcm/hrc/db/plsql/hrc_dl_import_thread.pkb:6639–6855,
  prepareRestParentLogicalLines, runs after REST staging. It populates each
  parent's UI key from LOCAL or complete declared user keys, and matches the
  child's PARENT value within the same dataset and registered parent component.
  The SQL chooses min(parent logical ID), so this adapter permits exactly one
  parent and rejects collisions/ambiguous keys before preparation.
- DataLoaderAMImpl.java under hcmCoreSetup/common/dataLoader/model/.../
  applicationModule:9832–9865 skips database parent lookup for a child whose
  staged parent uses POST; 8201–8206/10678–10685 build the POST;
  10975–11017/11353–11369 nest staged children in that parent payload.
- CommunityAssociatedLearningItemsVORowImpl.java under hcmLearn/common/model/
  .../items/communities/view validates target eligibility and parent action hints.
  Earlier inspected source checked CAN_MANAGE/CAN_CONTRIBUTE only when a parent
  UserActionHints row existed. Current inspected source denies a missing hint
  row as well: CAN_MANAGE is required, or CAN_CONTRIBUTE with member uploads
  enabled. This can reject nested children before the new parent's management
  context exists. Registration linkage alone does not establish that permission.
- LearningCommunitiesVORowImpl.java:147–187 initializes the parent through
  super.create. Existing parent creation authority and creator-person resolution
  remain mandatory. The actual API enforces any runtime child checks; final
  readback must confirm creator-manager assignment and every child.

The parent number is an explicit new business-facing key, not a fabricated
numeric database ID. Live Describe must affirm learningItemNumber is writable
in create, root registration must mark it LOCAL, and child registration must
mark its learningItemNumber PARENT. No separate owner certificate is required
for this exact source-backed mapping. Other mappings are blocked. Maintained
source is not a guarantee of the deployed revision or transaction atomicity.

## Nested-content permission failure

A loader result containing `Dont have the permission to add learning Item` is a
backend child-creation rejection, not evidence of a workbook formatting error.
Retain its receipt and check for partial parent/child creation before recovery.
Do not remove permission checks, invent permission hints, or repeat the same load
automatically. The consultant Official workbook uses parent creation and verified
identity binding before content/member additions. Older combined plans require
an explicit staged-recovery choice. This is a pillar-local completion route;
restoring true same-load creation on a backend that denies the missing parent
hint requires a backend fix and separate live acceptance.

## Intake and use

```json
{
  "task": "manage-topics",
  "parent": {
    "row_id": "parent-1", "number": "FSCR_TC_COMBINED_01",
    "inputs": {"title": "Combined Topic Test", "summary": "Combined creation test", "visibility": "Open"}
  },
  "rows": [{"row_id": "course-1", "operation": "add", "target_task": "manage-courses", "target": {"number": "EXISTING_COURSE_NUMBER"}}]
}
```

All commands require --project-root, --input and a fresh project-local --output.
plan is offline; resolve executes the existing declared core-authenticated GET
routes for parent creation dependencies, exact number collision, metadata and
target owners. prepare takes a ready sealed resolution and creates a new output
directory. verify takes combined-community-preview.json and reads the exact
approved number, settings, manager and full association collection.

```text
python3 scripts/community_combined_create_workflow.py plan --project-root PROJECT --input INPUT --output PLAN
python3 scripts/community_combined_create_workflow.py resolve --project-root PROJECT --input INPUT --output RESOLUTION
python3 scripts/community_combined_create_workflow.py prepare --project-root PROJECT --input RESOLUTION --output NEW_DIRECTORY
python3 scripts/community_combined_create_workflow.py verify --project-root PROJECT --input PREVIEW --output VERIFICATION
```

The serializer uses core DAT conversion for both sections, one parent POST
followed by child POST rows sharing its explicit number. Existing target IDs
are resolved in the selected environment. No surrogate association ID is
invented. Core mapping preflight does not execute database staging; the source
contract explains the linkage and approved live acceptance proves deployment.

## Approval and completion

One core Task Hook preview binds all selected parent/child values and the ZIP
SHA-256. Deferred/excluded rows remain visible. Included blocked rows prevent
preparation; no parent-only fallback. Call actual core approve-data-load-preview
and verify-approved-data-load-archive with preview.loader, then submit once
using saved sharedPreflightPath/runConfigPath through core.data-loader. Never
rebuild after approval. No write command or direct REST fallback is exposed by
this adapter. Existing core execution owns upload, receipts and uncertainty.

Follow ../../learning-management-common/references/data-loader-monitoring.md, then verify. Parent number
must be unique before creation; readback uses that number and requires exact
subtype. State verification is separate from load provenance. Partial success,
unexpected links, missing managers, unknown submissions or read failures retain
per-row outcomes without replay/rollback. Recovery requires a separate supported
preview/approval; never recreate an already-created parent.

## Acceptance status

Implementation is eligible for separately approved test previews only after
current live checks pass. Official+Course, Topic+Course, Category+Topic and
multi-target combined creation require their own live acceptance evidence.
Synthetic integration tests do not mark these cases target_verified. Preserve
all existing smoke-test communities and links during tests; cleanup is separate.

## Shared LOCAL registration compatibility — 2026-10-08

Generated-number combined creation also recognizes the reviewed shared LOCAL shape: both root and child learningItemNumber are LOCAL/ORA_SURROGATE_KEY, with exactly two registered user-key sets and TopicImportKey as the exposed mapping. Both templates must contain TopicImportKey and ParentCommunityNumber as user keys; the child must have no competing LOCAL/PARENT mapping. The existing separate-PARENT shape and scoped fallback remain unchanged. An incomplete shared shape cannot use old fallback evidence to bypass conflicting roles.

The DAT stays unchanged: one parent POST and child POST share TopicImportKey; no learningItemNumber or ParentCommunityNumber is supplied. ParentCommunityNumber is for existing-parent association operations. Explicit-number combined mode is not broadened by this change. Explicit length limits, payload exclusions, ancestry, operation support and immutable approval remain enforced.

Read-only source review of hcm/hrc/db/plsql/hrc_dl_import_thread.pkb:6692–6850 confirms get_parent_mapping uses LOCAL only when marked ParentUserKeys exist; get_user_key_value selects a fully populated set and distinguishes parent/object markers. Parent UI key and child parent key match inside the same data set. Thus the populated TopicImportKey correlates the rows while the unpopulated ParentCommunityNumber set is skipped. DataLoaderAMImpl skips existing-parent lookup when that matched parent is POST. This establishes the maintained source contract; live acceptance remains separate.

## Featuring during creation

Production preparation rejects combined requests containing parent or child
feature dates. The qualification environment nested-create trials failed even when only the parent had
dates; metadata support did not predict runtime acceptance. The backend cause
is not established. Date-free combined creation remains available.

Use the [four-sheet workbook staged route](community-workbook-intake.md#featuring-dates-in-v2):
create and verify the parent, add and verify children without dates, then feature
the children. Every load retains its own exact-preview approval. Only Official
parent-only creation with dates is live verified; full staged acceptance for all
three types is pending. Low-level serialization support is not permission to
upload combined dated requests.
