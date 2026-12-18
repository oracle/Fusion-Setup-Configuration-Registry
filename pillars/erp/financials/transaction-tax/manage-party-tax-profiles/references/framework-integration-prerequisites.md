# Framework integration prerequisites

This ERP contribution owns Manage Party Tax Profiles business rules, BU/LE FSM
preparation, third-party/site preparation, local artifact preservation and task
tests. The FSCR framework team owns core and shared services. The ERP-only
replacement for MR 3190 must not alter those services or copy their proposed
implementations into the pillar.

## Central proposals separated from this contribution

| Framework area | Proposal requiring central review | Task boundary |
|---|---|---|
| Project workspace services | Public descriptor-safe workspace interface and output validation for delegated services and usage logs | Task helpers retain their existing local `--workspace-root` checks. They cannot certify output containment inside another service. |
| Data Loader | Workspace-bound sample staging/publication, diagnostic destinations and associated load-session/processing contracts | Continue to use mandatory Data Loader and Task Hook. Use only published arguments; a required unsupported control blocks the affected operation. |
| Shared FSM export and REST clients | Selected-project output validation and bounded export/resume destinations | Continue through shared exporters and the central REST client. Do not duplicate transport, export mechanics or route around a missing required guarantee. |
| Runtime service | Reviewed interpreter/helper allowlisting and isolated startup launcher | No task-local fork of a generic runtime service. Follow the selected checkout's central execution contract and host trust prerequisites. |
| Authentication and Run Book | Selected-subject cache binding, centralized identity proof and production HTTPS transport guard | Core auth retains ownership of credentials and identity. No token parsing, cache migration, account switching or alternate transport in this task. |

The stronger guarantees above were included in the original MR's framework
changes. Removing those changes from this contribution does not establish that
the guarantees exist in the target branch. If a workflow depends on one, obtain
the central team's approved interface and implementation first. Do not weaken
the workflow's required controls or label an unsupported live operation ready.

Offline PTP normalization, package construction and semantic reconciliation can
be tested independently with synthetic artifacts. Such tests prove the task
behavior exercised; they do not prove central authentication, network transport,
workspace isolation, live import, or persisted-state behavior. The tested source
revision and any external prerequisite gaps belong in the review evidence.

## Evidence needed to close the authentication prerequisite

The current central `token_cache_key` includes issuer/endpoints, client, target
service and scope. These checks establish an OAuth service context; they do not
establish which user was selected for this task. The current cache reader checks
that context and expiry without comparing an expected principal. Do not describe
the task's environment string or an offline supplied-evidence flag as user
identity verification.

Before a workflow that requires a selected principal can execute, the framework
owners must identify an approved public authentication contract that binds the
expected principal to cache reuse and refresh, with regression evidence for a
different user under the same client, issuer, target and scope. A mismatch must
stop the operation rather than switch users. The implementation must continue to
keep caches private, outside repositories/projects, and out of diagnostics.
Neither this reference nor a task-local token parser can satisfy that contract.

The merge audit must trace the actual selected authentication, transport and
artifact providers. An offline task test cannot close those provider checks.
Retain unresolved dispositions in the audit until the trace and evidence exist;
do not relabel them as not applicable merely because their owner is central.

## Approval and evidence

Repository-layer ownership is separate from Fusion execution authority. Every
live task request still uses its selected workflow, exact-artifact preview and
approval, diagnostics and fresh persisted-state verification. Never submit a
Fusion operation solely to validate this contribution.

This contribution is restricted to `pillars/erp/financials/`. No core/shared
implementation or separate framework contribution is included or requested by
this change. Record unsupported guarantees as limitations and block the affected
operation; this reference does not represent central-team approval.

## Task-owned preflight in this contribution

The [PTP delegation preflight](delegation-preflight.md) now checks declared
project outputs, protected source correspondence and local startup preconditions
before the selected handoff. It reuses task-local artifact I/O and does not
import central modules or launch the provider. Its explicit limits preserve
provider output/transitive-runtime checks and the selected-principal cache gap.
Do not equate LOCAL_PREFLIGHT_PASS with any unresolved security disposition.
