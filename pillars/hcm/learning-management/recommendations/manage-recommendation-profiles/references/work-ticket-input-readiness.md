# Work-ticket input verification contract

Bug 40336477 adds `scripts/recommendation_external_inputs.py`. This is an internal,
qualification-gated private GET adapter, not a generally released customer API.
The production `recommendation_ticket_context.ContextProvider` resolves bounded
selected-group membership and person/talent-profile mapping through Core. Target
private-read security/category qualification still requires its service owner.
Missing that qualification returns `verification_incomplete` / `unknown` before authentication.
A local proposal, caller flag, old report or copied observation cannot activate it.

## Staged host integration

The active implementation router, existing project/Run Book, administrator and
current task checks precede acquisition. Core retains authentication, transport,
preview, approval and execution. Use the existing five task nodes unchanged:

1. Construct `Readiness(request, scope, context_reader=owner)` in the trusted task
   host. `scope` has environment, HTTPS host, principal, runbook and task
   CUSTOM_MANAGE_RECOMMENDATION_PROFILES. `Discovery.binding` binds it to the
   exact normalized request. Construction enforces the existing creation and
   current-role/User group guards.
2. At REC-DEPENDENCIES, combine all existing findings with
   `recommendation_dependencies.evaluate(..., ticket_reader=adapter)`. This only
   checks the staged provider capability; it explicitly defers acquisition.
   Without the adapter, local preparation retains a blocking ticket-specific
   provider finding. Never demand future lookup observations at this node.
3. At the end of REC-LOOKUPS, after all other identity/reference checks pass,
   call `adapter.lookup_rule(existing_lookup_result)`. It acquires and verifies
   current inputs. Existing failures prevent reads. Repeated calls do not replay
   acquisition; requalify explicitly with a fresh adapter.
4. At REC-GATE, call `adapter.gate_rule(existing_gate_result)` to revalidate the
   same request/session-bound observation and earliest expiry. AND these findings
   with all other task checks; never replace a failed result. Strip only
   `validUntil` when sending Core's public source/status/issues/changes fields,
   after checking that deadline immediately before preview. Core owns expiry
   during approval/submission; no new absolute post-preview expiry is claimed.
5. Creation still needs exact Core capture/preview/approval. Input reads do not
   prove successful processing, skill eligibility, serving health or delivery.

Local proposals retain recomputed `workTicketInputRequirements`; old ticket
proposals without it must be rebuilt. `recommendation_prepare` reports blocked
`workTicketInputRules` until trusted runtime acquisition. No observation or HMAC
seal enters the Fusion payload or becomes durable approval material. Preserve
observations in memory only; persist minimized diagnostic summaries through the
existing project artifact/state/token services. A new process reacquires them.
Other work-system categories are not activated by this ticket-specific adapter.

## Owning provider boundary

`context_reader.qualify(request, scope, deadline=...)` is a trusted in-process
workflow provider, not deserialized user input. It must independently establish:

- `binding`: `recommendation_discovery.binding(request, scope)`.
- Fresh timezone-aware `checkedAt`, `validUntil`, at most 900 seconds apart;
  current environment/principal/Run Book/request, and a nonsecret sourceReference.
- `privateReadContract: external-recommendations-private-get-v1`, after the
  service/security owners qualify this internal read use on this target.
- `category: ORA_WLF_RECOM_SKILL_BY_TICKET` and current owner-confirmed
  `eventType: ORA_WLF_EXT_TICKET_EVENT`. A changed target mapping requires
  requalification/source review; old project-event samples are not substituted.
- `identityType: PersonTalentProfileId` and 1–100 distinct lossless positive
  decimal `profileIds`. Resolve through the processing-equivalent person-to-profile
  mapping. Never substitute a person, job, group or recommendation-profile ID.
- `audienceCoverage: complete|sampled` for the exact selected criteria, and
  `accessScope: authoritative|filtered` under the effective principal. Complete
  scope means evaluated coverage, not that every recipient has a recommendation.

Use the declared Learning Audience provider for audience identity/membership.
No new general worker/group population route is introduced. Requalify context
at the end of reading; changed mappings or scope discard the observation.
The provider must honor the shared monotonic deadline. Unknown DSP, absent
membership or missing private API approval remains an owner dependency.

## Read and interpretation boundaries

Only GET/Describe through Core is supported. The dedicated `CoreReads` subclass
uses the existing Core-only transport with its own restricted input paths; it
does not expand `recommendation_discovery.CoreReads`'s profile-only allowlist.
Root collections are `wlfExternalRecommendations` and `wlfExternalSourceEvents`
under the currently supported HCM resource version 11.13.18.05. Describe must
advertise required GET methods, fields and queryable exact ID filters. An
unsupported version/schema blocks; no alternate version is guessed.

The reader follows parent recommendation → recommendationItems →
itemSourceRelationships → exact source event. It verifies ProfileId, every
parent/child/event key and the current ticket EventType. It uses opaque
`@context.key` values, encoded once, and rejects traversal or missing keys;
numeric IDs or vendor strings are not synthesized into REST keys. Returned
links are never followed. Current GETs independently reread positive chains.
A source event by itself is not ticket input readiness.

Every collection requires explicit count/offset/hasMore, unique keys and complete
rows. Limits are 100 profiles, 2,000 rows total, 20 pages per collection and a
180-second operation deadline, including initial Core identity collection.
Exceeding any limit leaves unknown. Before reporting scoped absence, require
complete authoritative coverage and a second consistent traversal. These bounded
reads are not a transactional snapshot; concurrent provider imports remain a
limitation and observed drift blocks. No tenant-wide absence is inferred from
an access-filtered empty response or an inventory of recommendation profiles.

`inputPresence` reports present/absent/unknown separately from audience coverage
and mapped-skill counts. An unresolved ContentItemId leaves mapping incomplete.
ValidationStatus/ActiveFlag are observed for drift, not converted into invented
eligibility rules. `verified_inputs` establishes linked mapped inputs for a
completely evaluated selected scope; some evaluated members may have no inputs.
Skill eligibility and service readiness remain explicitly unverified. A sampled
positive witness cannot pass the selected-audience gate. Failures return static,
classified diagnostics without raw response bodies, URLs, IDs or exception text.
No implicit import, connector enablement, summarizer, purge, job or mutation is
available; no write is retried.

## Remaining qualification

Current effective access, the data-security contract and deployed category/event mapping require owner qualification. Source inspection and synthetic tests do not establish target deployment parity. Keep private acquisition blocked until the declared provider can observe those facts.

## Production audience/profile context route

For explicitly requested read-only qualification, select
`recommendation_ticket_context.CoreContextReads` and `ContextProvider.inspect_group`
under the existing project, active Run Book and exact configured target. Core owns
OAuth and transport; no browser REST or alternative worker population is selected.
Use the existing group name discovery and Learning Audience exact-ID owner route,
then complete `participantCriteria` and `participantPersonList` reads. Only one to
five active, nonremoved processed direct-person members are currently supported.
Dynamic/partial audiences remain incomplete. Repeat the full snapshot, including
every person/profile mapping, to detect drift. No group/profile mutation is selected.

The [current Oracle person-profile GET contract](https://docs.oracle.com/en/cloud/saas/human-resources/farws/op-talentpersonprofiles-get.html)
returns the person profile surrogate `ProfileId`; the current unversioned HCM REST
guide was checked on 23 November 2026 (the explicit 26D URL was unavailable).
Require target Describe, queryable `PersonId`, and exactly one complete response
with matching `PersonId` and literal `PersonNumber`. Never use a model-profile LOV
or assume PersonId equals ProfileId. Scope remains the selected membership only.
This public mapping does not establish the processing gate or private API access.

For readiness acquisition instantiate `ContextProvider` with the selected group
name and a separate trusted `private_owner.qualify` implementation satisfying the
existing owner contract. It must match the freshly observed audience profile set.
No production private security/category owner implementation is supplied yet:
Describe or a successful GET cannot replace that qualification. Without it the
full reader stops before private authentication/calls; public-only diagnostics
must be reported separately with `inputPresence: unknown`.
