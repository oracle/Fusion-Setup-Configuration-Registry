# Customer-pod capability discovery

Use the current target and principal under the active project workflow. Do not
require a customer to know internal BO IDs, prove a previous success, or confirm
that an advertised skill capability exists.

## Data Loader

The unfiltered `dataLoaderBusinessObjects` listing and Core's `findDataLoaderBos`
finder can expose different registered sets. An empty exact match in the
unfiltered listing alone does not prove a custom REST BO is unregistered.
For each required discriminator, use Core's `find_business_objects` /
`resolve_business_object(..., allow_aliases=False)` and current strict
`load_business_object_schema`. Repeated rows with the same ID and discriminator
are one registered identity; distinct IDs or inconsistent detail metadata block.
Never substitute a similar display name or a native HDL BO.

These checks apply at the Learning Management execution stage selected by the
active workflow and reuse existing Core services without changing them. Do not
regenerate metadata during discovery. A genuinely absent, denied, ambiguous or
incompatible registration remains a technical blocker.

## Shared prevalidation boundary

New-project prevalidation remains governed by the unchanged shared validation
skill. Its general-listing and native-catalog requirements can block a custom
Learning task even when the existing Core finder can resolve its BO. Record that
as a prevalidation catalog mismatch with the available evidence; do not silently
mark the shared assessment READY or continue past its blocker. This local
reference does not override shared gates, authorize additional calls during
prevalidation, or introduce a Learning-specific replacement for that workflow.
Any decision to run or skip prevalidation belongs to the existing router workflow.

For Learning Management execution, require `learningPaths`. Require
`learningItemAudiences` only when the
current request includes audiences. The manifest's businessObjects lists the
skill's capabilities, not a mandate to configure audiences in every request.

## Repository custom catalog context

`CUSTOM_LEARNING_PATHS` and its custom offering/functional-area context are
FSCR routing identities. An empty native FSM/BOSS result is not proof that the
Learning skill or its REST-backed BO is unavailable. Resolve custom membership
from the complete effective repository hierarchy and source provenance; verify
actual service/BO capabilities separately against the current target.
Native/release tasks and any explicitly declared product opt-ins still require
their normal live evidence. Do not invent native catalog entries, enable
offerings, or treat repository availability flags as live opt-in evidence.

## Person and group audiences

The supported mappings are `ORA_SPECIALIZATION` for the path,
`ORA_PERSON` with resolved PersonId, and `ORA_LEARNING_ORGANIZATION` with resolved
group ID. Exact identities, scope, current registration and Core's single
exact-load approval remain required. If no audience is requested, omit this
dependent load and its directory/access checks.

Oracle's current [Learning Item Audiences REST reference](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-learningitemaudiences-learningitemaudiencesuniqid-get.html)
documents both source types. The latest Learning readiness release checked on
2026-11-10 is [26D](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26d/lear-26d/26D-learning-wn-t78656.htm).
The REST reference is unversioned; it does not establish the target quarterly
release, Core registration, privileges, or a direct-write route. The loader
workflow and packaged mappings are repository contracts, verified per target.
