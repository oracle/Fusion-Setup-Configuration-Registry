# Durable completion and Learning search indexing

The Catalog-owned `self_paced_completion` engine and live
`self_paced_completion_owner.Owner` implement the post-load workflow. They collect
their own current evidence, pass processing findings explicitly to readback and
settlement, dispatch approved ESS jobs through Core, and check specialist search.
Do not replace this continuation with a temporary script or stop at a ready handoff.

The current [existing-item update contract](existing-item-updates.md#completion)
adds automatic zero-usage Public metadata-update verification while preserving
Web URL, PDF and AICC associations. Both create and update monitors select the
same receipt-bound engine. Draft-only metadata updates need no ingest or media
job. Course relationships remain pending until their separately routed Course
workflow completes; the SPL receipt is retained and never replayed for that work.

Batch `--monitor` continues automatically when the loader becomes terminal,
including task-qualified Warning reconciliation. Resume an already accepted load:

```text
python3 self_paced_batch_runner.py --project-root <project> --batch-manifest <original-manifest> --checkpoint <accepted-checkpoint> --complete --dry-run
python3 self_paced_batch_runner.py --project-root <project> --batch-manifest <original-manifest> --checkpoint <accepted-checkpoint> --complete
```

The dry-run makes no network requests or submissions. The second command uses
the original receipt and current owner reads; it never starts another import.
Single-item recovery uses `self_paced_session_runner.py --complete --project
<project> --request <original-request> --evidence <original-evidence> --checkpoint
<accepted-attempt>`. Add `--dry-run` for local planning. The single-item monitor
also continues when original evidence is supplied, unless `--check-once` was chosen.

## Public create contract

`spl.public-create.v1` is the bounded automatic owner contract for Public creates
with one direct Web URL or AICC launch URL. The owner verifies all of these facts:

- Current verified identity/read access and the exact target/Run Book.
- Current complete registration/Describe matches the accepted registration
  fingerprint, and the selected content type is still enabled and effective.
- Independent number/ID recovery, exact parent values and publication flags,
  exact source URL/content association, and preserved values all pass readback.
- Web content has derived Active/Y; AICC content has Active/P and the external
  player. These fields are read, never patched by completion.
- Complete usage metrics are zero, where-used is empty, and complete messages
  and change requests are empty. No pending/error condition is overridden.

The shipped URL create contract owns the synchronous behavior; current metadata
and exact runtime observations qualify this operation. The owner records these
facts under source_contract, deployment_contract, target_configuration and
operation_completion_contract. Registration correspondence is a wire-contract
check, not a claim that every deployed binary matches a historical source label.
No historical review is retimestamped. Nonzero learner impact, an existing-item
change, unsupported type or incomplete current reads requires its separate owner.
Customers are not asked to construct technical pass flags or supply a generic
processing-review file for these supported creates.

When verifying the original accepted submission, assess its immutable snapshot
and nested format/language resolution at `submission.validated_at`. Propagate
that timestamp through `self_paced_state.assess` and `proposed`; using current
time in a nested check would incorrectly expire an already accepted receipt.
Current identity, registration, content, processing and search observations
still require fresh evidence. Do not refresh or alter the original request or
its evidence to resume completion. New load preparation still rejects expired
reference choices.

Completion retains `registration-check` evidence before comparing the current
registration with the accepted fingerprint. A mismatch reports
`SPL-COMPLETION-REGISTRATION`, retaining the current contract and mapping audit.
This is a receipt-recovery blocker, not a request to approve or repeat the
accepted action. Restore the accepted contract or qualify a supported recovery
path with the registration owner; do not replace the saved submission fingerprint
with the current one or weaken the comparison to ignore changed child sections.

Uploaded files additionally require exact server attachment identity, filename, MIME, category, datatype and
reported raw length, plus a successful receipt-bound media job with
the exact approved class parameters. Recovery uses the accepted file identity
and current server metadata; it does not require the old temporary upload file to exist.
Pre-import source validation remains strict and unchanged.

## Execution and recovery

Read the original stored ESS plan and validate its hash, receipt, target,
principal, Run Book, capture fingerprint and supported payloads. Preserve this
plan during recovery even when the planner has changed. Reuse previously
disclosed consent; load-only remains deferred. Missing/changed consent requires
one exact remaining-job approval under the existing Learning policy.

1. Read complete Core load status and diagnostics; reconcile each uploaded row.
2. Run each required media class once through Core, then read the exact file
   and processing state independently. Preserve the loader's raw Warning.
3. Build fresh owner findings and pass them explicitly to `readback.assess`
   and `settle_attempt`, including the same optional language qualification through
   processing evaluation and Course handoff. DFF row splits use the ordinary
   [derived readback rule](derived-readback-contract.md). Every affected item must pass before indexing.
4. Check recent ESS jobs with exact parameters and predecessor timing. Track an
   eligible existing request. Unknown active parameters block a new submission.
5. Validate the Core ESS envelope, reserve exclusively before dispatch, submit
   once, retain its ID immediately and poll it. A reservation without an ID
   remains uncertain and cannot be retried. Existing journal IDs are rechecked.
6. Query the bounded specialist index route and require the exact authoritative
   number and ID. A positive identity match proves that item's visibility only;
   it does not authorize general title discovery or prove absence/uniqueness.

Supported Active URL-only creates disclose one Learning index ingest without
a media predecessor. File batches disclose one media job per class and one
`fa-hcm-learningitem` ingest. Explicit Draft URL creates have no index default.

Poll at 30 seconds for at most 30 minutes per job. Interrupting stops local
checks and remaining jobs, preserving accepted server work and the request ID.
Failure causes/error fields override a sparse SUCCEEDED state. A sparse RUNNING
state remains pending. Preserve Core's raw state and normalized classification.

`completed` means all requested item checks, approved jobs and exact specialist
search matches passed. `search_verification_pending` means indexing succeeded
but search remains unverified; resume reads rather than ingest again. Missing
evidence, actual pending work, failed jobs and uncertain dispatch have distinct
diagnostics. Saved receipt/journal recovery never authorizes a create replay.

## Pending publication and partial results

Core may return a generic `{MESSAGE}` placeholder in `MessageText` while the
fallback `Message` contains the structured HTTP fault. The SPL load observer
retains only bounded 5xx status codes and exact item-versus-batch attribution;
remote bodies remain outside customer results. `SPL-LOAD-SERVER-ERROR` is a
Fusion API failure, not invalid customer input. Independent readback still
records every item's actual state. A server-error row cannot settle or trigger
indexing even if its requested fields subsequently appear; reconcile the failed
receipt before a separately qualified correction. Unaffected rows keep their
independent outcomes.
When complete Core errors still lack the underlying exception, prepare the
[activation diagnostic handoff](activation-diagnostics.md); it records the
diagnostic-test execution gap rather than inventing an automated fallback.

A new staged URL trial retains final Active intent. Verified Draft/Y/N with
ready content reports `AWAITING_ACTIVATION` and an exact same-item activation
handoff under [URL lifecycle](url-publication-lifecycle.md). The Draft load is a
settled phase, not completed publication. Defer audiences, indexing and Course
handoff until activation has independently verified. Activation needs fresh
existing-item checks and its own Core preview/approval; no creation replay.

Content status and parent publication are separate checks. When the requested
parent is Active but the independent parent read is Pending Processing with
Draft=N and Published=N, while identity, content and preserved fields pass,
readback reports `AWAITING_PUBLICATION` and completion records
`SPL-PUBLICATION-PENDING`. Other mismatches retain their ordinary row differences.
An audience selection cannot hide a lifecycle or content mismatch. Reports show
the parent status and publication flag alongside content status.

A row failure retains its fresh readback and sanitized diagnostic, then the
engine checks the remaining independent rows. Shared authentication/identity or
receipt-binding failures stop the shared read boundary. A blocked batch does not
dispatch indexing or present an incomplete aggregate audience load for approval.
Previously submitted media jobs remain receipt-bound and are tracked rather
than repeated. Resume recomputes row outcomes and handoffs from current reads;
old diagnostics remain historical, and dry-run output is a plan, not a fresh
verification of saved rows.

For a Pending Processing parent with Active Web/AICC content, inspect the exact
messages, changes and retained catalog job status through the declared owners.
A successful coordinator job alone does not prove the item was selected or
published. A media/index rerun is not a publication repair. If no qualified
correction route exists, preserve the item and original receipt and record the
Fusion publication blocker for the Learning owner. Do not replay creation, patch
derived flags, or assume a generic status-only Pending-to-Active update is
supported. Any newly qualified correction still needs its own exact Core preview
and approval.

Use a provisioned Python runtime with `cryptography` for live identity checks.
`SPL-AUTH-DEPENDENCY` identifies a missing local library; repeat sign-in does not
fix it. Missing verification support never falls back to unverified token claims.
