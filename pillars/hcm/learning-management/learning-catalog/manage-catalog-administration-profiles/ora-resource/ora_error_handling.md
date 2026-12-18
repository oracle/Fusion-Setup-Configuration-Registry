# CAP terminal results and write refusal

A completed read/proposal branch is not a Data Loader validation. Never translate its ALL_GOOD terminal into passed write rules. Shared approval/uploader negative tests retain this boundary.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAP-NATIVE-READY | terminal | 790 | terminal | none | CAP-NATIVE-DESIGN | stop | Stop at each exact preview. Later explicit stage approval permits one shared Common transfer or one shared REST child create after fresh baseline, expiry and binding checks; durable no-replay marker; independent linked attachment byte readback; no access inference |
| CAP-LQ-ARTIFACT | step | 740 | execution_gate | passed->CAP-LQ-READY | CAP-LQ-DESIGN | stop | cap_lifecycle_session evaluates captured one-row status PATCH with scoped authorization, current eligibility, target/Run Book and profile reservation. Core owns exact same-process preview approval and upload; session verification checks correlated loader outcome and independent root readback before releasing only this attempt lock |
| CAP-LQ-READY | terminal | 750 | terminal | none | CAP-LQ-ARTIFACT | stop | Return unapproved disposable-only preview; initiation alone is not verification, no general lifecycle rollout or migration claim |
| CAP-LIFE-READY | terminal | 640 | terminal | none | CAP-LIFE-DESIGN | stop | No-op/blocked or unapproved private preview; exact lifecycle target/payload consent before any execution; no read-to-write promotion |
| CAP-LIFES-EXECUTE | step | 660 | execution_gate | passed->CAP-LIFES-DONE | CAP-LIFES-INPUT | stop | After exact consent and frozen checks, repeat the declared lifecycle preparation reader and policy; require unchanged source/replacement, canonical key and metadata, fresh qualification, then recheck approval and binding before one shared REST update: native unused deletion uses canonical item PATCH and requires HTTP204; other lifecycle routes use ADF batch; exclusive approval-instance attempt and unresolved profile lock; no guessed preconditions, private transport or automatic replay |
| CAP-LIFES-DONE | terminal | 670 | terminal | none | CAP-LIFES-EXECUTE | stop | Part response confirmation is submitted only; retain uncertain markers and independently verify status, processing and migration before releasing profile lock |
| CAP-LIFEV-DONE | terminal | 700 | terminal | none | CAP-LIFEV-CHECK | stop | Separate submission/state/preserved-settings/processing/migration/business-effects stages; full verified resolution releases only this instance lock; no resubmission or automatic rollback |
| CAP-SEC-DONE | terminal | 550 | terminal | none | CAP-SEC-ASSESS | stop | Return sanitized not_requested/no_assignments_required/ready_for_handoff/blocked plan; unknown never means absent; write eligibility false |
| CAP-SECH-PREPARE | step | 570 | execution_gate | passed->CAP-SECH-DONE | CAP-SECH-INPUT | stop | Prepare only additive User.dat and unapproved Common handoff in owner-only external transient storage; no ZIP, import, grant, polling or approval transfer; Common/core gates remain authoritative |
| CAP-SECH-DONE | terminal | 580 | terminal | none | CAP-SECH-PREPARE | stop | Return sanitized private-handoff receipt only; validate retained bytes and fresh evidence before selecting Common Bulk User Role Provisioning; Common owns exact immutable import approval, submission and LDAP follow-up |
| CAP-SECC-DONE | terminal | 600 | terminal | none | CAP-SECC-INPUT | stop | Separate configuration, membership, provisioning and functional access outcomes; preserve configuration success on security failure; no silent downgrade or import retry |
| CAP-ORG-DONE | terminal | 520 | terminal | none | CAP-ORG-READ | stop | Return available-reference choices and complete/partial/failed status; no customer-footprint claim; explicit selected IDs feed local proposal only, never Data Loader validation or write approval; no raw restricted reference persistence |
| CAP-PDV-DONE | terminal | 490 | terminal | none | CAP-PDV-READ | stop | Sanitized criterion/member counts and baseline preservation; missing metadata or partial read is incomplete, not zero; NEEDS_PROCESSING pending; uncorrelated root success not job completion |
| CAP-PDL-READY | terminal | 460 | terminal | none | CAP-PDL-DESIGN | stop | Current captured-row evaluation with cap_contributor_session; exact same-process Core preview approval before one contributor loader attempt; no automatic retry or combined new-parent creation; initiation is not effective membership |
| CAP-PERSON-READY | terminal | 420 | terminal | none | CAP-PERSON-DESIGN | stop | Private preview only; exact immediate approval before dedicated shared REST contributor submit; durable attempt marker and readback; effective membership remains separately unverified |
| CAP-BATCH-READY | terminal | 380 | terminal | none | CAP-BATCH-DESIGN | stop | Retain unapproved batch preview; later exact consent before shared REST POST, then part verification and independent readback; no Data Loader approval reuse |
| CAP-I-DONE | terminal | 290 | terminal | none | CAP-I-READ | stop | Return sanitized root observation and child count completeness/limits; no job/access or write readiness inference |
| CAP-P-DONE | terminal | 50 | terminal | none | CAP-P-DESIGN | stop | Return draft/revision, source attribution, unknowns, next step and reply example; no external effects |
| CAP-R-DONE | terminal | 140 | terminal | none | CAP-R-GET | stop | Return complete accessible read result; no write eligibility |
| CAP-R-PARTIAL | terminal | 150 | terminal | none | CAP-R-GET | stop | Return partial/failed list with no total and safe next action; never claim completion |
| CAP-WRITE-BLOCK | step | 200 | execution_gate | unavailable->CAP-WRITE-UNAVAILABLE | CAP-SELECT | stop | Raw cap_workflow mutations stop; create/update/direct-person/lifecycle use separate exact-approved contracts; unqualified child and lifecycle operations remain unavailable |
| CAP-WRITE-UNAVAILABLE | terminal | 210 | terminal | none | CAP-WRITE-BLOCK | stop | UNSUPPORTED; report missing operation contract and shared safety requirements, zero side effects |
| CAP-CHECK-DONE | terminal | 195 | terminal | none | CAP-CHECK-LOADER | stop | Return assessed_writes_blocked with advertised metadata, unknown privileges/defaults and per-operation blockers; never approval-ready |
| CAP-CREATE-ARTIFACT | step | 240 | execution_gate | passed->CAP-CREATE-READY | CAP-CREATE-EVIDENCE | stop | Validate captured records with cap_create_session and cap_create_validation; bind current evidence/task/target/Run Book; return ordered rule results for the live Core preview; no adapter upload |
| CAP-CREATE-READY | terminal | 250 | terminal | none | CAP-CREATE-ARTIFACT | stop | Await exact-load approval only after all evidence and artifact checks pass; write_eligible false; no upload, automatic approval or submission |
| CAP-UPDATE-ARTIFACT | step | 330 | execution_gate | passed->CAP-UPDATE-READY | CAP-UPDATE-DESIGN | stop | cap_update_session validates captured sparse PATCH rows; bind current baseline/input/identity/evidence/target/Run Book and return ordered rule findings to Core; no adapter upload |
| CAP-UPDATE-READY | terminal | 340 | terminal | none | CAP-UPDATE-ARTIFACT | stop | Await exact-load approval with write eligibility false; Core owns same-process preview approval and upload; saved approvals never resume execution |

## Error Rules

| Failure Class | Situation | What Happens | Next Action |
|---|---|---|---|
| input_validation | Invalid selectors/proposal/file rows or incomplete intent | Stop before network, preserve missing facts without invented values | Request the exact missing/corrected field |
| catalog_mismatch | Stale/incomplete compiled graph or describe mismatch | Stop; no readiness override or alternate client | Resolve source/metadata mismatch and have a repository maintainer regenerate the registry |
| auth/authz | Shared login or GET rejected | Sanitize failure; never interpret denial as absence or write privilege | Use supported shared login/read-access recovery, no blind retry |
| transport/environment | Wrong target, forbidden redirect or failed shared request | Stop under shared configured-host policy; discard raw credential-bearing errors | Confirm configured target and authorized route |
| process_timeout | Metadata/page/auth exceeds budget | Terminate bounded shared-client subprocess; report partial list or failed exact query | Resume through a new bounded read; no complete/absence claim |
| approval_blocker | Missing create evidence, altered preview/artifact, missing exact approval or unsupported mutation | Raw cap_workflow refuses; only exact-approved current Core session may upload after cap_create_session or cap_update_session rules and exact same-session approval | Complete current session validation and approve its exact preview ID; no read promotion, alternate client or permission probe |
| artifact_persistence | Proposal/record write fails | Do not report saved; keep verified partial state | Explain what remains unsaved; do not silently overwrite history |

The current Data Loader session owns approval and upload. Never resume execution
from saved previews or envelopes. Lost/expired sessions require fresh validation
and approval; uncertain outcomes first require reconciliation. A receipt failure
after accepted initiation must report known external IDs, not no effects.
Shared recovery remains Core-owned. Separate REST/native-file routes retain
their own declared preview, approval and no-replay contracts.
