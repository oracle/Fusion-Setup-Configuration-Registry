# Field Service service-origin authorization

This temporary recipient check covers the six packaged Scheduling and Dispatch
task runners: Activity Types, Resource Types, Work Skills, Work Zones, Time Slots,
and Shifts and Schedules. It addresses their exposure to
`fscr-cwe918-20261107-037` and `fscr-cwe918-20261107-040`. It does not close the
shared Core findings, the direct Core CLI path (`fscr-cwe522-20261107-050`), or
CDP exposure. Those remain **OPEN under Core / Central platform ownership**.

## Runtime behavior

Approved independently enrolled profiles execute through the current public Core
authentication and HTTP functions. A missing future Core validation hook does
not disable these workflows. Field Service temporarily owns the bounded client
invocation/retry loop so it can check trust before credentials, renewal and every
send. Invalid or unenrolled profiles still fail closed. This restores approved
REST execution; it does not waive the independent-enrollment prerequisite below.

## Enrollment prerequisite

The selected environment must already have a valid private OAuth enrollment,
including its standard `fusion_origin`, issuer and approved client ID. In that
same private enrollment, an environment administrator must independently approve
and provision `service_origins.field-service`. For example, the environment entry
contains these additional origin fields (illustrative, not deployable values):

```json
{
  "fusion_origin": "https://fusion.example.invalid",
  "service_origins": {
    "field-service": "https://approved-field-service.example.invalid"
  }
}
```

Retain the existing issuer, endpoint paths and client-ID enrollment fields.
Core's fixed private OAuth policy reader supplies this entry; no policy path,
pin or exemption may come from project artifacts, CLI overrides or the selected
properties file. Use the existing private policy location and protections:
user-owned private directory and single-link private regular file. Do not put
the enrollment or populated properties in the repository.

This is a temporary Field Service interpretation of the `service_origins` field;
the current Core enrollment CLI does not provision it. Missing central support
does not authorize auto-enrollment. If the administrator cannot provision an
independently approved entry through the organization's controlled process,
leave the route blocked and escalate to Core. Never copy the selected profile's
URL into the policy as an automatic remedy. An enrollment refresh that removes
the pin blocks the next guarded operation.

Pins are HTTPS origins: scheme, hostname and optional port, with no resource
path, query, fragment or embedded credentials. The profile's `fs_restBaseUrl`
may retain its supported base path, but its origin must match the pin. HTTPS
syntax, a matching preview checksum or token context alone is not approval.

## Enforced boundaries

- The common runner snapshots a bounded regular properties file privately.
  Linked/nonregular inputs, malformed properties and profile-supplied keys
  beginning with `_` are rejected. No internal routing authority is accepted
  from profile content.
- Before hashing the target or performing preflight, the runner verifies the
  private service pin and Core's issuer/client/standard-Fusion identity checks.
  Missing, malformed or mismatched enrollment blocks preview and execution.
- Each preflight GET, write and verification GET snapshots and validates the
  checked profile again before invoking the Field Service REST adapter.
- The adapter is guarded when invoked directly too. It checks independent trust,
  effective request context and final URL before token acquisition, immediately
  before each REST request, and before renewal following a read HTTP 401/403.
  It checks again after renewal before sending the retry. Core still implements
  token/cache access, URL/header/body handling, HTTP and redirect enforcement.
  The bounded local loop permits one read renewal/retry; writes and calls with
  an explicit access token are never automatically retried.
- Core receives values parsed from the frozen snapshot. Editing the original
  profile during a run cannot change the target sent to Core. Core still rejects
  absolute request URLs and redirects that leave that selected origin.
- Origin-authorization failures are `auth_authz` blockers, not HTTP 404 absence.
  They stop the batch even for tasks permitting independent API failures.
  Verified progress remains available; restoring trust does not authorize
  replaying completed or uncertain writes.

Approved profiles retain their payloads, target fingerprints, preview digests
and approval workflow. Profiles without independent service enrollment now
intentionally fail closed. This does not enroll a real environment, contact a
service, grant execution approval, or activate protection in an unmerged copy.

## Temporary architecture exception: FS-ORIGIN-ARCH-001

| Field | Scope and conditions |
| --- | --- |
| Status | Temporary exception requested and authorized for this local restoration by the user on 2026-11-26. Required organizational merge approvals are not asserted. |
| Owner | Field Service Scheduling and Dispatch maintainers. |
| Required reviewers | Responsible Field Service Lead/SME and FSCR A-Team/Core reviewer. |
| Exact deviation | `scripts/rest_client_status.py:run_core_client` retains the client invocation, one read renewal/retry and response orchestration otherwise owned by Core. |
| Covered callers | Only the six Scheduling and Dispatch runners and their fixed Field Service REST adapter. |
| Reason | Current Core has no supported per-request validation hook. Removing this loop would either remove trust checks at internal renewal/send boundaries or disable approved workflows. |
| Accepted risk | Local orchestration can drift from Core behavior; this is an architecture deviation, not a completed centralization fix. |
| Review trigger | Every change to this adapter or the Core client/authentication contracts, and before each merge carrying this exception. |
| Removal condition | Core delivers and documents equivalent origin enforcement and a supported validation contract, and positive/security regression tests pass against that actual implementation. |

The exception permits no weakening of origin, issuer, identity, approval, private
profile, token-cache or redirect checks. It does not permit unguarded fallback,
extra retries, automatic write replay, profile-derived enrollment or private
Core helper calls. Authentication, credential storage and HTTP implementation
remain public Core services. Existing payloads, target fingerprints and approval
digests remain unchanged for approved profiles. The tests must cover successful
approved execution as well as rejection, revocation around renewal, redirect
rejection, snapshot preservation and no write retries. Review the local loop
against Core whenever either changes; do not expand it into a generic client.

Retain `FS-ORIGIN-ARCH-001` as **a documented temporary architecture exception**;
do not report the duplication as structurally resolved. The earlier blocking
refactor's readiness/security reports describe superseded source and must not be
used as current evidence. This exception closes no shared Core security finding
and grants no merge, deployment or external-operation approval.

## Core handoff

Replace this temporary guard with Core's supported validation interface when it
can enforce independent service-origin authorization centrally. Keep the call
before target fingerprint generation and the regression tests for every REST
boundary. The replacement must check before token acquisition, immediately
before initial dispatch, before read-token renewal and immediately before retry
dispatch, propagating validation failures without sending. A possible public
contract is `run_client(..., request_validator=callback)`, with
`callback(effective_properties, final_url)`; it is a proposal, not a current Core
API. Core remediation must also cover other callers and the direct CLI;
passing the Field Service tests is not shared Core closure.

The original service-origin mitigation stash is separate from this change and
must not be applied, dropped or rewritten as part of this implementation.
