# Learning resource Set access handoff and verification contract

## Execution boundary

Learning Resources owns accessible-Set assessment and the blocked resource
request. It does not own user-to-Set grants. The security administrator must
select a supported administration workflow and complete its own target-contract,
identity, privilege, duplicate, payload, approval and readback checks. This
reference supplies no executable grant payload or direct-write instructions.

The handoff must identify the intended user and existing Set explicitly. Do not
infer a target user from the acting administrator, map all Sets, provision roles,
or change filtering as an automatic recovery. Preserve unknown HCM context
support as a blocker for the security owner.

## Target-user verification

After the administrator reports completion, resume the consuming resource task's
declared accessible-Set read through Core REST and Core authentication:

- Read the task's existing `hcmSetsLOV` route with the target user's verified
  session, bound to the selected Fusion environment and current identity.
- Complete bounded pagination; failed, partial or search-only results never
  establish absence or complete access.
- Require the explicitly selected SetId in that user's current results. A Set
  name, administrator lookup or role name alone is insufficient.
- If the selected Set remains absent, preserve the owner receipt and blocked
  resource inputs. Return to the security owner for reconciliation; do not
  repeat a grant, broaden access or invent another execution route.

Only after that check may the supplier, classroom or instructor task resume its
normal template, reference, same-Set dependency, approval and readback steps.
Any separate filtering change must use the existing Profile Options owner and
its own concrete scope and approval. It is never implied by an empty lookup.
