# Goal Management mutation execution boundary

Goal Management writes must use `core.data-loader` and its current supported
operation contract. `goal_management_rest_executor.py:execute`, `_execute` and
`_core_send` reject direct writes with `DIRECT_REST_MUTATION_UNSUPPORTED` before
authentication, callbacks, evidence-file creation or transport. Existing REST
approvals and saved recovery choices cannot override this boundary.

The retained preview, payload, reference and batch helpers are offline domain
validation only. They do not authorize or submit REST requests. Preserve their
required-field, identity, duplicate, lifecycle, concurrency and dependency checks
when preparing the loader handoff. Never relabel a REST envelope as an HDL package.
Use current Core metadata and the exact registered operation to prepare the load.
If no supported loader contract exists for a requested action, return a capability
gap; do not claim that the operation completed or invent loader support.

Use [loader validation](loader-validation.md), including `GuardedApproval`, for
all generated and supplied sources. Core owns the immutable artifact preview,
execution approval, submission and result evidence. Keep owning-task preflight,
privileges, current metadata, exact target identity and post-write verification.

Use [the HDL recovery contract](mutation-routing.md) on loader failure and retain
sanitized diagnostics. Reconcile partial, submitted or unknown outcomes before a
new attempt; do not offer REST or silently retry.
Read/search, including the declared read-only advanced-search POST, remains
available. Delegated ESS, FSM and Common provider workflows retain their owning
contracts and must not use this disabled mutation executor.
