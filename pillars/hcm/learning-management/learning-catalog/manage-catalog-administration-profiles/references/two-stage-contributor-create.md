# New CAP with individual contributors: two stages

Execution uses [current session route](../../references/session-import.md). Stage only private transient native input; core owns in-memory packaging and the same-process exact preview/approval. Saved file-based previews cannot authorize execution.

Before approval or execution, follow the mandatory [security prerequisite report](security-prerequisites.md). Apply this route’s existing readiness and assessment policy; known denials block, and unverified grants remain explicit. This report adds no execution route or approval authority.

Use when the requester accepts separate root creation and contributor loading.
This composes the existing guarded helpers; it is not an atomic import or a new
submission executor. Combined generated-parent DAT creation remains unavailable.
File contributors, removal and lifecycle writes are outside this route.

Retain existing readback authorization. After accepted initiation, follow Learning's
automatic shared monitoring, honoring submit-only or stopped monitoring. Each new
load still requires its own Core preview and approval in the same live process.

## Stage 1 — root

Retain supplied contributor nominations and their per-profile mapping privately.
Validate local intake syntax only at this stage; mark live person resolution
pending. The direct-person discovery contract requires an existing stable CAP
number, so do not invoke it before a new CAP has been created and verified, borrow
another CAP's number, or turn unresolved nominations into a root-creation blocker.
Reuse any previously confirmed selection as intake, subject to fresh Stage 2
verification. Explain that the CAP will initially have no explicitly added
contributors. Contributors-only visibility does not remove central override
access or grant functional privileges.

Prepare the root alone with the current session create adapter (`cap_create_session.evaluate`), using current duplicate,
identity, writable-field, omission, privilege and target evidence. Keep personal
selectors out of the root DAT and project records. Use the existing shared
Task Hook preview and exact-load approval; a two-stage plan acceptance is not
approval of an unprepared load. Submit through the same live Core session once.
Follow the current session route for process loss, cancellation and failure recovery.

After automatic status monitoring reaches a terminal state, inspect the shared loader's
status, counts and errors. Do not advance from initiation alone. Retrieve the
new CAP through the declared exact shared GET route, require a complete unique
match and compare approved name, description and visibility. Retain its generated
number and actual canonical key. On ambiguous identity, failed/uncertain loader
outcome, unexpected fields or target mismatch, stop the continuation.

Use [verified creation follow-up](verified-creation-follow-up.md) in that completion
response. If names were already supplied, continue their resolution or ask only
for unresolved identity selection; never restart generic contributor intake.

## Stage 2 — individual criteria

Now resolve the retained nominees through the direct-person discovery contract
using this profile's verified generated CAP number. Ask only for unresolved or
ambiguous person selections; do not repeat generic intake. If resolution fails,
preserve the created CAP and report contributor setup as pending or blocked.
Do not claim creation of the root established any person's identity or access.

Use references/contributor-data-loader.md. Prepare against the verified
generated number and fresh parent baseline. Its helper enforces an active,
non-default parent and the supported canonical-key/metadata contract. Revalidate
selected identities, deduplicate resolved IDs and omit existing identical criteria.
Never substitute a profile found only by a similar name or silently reuse an
unrelated existing CAP after a duplicate result.

For multiple newly created CAPs, complete and independently verify the root
batch first, retain every nominee-to-profile mapping, then resolve nominees for
each verified CAP. Use the contributor contract's `batch_plan`/`evaluate_batch`
route to combine all compatible contributor rows into one Stage-2 load. Do not
repeat Stage 2 once per CAP or person. Within the existing batch limits this is
one root load followed by one contributor load, each with its own approval.
No person may be moved to another CAP to fit a batch, and an unready CAP blocks
the requested contributor batch until corrected or its scope is explicitly revised.

Stage one new private child-only native DAT and start one new session. Evaluate
its captured rows with `cap_contributor_session.evaluate_batch` for multiple
CAPs, or `evaluate` for one CAP. Present Core's distinct preview and obtain
exact-load approval in that process. Stage-1 approval cannot
authorize it. Keep execution data and approvals out of the project.

After automatic shared monitoring, verify loader counts/errors separately from
criteria readback and effective contributorPersonList membership. Report
ORA_NEEDS_PROCESSING as pending, not success. Uncorrelated successful root
processing is not proof of this contributor job's completion; persona access
also remains separate.

## Resume and partial success

Checkpoint sanitized target, request identifier, generated profile
number, field comparison and stage reached; retain only sanitized references to
private contributor evidence. Resume from receipts and readback, never by replaying
root creation. A changed environment blocks continuation. Missing/uncertain
receipts require reconciliation, not deleting attempt markers or resubmitting.

If the root succeeds and contributors fail or remain pending, report that partial
result and preserve the CAP. Do not delete it, recreate it, change visibility or
retry uncertain contributor writes automatically. No automatic compensation.
Existing helper safeguards remain authoritative; this guide grants no readiness
override and makes no claim of live acceptance of the contributor loader.
