# Delivered Apps Common execution pattern

Read core/fusion-api/apps-common/SKILL.md, its lookups/SKILL.md and the selected
REST-client/authentication manifests. Reuse the orchestration pattern delivered
by CX Sales Foundation Manage Activity Standard Lookups and HCM Global Human
Resources Common Manage Standard Lookups. Expenses Lookup Types demonstrates
numeric-string ID normalization and expanded DFF scope. Do not copy Sales
function tags or Payables-specific restrictions into Collections.

1. Resolve exact task navigation, IEX module ownership and the current business
   consumer. ApplicationShortName alone is insufficient: module-owned lookup
   types may occur in another application view. A legacy seed, noship example,
   generic lookup editor or readable REST collection is not consumer proof.
2. Through Apps Common/Core, describe genericLookups and its lookupCodes child;
   use only advertised finders/query fields. Resolve LookupType and
   ViewApplicationId uniquely. LookupTypeFinder accepts those two variables.
   Child LookupCodeFinder accepts LookupCode. A SetCode or application-code
   finder variable must not be invented.
3. Follow returned parent/child/item/paging URLs under the selected Core
   environment policy, using one consistent REST framework version. Version 9
   may expose numeric IDs as strings and links under @context.links; earlier
   responses may use top-level links and opaque keys. Never mix copied keys.
   Read all code pages with lookupsDFF expansion as supported, and resolve
   each code's SetId/reference set. Distinguish zero visible rows from confirmed
   absence; use exact-code checks and access/scope evidence.
4. Validate customization, predefined status, requested fields and downstream
   impact. Read and preserve the fresh baseline. Clarify material gaps; collect
   exact new keys, cleanup and retention choices before design confirmation.
5. Apply the field contract and whole-batch preflight. Confirm the normalized
   business design. Core owns actual JSON body construction and immutable
   execution preview. Set Upsert-Mode=false for create through the supported
   Core route; no task-owned HTTP client, wrappers or provider replacement.
6. Show the exact selected environment/actor, operation, method, returned URL,
   body, count, identity, binding, verification and cleanup plan. Obtain explicit
   execution approval for that candidate immediately before submission under
   the active Core protocol. Never transfer another candidate's approval.
7. Submit once and establish the real outcome. Read back exact codes and
   preserved fields/unrelated rows, then verify the expected consumer. Honor
   documented session refresh for UI visibility. Stop on partial or unknown
   outcomes; obtain fresh evidence and approval for any repair or cleanup.

Authentication follows onboarding and Core OAuth. Use only private external
per-actor/profile cache storage selected by Core; do not put caches in project
folders. Check the actual target/actor before reuse. Preserve HTTPS destination,
redirect, link containment and no-secret logging checks. If a dependency cannot
meet its contract, report the blocker; do not patch Core/shared code or fall back
to direct REST, browser writes or unsupported imports.

## Explicit FSM route boundary

For an explicit import request use fsm-import-workflow.md and
fsm-package-contract.md. Routine Apps Common operations retain this contract;
there is no automatic route fallback or transfer of another route's approval.
CSV headers, field types, blank handling, set binding and topology derive from
the exact task's evidence, never by translating REST JSON property names.

## Supervised fresh-login boundary

For every protected loader/export CLI invocation, select explicit `--properties`
and pass `--force-login --no-open-browser`. The task entry points reject cache,
access-token, authorization-code, verifier and redirect overrides before loading
native providers. Native help remains offline. Authenticate interactively with
the intended account in an isolated private browser session; stop if a second
authorization URL appears during that invocation. Keep the existing actor gate
on initial and replacement tokens. This prevents cache reads in this selected
CLI route; it does not repair Core cache storage or qualify unattended use.
Routine Apps Common and separate Run Book operations retain their governing
contracts and must independently meet the same no-reuse boundary before use.

Offline package operations accept only this task's adjacent task/package,
normalization and semantic model. Reconciliation rejects candidate/readback
environment, release or schema differences before comparing business rows.
