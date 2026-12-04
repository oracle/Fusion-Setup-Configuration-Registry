# Preferences account and project-output boundaries

These task-owned adapters accept only `IEX_MANAGE_COLLECTIONS_PREFERENCES`.
They add consumer preconditions to the existing routed workflow; Core owns OAuth,
its external cache, HTTP, Data Loader and Task Hook approval. Shared owns task
export creation, polling, download and naming. Never invoke another task's adapter,
broaden this task's operations or substitute these guards for native validation.

## Acting account

The active workflow supplies the selected account as `expected_username` (CLI:
`--expected-username`), without storing a password or token. Before business reads,
exports, imports and status requests, `authenticated_actor.py` verifies the exact
in-memory token through the public Core REST interface:

`GET /hcmRestApi/resources/11.13.18.05/selfDetails?fields=Username`

Accept a nonblank root Username or exactly one items entry and hasMore=false.
Reject duplicate JSON keys, mixed shapes, ambiguous/missing identities and failed
responses. The configured user field and successful login are not actor evidence.
Bind all selected properties and retain the original token object in memory.
Every replacement token must resolve to the same account before a business
request. A different account or context stops the request. If no account has
already been selected, resolve it before the existing operation preview and bind
that account to the normal approval. No second approval is introduced.

Only the account needed by the normal preview/preflight and sanitized outcomes
may be retained. Do not persist the selfDetails response or put tokens in command
arguments, logs, receipts or project files. Do not decode tokens or inspect the
Core cache. This is a consumer account check, not a change to global cache keying.

The maintained Oracle HCM REST guide (checked
20 November 2026 through the current HCM API documentation entry point) documents
[Self Details](https://docs.oracle.com/en/cloud/saas/human-resources/farws/api-self-details.html)
and [GET selfDetails](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-selfdetails-get.html).
The resource version 11.13.18.05 is the API path, not the target pod release.
Selected-pod availability and effective privileges must pass the actual gate;
these public references do not qualify the new route live. Identity failure stops
before business requests and does not authorize login, retry or a fallback API.

## Required entry points after router and Run Book selection

All commands run in their own dedicated single-threaded process. Use the selected
project explicitly. Paths below are relative to this task's directory.

| Selected workflow operation | Task-owned entry point |
| --- | --- |
| Offline manifest, normalize, build, validate, determinism, rollback or reconcile | `scripts/guarded_fsm_adapter.py --project-id <project_id> -- <normal adapter arguments>` |
| Shared task export | `scripts/guarded_task_export.py --task-code IEX_MANAGE_COLLECTIONS_PREFERENCES --project-id <project_id> --expected-username <selected-account> <normal Shared export options>` |
| Core FSM validation | `scripts/guarded_data_loader.py --task-code IEX_MANAGE_COLLECTIONS_PREFERENCES --project-id <project_id> --expected-username <selected-account> validate_data_load_file -- <normal Core validation arguments>` |
| Core preflight and approved initiation | Same Data Loader entry point with `upload_and_initiate` and native arguments |
| Explicitly requested Core status/results | Same Data Loader entry point with `get_data_load_info` and native arguments |

Template-only remains the default export mode. Use --data only when the selected
workflow authorizes setup-data export. An identity check does not authorize an
export or prove business privileges. No actual token may be passed through a CLI;
explicit token objects are supported only by the documented in-process interfaces.

The loader adapter permits only one FSM ZIP and the exact task-routed preflight.
Its native fingerprinted preflight retains authenticatedUsername and
selectedTaskCode. Approved initiation requires that retained preflight and the
original Core Task Hook envelope. Core still validates archive SHA, target,
Run Book, privilege, preview and approval. Never edit an approved envelope or
reuse an old approval after the actor, context or artifact changes. The guard
adds no retry; retain status and external IDs after an uncertain outcome.

## Project paths and partial failures

Validate an existing project and every output destination before authentication
or offline dispatch. Reject project traversal, _template, paths outside that
project's artifacts/exports, linked directories and non-regular or hardlinked
approved inputs. Export outputs must stay under the selected project's exports.
Offline source documents may be explicitly supplied from elsewhere; output files
must stay inside the selected project. Do not expose an approved-root override.

For each output allocate a fresh private run directory, hold its directory
identity, and execute the existing writer relative to that held directory. Verify
visible identity before and after the writer. Existing outputs are never replaced.
The actual returned path includes the fresh directory: use guardedArtifactPaths
for subsequent offline stages and native returned paths for preflight/exports.
Do not assume that the originally requested filename was written directly.

Determinism retains both native candidate ZIPs in fresh project artifact directories
and compares their SHA-256 values; no temporary candidate escapes the project.
Keep native Loader/offline partial artifacts and remote ProcessId/requestId information after failure;
never replay Fusion work to repair a filesystem or token-log failure. An unpublished incomplete export is cleaned only inside its own fresh private directory;
a completed export survives token-log failure. Restore
wrapped public interfaces and the working directory on success and failure.
Unsupported filesystem capabilities stop before authentication. These boundaries
assume a trusted workspace owner, not a hostile privileged process modifying a
held private directory. They do not qualify other skills or global Core behavior.

For routed implementation work, do not bypass the guards by directly invoking
the underlying offline runtime, Shared exporter or native loader CLI. The offline
runtime remains independently usable in isolated developer tests. Keep Run Book
and Task Hook operations on their existing declared Core workflows.

This delivery remains updates/restoration only. Preserve all omitted Preferences,
unrelated rows and Methods-owned settings. These guards add no create, delete,
clearing, business-policy default, lookup membership or runtime-behavior claim.
The new guarded route requires its own live qualification; historical live
campaign bindings are not transferred to this source revision.
