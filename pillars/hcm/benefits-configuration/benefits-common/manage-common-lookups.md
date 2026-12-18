# Manage Common Lookups - Benefits Routing

Consumer dependency: **Application Lookup Foundation Skill**.
Provider: [`core.fusion-api.apps-common.lookups`](../../../../core/fusion-api/apps-common/lookups/SKILL.md).
Owning core-skill team: **Common Applications / ApplCore**.

This is an authored routing reference, not a catalog-backed Benefits setup-task
manifest. Do not invent a Benefits task identity, loader mapping, or API adapter.
Do not create a duplicate Benefits-specific core skill.

## Routing Contract

Route `manage-common-lookups` / `Manage Common Lookups` Benefits requests to
`core.fusion-api.apps-common.lookups` for both known types and other
consultant-supplied exact codes. Do not restrict routing by code prefix or
membership in the known-type list. A known type does not establish target
availability or authorize a change.

1. Intake the target environment, every exact `LookupType`, requested lookup
   view (Common for an explicit common-lookup request), requested outcome,
   and exact `LookupCode` for code-level operations. Pass each `LookupType`
   unchanged to the provider; a lookup code or display label is not a type.
   For an ambiguous view, use only core's read-only discovery order: Common,
   Standard, Generic, then Set-Enabled. Core resolves any additional resource
   keys required by the selected view. Do not infer the view from a code prefix.
2. Query current values through the foundation skill before proposing a change.
   Read each exact lookup definition and the relevant code values, meanings,
   enabled state, and effective dates. Follow core pagination so a missing code
   is confirmed absent rather than merely absent from one page. Verify target
   identity, returned resource keys, privileges, and supported operations through
   core. An auth or privilege failure is not evidence of absence.
3. Propose a change only after successful, unambiguous reads for every requested
   type and affected code. Show the current state or confirmed absence beside
   the proposed state, target environment, operation, and exact payload. If the
   requested state already matches, report no change needed. Do not substitute
   defaults or examples for queried state. A failed definition read does not
   authorize creating a type.
4. Obtain explicit approval immediately before core executes a mutation, after
   presenting that exact target, operation, and payload. Follow the provider's
   preflight and execution workflow. Do not execute writes from this reference
   or substitute direct REST, browser, FSM, or loader execution. Do not retry a
   mutation automatically.
5. Return provider before/after state, validation results, and sanitized
   diagnostics. Use core's read-only workflow to verify a successful mutation;
   report a verification failure without automatically resubmitting the write.

## Known Benefits Lookup Types

[Known Benefits lookup types](known-lookup-types.json) retains the supplied
reference examples. It is not an allow list. A consultant can supply another
exact code, which uses the same provider and checks without a prefix restriction.
Do not query or change every listed type unless that scope was requested.

## Missing Inputs and Read Failures

Require exact codes before reading values or proposing changes; do not send a
prefix or wildcard as `LookupType`. Missing identifiers are an input validation
gap. Missing or ambiguous definitions, failed reads, unsupported operations,
or insufficient privileges block change proposals and writes. Return the core
failure class, unresolved provider gap, and recommended action. Do not invent
an endpoint or silently fall back to a different execution route.

Persist required implementation-run diagnostics and token usage in the selected
project workspace under the active workflow; exclude credentials and sensitive
lookup values. This routing reference performs no external operations itself.
