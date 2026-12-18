# Collections task-bound entry points

Use a dedicated trusted Python process with isolated invocation python3 -I -B.
The Collections parent is a required deployment dependency and pins the literal
task binding, native providers, effective actor, source files and project outputs.

| Purpose | Task entry point | Boundary |
|---|---|---|
| Read exact type/codes/translations or assess REST support | scripts/guarded_lookup_read.py | GET only; optional --assess-rest-contract; explicit expected account/project; Core transport and parent actor gate |
| Export exact task | scripts/guarded_task_export.py | Existing parent's contained export route; no arbitrary task or destination |
| Offline seven-command protocol | scripts/guarded_fsm_adapter.py | Existing parent's adapter containment; task descriptor and inputs bound |
| Core preview/approval/submission/status | scripts/guarded_data_loader.py | Existing parent's Data Loader guard; active Core/Task Hook contract unchanged |

Select project-id and expected-username explicitly for protected calls. Provide
only documented native arguments; use entry-point --help. Keep credentials out
of the repository/project. Export receipts and read evidence remain project
artifacts, never portable authorization. Refresh target/permission evidence for
restoration or another baseline. The rollback command requires --target-evidence for the fresh current baseline;
never reuse old context or privilege receipts. Restoration remains a separately
confirmed and approved candidate.

There is no direct write endpoint or fallback. Do not replace missing protected
dependency routes with browser operations, raw clients or other task wrappers.
Consumer checks do not resolve the parent's existing Core effective-user cache
holds, prove pod privileges or qualify a live candidate. Those remain independent
gates and must be reported when unverified.

## Supervised fresh-login execution

The task-owned loader/export entry points enforce explicit properties and
--force-login --no-open-browser before provider loading. Credential, authorization-code,
redirect and cache-path overrides are rejected. Help remains offline. This prevents
cache reuse in the supported route; it does not change Core cache storage or qualify
unattended execution. Reconciliation also rejects candidate/read-back metadata from
a different baseline environment, release or schema before evaluating row values.

The selected assisted route avoids the known Core cache-reuse identity gap.
Before every live read, export, Data Loader preflight/submission/status, or
Run Book command, pass the same explicit properties plus --force-login and
--no-open-browser. The read entry point requires --force-login. Existing native
export/Loader/Run Book CLIs already expose both flags. Do not rely on a preceding
standalone login or another invocation's cache.

Use an enrolled interactive PKCE profile with its registered loopback callback.
Before completing the first authorization URL, the operator must use a fresh
isolated private browser session and explicitly select the intended account.
No silent SSO, unattended login, client-credentials substitution, pasted code,
custom cache manipulation or token inspection is part of this route. The
service may retain its approved private external cache, but the next command
must again bypass reads with --force-login.

Run sequentially. Keep Collections actor verification on every protected
business request and every replacement token; a different effective account
stops. If another authorization URL appears in the same invocation, do not
complete it: preserve known process IDs and stop for the owning workflow's
recovery. Do not let a refresh or timeout resubmit a mutation.

This selects supported caller controls; it neither repairs Core globally nor
proves task write privileges. The governing Run Book, immutable candidate,
design confirmation, single execution approval, status and readback checks
remain required. Restore only through a separately qualified fresh candidate.

The same supervised cache-bypass pattern is delivered in the Revenue Management
SSP effective-periods skill; Payables Lookups delivers the actor-bound FSM
Data Loader pattern. Those are implementation precedents, not sources for IEX
business scope, privileges, values or importer semantics.

## Explicit REST assessment versus mutation

The selected Core Apps Common Lookups REST assessment uses
scripts/guarded_lookup_read.py --assess-rest-contract with the normal explicit
project, account, properties and --force-login --no-open-browser inputs. It
performs GET requests only, adds service-contract facts to the contained report,
and leaves permissionStatus unverified and writeReadiness BLOCKED. No method,
endpoint, request body or token can be supplied to turn this reader into a writer.

Follow lookup-contract.md for the separate code PATCH and nested-translation
findings. Do not reinterpret the reader's advertised methods as a live test PASS
or approval. A future selected Core REST mutation contract requires exact set
binding, verified authority, preservation and candidate-specific review. The
router's pending-project restriction still applies. FSM imports keep their
existing active Run Book/Data Loader route; no alternate submission or Core-path
write is introduced here.
