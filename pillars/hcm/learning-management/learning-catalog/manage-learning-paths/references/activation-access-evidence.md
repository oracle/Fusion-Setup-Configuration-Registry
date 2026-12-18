# Learning Path activation access

## Customer-pod access validation

Use the packaged `access-contract.json` and the declared access evaluator.
Bind evidence to the current signed-in subject, complete exact-user roles,
target, operation, request and expiry. Explicit denial takes precedence.
Successful GETs, writable fields and action hints do not establish write access.

The packaged activation mapping associates the HCM Integration Specialist job
role with the all-catalog-items REST duty
`ORA_WLF_REST_SERVICE_ACCESS_ALL_LEARNING_CATALOG_ITEMS` and privilege
`WLF_REST_SERVICE_ACCESS_LEARNING_CATALOG_ITEMS_PRIV`. This is a bounded skill
mapping, not certification of every tenant's grants. Validate the current
principal through the existing access workflow; do not infer custom/inherited
roles, child-delete permissions or UI access from this mapping. Missing or
conflicting access evidence follows the task's existing blocker path. Request
target-specific evidence from the customer's security administrator when needed.
No source checkout or private documentation access is required.

## Bounded mapping

The existing `ORA_HRC_HUMAN_CAPITAL_MANAGEMENT_INTEGRATION_SPECIALIST_JOB`
mapping may establish functional access for the task's Draft-to-Active root
status PATCH. It retains its existing all-items scope. This is a task operation
classification of an existing REST permission; no tenant role or grant changes.

Do not add activation to the Learning Specialist REST Services duty merely from
its older specialization REST grant: the packaged mapping does not establish the method
permission required by the update handler for that duty. Learning Specialist,
custom/inherited roles, retirement, deletion, child mutations and reconciliation
gain no automatic mapping from this mapping.

Require exact current Draft identity, live writable status PATCH registration,
enabled Active value and supported transition, complete graph/content/language
checks, assignment impact, final live captured records and Core's single exact
load approval. Action hints alone are not permission evidence. Loader access
retains its independent assessed policy and `grantsVerified: false` disclosure.
Read back Active and the unchanged structure after a successful load. No
automatic retry of an uncertain write and no new execution route are introduced.

## Live activation capture

For Data Loader activation, final preflight binds `capture_fingerprint` to the
current session's `captured_records`, as creation does. Do not supply a retired
archive hash to make an activation pass. The task's assisted final validation
must compare every populated captured row and header with `prepare_row` using
fresh metadata and the exact current object. Require one root PATCH, the
selected existing number, `ORA_ACTIVE`, `RangeMode=UPDATE`, and only the
preserved or explicitly selected languages. Reject child rows, additional
roots, unexpected headers, new import keys, changed identity or other edits.

The capture digest proves binding only; it cannot replace access, graph,
content, language, lifecycle or impact findings. Missing, changed or stale
capture evidence blocks final approval. Keep the captured records and proof in
the live process, and let Core serialize them after its single approval.
