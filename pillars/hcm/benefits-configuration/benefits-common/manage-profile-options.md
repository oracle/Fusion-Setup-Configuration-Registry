# Manage Profile Options - Benefits Routing

Consumer dependency: **Application Profile Option Foundation Skill**.
Provider: [`core.fusion-api.apps-common.profile-options`](../../../../core/fusion-api/apps-common/profile-options/SKILL.md).
Owning core-skill team: **Common Applications / ApplCore**.

This is an authored routing reference, not a catalog-backed Benefits setup-task
manifest. The effective Benefits catalog does not list Manage Profile Options.
Do not invent a Benefits task identity, loader mapping, or API adapter. Do not
create a duplicate Benefits-specific core skill.

## Routing Contract

Route Benefits profile-option requests to
`core.fusion-api.apps-common.profile-options` for both known options and other
consultant-supplied exact codes. Do not restrict routing by code prefix or
membership in the known-option list. Validate each exact definition in the
target environment through core before proposing a change.

1. Intake the target environment, every exact `ProfileOptionName` (internal
   code), requested level (site, product, or user), scope key, and requested
   outcome. Pass these to `core.fusion-api.apps-common.profile-options`.
   Product scope requires the application short name; user scope requires
   the user name and core resolution of the GUID where needed.
2. Query current values through the foundation skill before proposing a change.
   Read each profile definition and the configured values for the requested
   level and scope. Verify enabled/updatable flags and privileges through core.
   For runtime questions, also read effective values with the foundation skill;
   these describe the authenticated user's session only. A missing configured
   override is distinct from an effective value. Follow core pagination as needed.
3. Propose a change only after successful, unambiguous reads for every requested
   option. Present each current value or confirmed absent override, proposed
   value, level, scope, environment, operation, and exact payload. If the requested
   value already matches, report no change needed. Do not substitute defaults or
   example values for a query result.
4. Obtain explicit approval immediately before core executes a mutation, using
   the foundation skill's execution route and preflight checks. Do not execute
   writes from this reference or substitute direct REST, browser, FSM, or loader
   execution. Do not retry a mutation automatically.
5. Return core results and diagnostics. After a successful mutation, tell the
   user to re-login to Fusion and verify in the next session, as required by core.

## Known Benefits Profile Options

[Known Benefits profile options](known-profile-options.json) records the
consultant-provided reference list. It is not an allow list. A consultant can
supply another exact code, which uses the same foundation route and checks.
Presence in this list does not establish availability, supported levels,
current values, or defaults in a target environment. Do not query or change
every listed option unless that scope was requested.

## Missing Inputs and Read Failures

Require exact codes before reading values or proposing changes;
do not send a prefix or wildcard as `ProfileOptionName`. Do not infer codes
from a display label, feature name, or another pillar's option list. Missing
exact codes are an input validation gap for execution.

Missing codes, ambiguous definitions/scopes, failed reads, or insufficient
privileges block change proposals and writes. Return the core failure class
and recommended action; never invent an endpoint or silently fall back to a
different execution route. Persist required implementation-run diagnostics and
token usage in the selected project workspace under the active workflow;
exclude credentials and sensitive profile values.
