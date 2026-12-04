# Assisted SSP execution safeguards

Apply this reference before each live command for this task, including discovery,
export creation/download, Data Loader preflight/submission, and requested status
or verification. Authoring and offline period validation need no login or export.
Use the existing router, active Run Book, export and Data Loader approval gates.

These are caller preconditions for this assisted task. They do not repair or
replace the shared authentication, export or loader implementations. If a
precondition cannot be demonstrated, record the specific blocker in the project
and stop before the dependent operation. Do not waive an identity/path failure
as a business-rule exception or invent another execution route.

## Named account without cached-token reuse

The central cache binds issuer/client/target/scope, but not the requested Fusion
account. Avoid that reuse path for this task:

1. Retain the explicit selected environment profile, target host, intended Fusion
   account and active Run Book in the project context. A Run Book performer is
   not proof of the authenticated account. Keep credentials out of this record.
   Require an enrolled interactive authorization-code profile with effective
   `pkce=true` and its registered loopback callback for the named user.
   Client-credentials, unattended, non-loopback and other authentication modes
   are outside this task route; stop rather than substitute one.
2. On **every** public live CLI invocation pass the same explicit `--properties`
   path and `--force-login --no-open-browser`. Retain the same explicit
   `--run-config` on Loader preflight and approved submission. Do not rely on
   a preceding standalone login, implicit defaults or another invocation's cache.
   Do not supply `--access-token`, `--auth-code`, `--redirect-url`, a verifier
   or a custom cache override. Do not use a manual pasted-code fallback.
   Do not read, decode, copy, delete or modify the central token cache.
3. Before the user completes the first authorization URL emitted by that CLI,
   identify the required account and direct them to a **new isolated private
   browser session**. Existing private windows can share an SSO session; start a
   fresh isolated session. The user must explicitly select/sign in as the named
   account before submitting sign-in. Do not accept silent SSO or an account
   whose identity the user cannot verify. The CLI can continue immediately after
   its callback, so a confirmation obtained afterward cannot establish this gate.
4. Run one invocation at a time. Its freshly acquired token may remain only in
   the service's in-memory session for that invocation. The service may write its
   approved private cache, but the next task command must again force login.
5. If a second authorization URL appears within the same invocation, do not
   complete it. Cancel or let the callback wait fail; preserve known external
   IDs and partial outcomes. Do not let automatic renewal select another account
   or resubmit a mutation. Follow the owning service's diagnosis/retry route;
   uncertain outcomes must be reconciled before any new mutation is approved.
6. Changing account/profile/Run Book invalidates the task's execution context.
   Stop and use the governing workflow to establish new preflight and approval.

The public `--force-login` flag bypasses cache reads; `--no-open-browser` prevents
an unattended browser-session reuse. This is **user-supervised account assurance**,
not machine verification of an OAuth subject. Repeated sign-ins are intentional.
An unattended or automatically principal-verified execution mode is not offered.

## Exclusive export destination

The shared exporter accepts broad output paths and can overwrite them. For SSP,
use only its separate public `create_setup_task_csv_export.py` and
`get_setup_task_csv_export_result.py` commands, as declared by
`shared.setup-export.task-level-export`. Do not use default discovery destinations
or the combined helper's generated filenames for this task.

Before creating an export job or downloading any result:

1. Resolve the initialized project's canonical root and its `exports/` directory.
   Use standard OS filesystem inspection to reject traversal, symlinks, junctions
   or other reparse points in the selected directory and its ancestor chain.
   Verify that untrusted users cannot replace or rename those ancestors.
2. Create a new unpredictable directory **exclusively** below that project's
   `exports/` for this export attempt. Require current-user ownership and a private
   ACL (or mode 0700 on POSIX), with no untrusted write access. Creation must fail
   if the directory already exists; never use an existing directory as a new run.
   Its sequential create/result calls may use that same attempt directory;
   later attempts require a different new directory.
   Use a trusted local filesystem, not a shared/synchronized directory with
   uncontrolled writers. Do not change unrelated directory permissions.
3. Permit only this task's sequential writer in that directory. Choose fixed, simple
   basenames for the receipt, data ZIP and process log; resolve each under the
   verified directory and require **each destination this invocation can write
   to be absent**, including dangling links. Preserve the earlier create receipt
   when downloading the result. Do not derive names from external payloads or
   profile labels.
4. Give the create command an explicit `--output` receipt path. Give the result
   command both an explicit `--output` ZIP path and `--log-output` path, even when
   a log was not requested. Recheck that invocation's destinations immediately
   before it runs. An existing destination requires a new version/attempt directory, not
   overwriting, deleting, redirecting or silently repeating an export POST.
5. Keep the directory private and exclusive throughout the invocation. If its
   ownership, permissions or entries change unexpectedly, stop; preserve the
   returned process ID and inspect the outcome before retrying. A new local
   download directory does not authorize a new export job.
6. After download, require only the expected regular, single-link files within
   the same canonical directory. Record their paths and checksums, plus actual
   export status and identity evidence when supplied. Inspect ZIP members without
   extracting them into arbitrary paths or executing content. Complete the
   existing schema, preservation and domain checks before Loader preflight.

Private ownership, trusted ancestors, absent leaves and a single writer prevent
an existing file/link from reaching the broad writer in this supported route.
A path-string check alone is insufficient. This is not an atomic no-follow
guarantee for hostile shared directories or concurrent same-user/admin tampering;
those contexts are outside the trusted-workspace assumption and must not be used.
The artifact registry's artifact-path validator is not an export-path validator.

## Conditional Loader retry in the same approval

The governing Data Loader can retry initiation once after HTTP 400/action error
`27503`, using the same uploaded ContentId and removing only `runID` and
`runBookTaskCode`. Its public CLI has no switch to disable that branch. The active
Run Book remains the local workflow and approval context; the fallback may leave
this load without backend Run Book association.

Before the existing approval report, disclose this exact fallback together with
the selected environment, account, operation and immutable artifact. Keep the
helper's authoritative report unchanged. Include the disclosure in the public
Task Hook preview input's `finalData` before preview generation, and retain the
returned preview and the user's response through the existing project services.
The **single normal approval** must cover both the reviewed load and this specific
conditional retry; do not add a second approval cycle for the same action.

If the user excludes that fallback, qualification of the approval is ambiguous,
or backend Run Book association is mandatory, stop **before submission**. Do not
promise to intercept the retry after launch or remove the Run Book from preflight.
This is an assisted consent gate, not a Loader-enforced consent flag. It does not
authorize another upload, a changed artifact, another environment/account, any
other retry condition or a retry after an unknown/partial outcome. Retain the
original ZIP, preflight and returned approval envelopes unchanged.

## Evidence and handoff

Record the selected nonsecret account/profile/host/Run Book, supervised fresh-login
method, resolved export directory, ownership/access checks, absent output paths,
single-writer condition, returned process IDs and final file checksums. Record
failed preconditions and partial outcomes without credentials or token contents.
Register evidence and token usage through the existing project services.

Use `core.project-mgmt.artifact-registry-manager` for new preparation/evidence
artifacts under `artifacts/`, preserving its exclusion of export destinations.
Keep the reviewed ZIP and returned preflight/Task Hook objects immutable. Data
Loader's own current-limit, archive-integrity, environment and Run Book checks
remain authoritative on approved submission. Fresh login does not authorize
source rebuilding, another import, or an extra approval for the same load.

No SSP transport, cache, generic writer, loader or polling implementation is
provided. Use only the declared public service interfaces. If a selected CLI
does not support the required flags or a workspace cannot meet the preconditions,
stop with that execution limitation instead of dropping the safeguards.
