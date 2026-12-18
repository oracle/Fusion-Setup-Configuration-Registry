# Owner preparation of specialist-search qualification

This local owner helper is an optional, explicitly selected diagnostic. Ordinary
Recommendations REC-LOOKUPS title preparation does not invoke it or require its
configuration. Its strict fixture checks apply only when running this diagnostic. It adds no write,
login, broad catalog scan or alternate transport route. Existing project/Run Book,
current principal, target and owner access checks must pass.

## Owner control registry

The environment owner registers existing, independently known Active and Draft
Self-Paced control numbers in this private project file:

`artifacts/pillars/hcm/learning-management/learning-catalog/self-paced-search-controls.json`

The exact object fields are `environment`, `host`, `source_reference`,
`active_number`, and `draft_number`, all nonblank strings. Environment and host
must match the routed request. `source_reference` identifies the owner's reviewed
fixture record. The two numbers must differ and satisfy the existing exact-number
contract. Keep customer-specific references in the untracked project, not source.
Do not hard-code test-item numbers, infer fixtures from the user's unknown target,
create records, or scan the catalog to satisfy a missing registry. If the owner
has not registered controls, return `qualification_fixtures_missing`; the next
action belongs to the environment owner, not the user's item-selection input.

Configuration is a reference source, never proof of access or a passing check.
The helper freshly resolves each control by public number finder and returned
self link, verifies status, then verifies the same ID, number, status and subtype
in specialist title-search results. A generated unique negative title must have
complete zero results. All probes use the declared fixed specialist search
through Core with the current owner session. Probe failures never qualify search.

## Protocol evidence and binding

Ambiguity and pagination checks execute the actual search collector with synthetic
pages locally, checking multiple exact candidates, complete two-page traversal,
malformed pagination and repeated identities. These are explicitly `offline`;
they are not live ambiguity/pagination verification. The persisted report includes
the executing helper and search source hashes. Positive and negative controls
are `live`. Reports include scope, consumer fingerprint, observations, route, finder
and fixture provenance, never credentials or access/SCIM payloads.

Preparation has a 120-second overall deadline including access preparation at the
Recommendations entry. Every live probe and exact read shares the remaining
budget. Qualification lifetime is at most five minutes from the oldest control
observation and never exceeds supplied/current access expiry. The owner validates
all child request scopes, access envelopes and common consumer fingerprint before
issuing child-bound qualifications from these newly collected observations. Only
resource index and title may vary in the batch. No stored envelope is rebound,
no control timestamp renewed, and no cross-call observation cache is used.

## Persistence and errors

Successful reports and sanitized failure diagnostics are append-only files under
`artifacts/pillars/hcm/learning-management/learning-catalog/search-qualification/`.
Project containment checks reject escaped configuration/output paths. Persistence
failure blocks handoff. Diagnostics contain stable reason code, stage, owner,
failure class and next action; raw exception strings are not returned by the
Recommendations entry. No prerequisite failure establishes item absence, narrows
the user request, or authorizes a load. Existing exact identity, subtype, mapping
and proposal checks remain mandatory after successful discovery.
