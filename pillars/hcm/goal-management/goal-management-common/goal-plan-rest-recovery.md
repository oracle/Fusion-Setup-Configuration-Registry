# Goal Management loader failure recovery

Direct REST recovery is disabled for all Goal Management owners and child scopes.
`offer_rest_recovery`, `record_rest_recovery_choice` and
`validate_rest_recovery_choice` reject with `DIRECT_REST_MUTATION_UNSUPPORTED`.
Persisted decisions and old approvals cannot re-enable direct execution.

Record the classified loader failure, exact owning task, environment, operation,
scope fingerprint, dispatch state and sanitized evidence. Use the shared HDL
selector to evaluate FSCR after a native failure with confirmed non-submission.
Reconcile unknown or partial submissions before reassessing the loader route. Never replay a failed submission automatically. Preserve the
existing business validation, current metadata and Core approval requirements.
No supported loader operation means a capability gap, not permission to use REST.
See [mutation routing](mutation-routing.md) and [loader validation](loader-validation.md).
