# Multiple items, one creation approval and one Data Loader request

Use this workflow automatically when the user requests multiple Self-Paced
Learning creates. Collect the required business values for every item before
asking for approval. Keep one combined source and one current Core live session;
never split the request merely because Fusion generates the numbers. A single
item can continue through the existing ordinary single-item adapter.

## Collect and prepare

For a shared-folder source, first use [repository preparation](repository-content.md)
to enumerate the requested scope completely, review the selected files and
exclusions, and stage one exact file snapshot per item. Keep all/selected and
subfolder choices explicit. Repository and ordinary URL/attachment rows may
join this same batch after their own intake checks. A failed download keeps
the requested batch blocked until corrected or explicitly revised; do not
quietly submit successful files alone. The source step's per-file refs map to
the ordinary proposal rows and existing per-item binary digests.

1. Normalize all chat/workbook rows with `self_paced_intake`, preserve their source
   associations, and accept the creation defaults once for the proposal. Ask only
   for unresolved business choices. Show blocked rows; never drop them silently
   or submit a ready subset without an explicit revision of the requested scope.
2. Convert every row with `to_request`, resolve its parent format independently
   of content format, and initialize a unique `SelfPacedImportKey`. Keep omitted
   numbers omitted for Fusion generation. Explicit numbers may coexist in the
   same load. Generated titles must be distinct and pass guarded discovery.
3. Run each item's current access, references, duplicate/title controls, CAP,
   language, field/default, DFF, registration and content checks. URL, AICC URL
   and qualified uploaded-file items may share a load. Each member retains its
   own qualified registration; all members must agree on the underlying deployed
   business object, template, sections and metadata. A missing or incompatible
   member blocks the combined preview, rather than causing separate approvals.
4. Stage files privately and verify their source/format/size. Preserve the
   existing automatic transfer selection: files above 20,000,000 raw bytes need
   the separately approved Learning Common transfer and verified tracker receipt
   before loader preparation. Upstream resource creation and transfer approvals
   retain their own workflows; they do not authorize a future Core load.
5. Retain a project manifest listing each item's `requestPath`, `evidencePath`
   and `proposalPath`. These point to original, immutable request/readiness and
   accepted proposal files under the selected project. The manifest is a source
   index, never approval. Keep source bytes and populated DAT/XLSX privately.

Example manifest shape (use real selected-project paths, not these placeholders):

```json
[
  {"requestPath":"artifacts/.../item-1-request.json","evidencePath":"artifacts/.../item-1-evidence.json","proposalPath":"artifacts/.../proposal.json"},
  {"requestPath":"artifacts/.../item-2-request.json","evidencePath":"artifacts/.../item-2-evidence.json","proposalPath":"artifacts/.../proposal.json"}
]
```

At the catalog scripts directory, prepare with:

```text
python3 self_paced_batch_runner.py --project-root <project> --batch-manifest <manifest> --prepare --dry-run
python3 self_paced_batch_runner.py --project-root <project> --batch-manifest <manifest> --prepare --output-dir <new-private-temp-directory>
```

The source contains all parent/content rows and any correlated `contentBinaries`
rows. Each file's `SelfPacedContentImportKey` links only to that item's content;
parent keys and explicit numbers must not collide. Union columns retain live
registration order; empty union cells mean omission, never explicit clearing.
All unused published sections remain qualified. Preparation is not permission to
upload, and local tests do not certify a target's live import behavior.

## One retained session and one approval

Start the ordinary runner in batch mode:

```text
python3 self_paced_session_runner.py --batch-manifest <manifest> --source <private-source.dat> --task-context <selected-task-context> --sequence <selected-sequence> --checkpoint <project>/state/manage-self-paced-learning/batches/<new-attempt>.json
```

The runner selects the same `CUSTOM_SELF_PACED_LEARNING` task, project Run Book,
Core transport and shared session lock. It validates **all** captured rows before
projecting each member to the existing single-item checks. Extra/missing rows,
changed titles/URLs/files, unsupported children, wrong parent keys, duplicate
identities, expired evidence or source changes block the whole submission.

Evaluate the returned Task Hook resources against this actual capture. Send
`rules`, then `preview`. Show the full requested item list and the **one** unchanged
Core validation Markdown. Collect one contextual affirmative for the whole load;
never send Core approval in a loop or start one Core process per item. Any changed member or
scope requires a new combined preview and approval.

For file members, this same preview includes one media job per distinct required
class, followed by one search-index job. Preserve exact payloads, global scope,
conditions and execution order. One approval covers the load and those declared
conditional jobs; a load-only response defers them. The batch owns this consent,
not separate item-level follow-up approvals.

Before the first possible send, recheck every proposal/source/registration, reserve
all item attempts and generated-title claims, and obtain fresh empty title
baselines. Earlier baselines must still be within 60 seconds when all later
members finish checking. An expired baseline blocks before a write. The runner
then sends **one** `approve` to the retained Core process. Core creates and submits
one load. Persist its one receipt and all member submission bindings atomically
in the batch journal, then update the individual attempt journals. Do not retain
Core preview IDs, approval commands or captured file bytes.

## Monitor once; reconcile every item

### Same-item activation batches

Multiple verified Draft items may share one homogeneous `activate` batch through
the same manifest and retained Core session. Each member keeps its exact number,
ID, current Draft baseline, independent activation readiness and receipt. Staged
URL members additionally require the retained raw Draft phase under
`foundations.url_activation`; a handoff flag alone is insufficient. Never include
a Pending Processing parent or mix activation with metadata updates or creates.
Serialize one sparse parent PATCH per item, with no create keys or content rows.
The host rechecks every baseline immediately before approval; all must remain
within 60 seconds at submission. One new exact approval covers the activation
batch and its disclosed conditional index job. The Draft creation approval
does not authorize this load. Independently verify every same-item publication
and preserved content before that job can run. Automatic completion for staged
Web/AICC activation uses its bounded URL owner; other Draft activations retain
their operation-specific processing evidence requirements.

Use [durable completion](durable-completion.md) for the executable continuation.
`--monitor` automatically advances after a terminal load; `--complete` resumes
an already accepted terminal receipt. Both collect task-owned evidence and
dispatch the approved Core ESS envelope. Returning a local handoff alone does
not complete this workflow. URL-only published creates disclose one index job
with no media predecessor. Recovery preserves each original approved plan hash.

Return Core's initiation report immediately and start:

```text
python3 self_paced_batch_runner.py --project-root <project> --batch-manifest <original-manifest> --checkpoint <accepted-batch-checkpoint> --monitor
```

Read Core status once every 30 seconds for the shared receipt, up to 30 minutes.
Announce the stop option. Preserve actual aggregate object/line counts and raw
warnings/errors; do not rewrite a 10-object result as a one-object result. The
batch records each member's receipt-bound load observation and updates its
monitor checkpoint. On process loss, recover per-item acceptance from the
already retained batch receipt; this repair never sends another load. A timeout
or interrupted monitor retains the same receipt; add `--resume` to the same
monitor command only on an explicit resume request. This opens another bounded
read-only window, never a create retry. Terminal loads proceed to row readback.

For each member, use its retained `submissions[index]`, original facts and
`loads[index]` with `self_paced_readback.collect/assess`. Recover Fusion-generated
numbers independently through guarded title discovery and number/ID checks.
Verify exact parent values, lifecycle, the correct content URL/file and applicable
processing. A successful batch is not proof that every item is published or usable.
Call the ordinary `settle_attempt` only for independently verified members.

A terminal Warning or failed partial batch permits **read-only** row
reconciliation when transfer and complete diagnostic attribution are available.
It does not label any row successful. Only complete independent item/content and
processing checks may verify a created member. Preserve verified successes and
report unresolved/failed rows individually with nonzero overall status. Never
replay the whole batch or silently retry failed members.

`self_paced_batch.followup_handoff` consumes the receipt-bound batch consent.
For a media class, supply fresh, exact upload observations for every affected
file member and current Core duplicate-job checks. For indexing, supply each
member's independent verification plus completed media predecessors. Use Core
ESS with the existing durable submission journal, no automatic retry, and
30-second/30-minute polling. Unknown or failed members block their dependent
processing, not unrelated already-verified results. `summarize` preserves all row
outcomes and the shared receipt without granting replay authority.
