# Dependency readiness

SRC-COTO-PROMPT requires a pre-existing exact BU/LE PTP or separately approved handoff. This task never owns cross-task execution or creates prerequisite master data. Missing PTP returns a handoff proposal; it does not dispatch another skill from this registry.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| COTO-OWNER | Exact owner and Party Tax Profile | Yes | Create/update | Verify | Selected target; native source resolver and current matching evidence | resolve_configuration_owner_ptp | Party type/name alone is not verified owner membership | Present PTP prompt and obtain separate approval if missing | Canonical owner/PTP identity |
| COTO-EVENT | Application/entity/event mapping | Yes | All requests | Verify | Selected target; native source resolver and current matching evidence | resolve_application_event_context | Event labels can be ambiguous | Clarify exact application/entity/event scope | Canonical tuple |
| COTO-REFS | Regime determination and optional references | Conditional | Referenced option supplied | Verify | Selected-target reference evidence; source-traced native import field mapping | resolve_option_references | Do not assume exported code is globally applicable | Resolve the supplied reference in current context | Canonical mapped values |
| COTO-PROVIDER | Verified provider prerequisites and exact selected scope | Yes | Affected provider-calculation create/update | Verify | Current complete REST identity/owner evidence and native scoped service evidence with exact hashes | resolve_provider_prerequisites | Application allowlist success does not establish provider eligibility | Run the provider component and complete dependency aggregate; BLOCKED means no preview or import; no override | Operation/context-bound providerEvidenceBindings |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Exact current evidence exists | Continue only current task preparation |
| Missing PTP | Exact owner has no profile | Propose separate approval/handoff; no COTO submission |
| Ambiguous | Multiple owner/event/reference matches | No create; request disambiguation |
| TBD | Required current matching evidence unavailable | No import-readiness claim |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COTO.DEPENDENCIES | decision | 3 | resolve_dependency | resolved->COTO.DEFAULTS;missing->COTO.BLOCKED | COTO.REFERENCES | stop | Use reference outcomes to verify owner/PTP and current application context; run scripts/verify_coto_dependencies.py against the normalized blueprint/current baseline and all other bound dependency results; require existing-owner/PTP and provider checks with complete aggregation; missing/inactive/out-of-scope proof blocks without override |

The provider gate is implemented by scripts/provider_prerequisites.py and exposed through scripts/verify_provider_prerequisites.py. The provider command is component-only and must not certify this whole resource. Use verify_coto_dependencies.py with current bound owner/PTP evidence and every other dependency result; only that complete aggregate can emit the resource ruleResult. Preserve binding information through the immutable preview and renew approval after evidence changes. See references/provider-evidence-contract.md.

COTO-44: no component PASS can clear an owner blocker. Missing exact-owner/PTP proof blocks build, final validation and approval. A COTO approval is not PTP creation approval. Follow references/owner-evidence-contract.md and the separately approved handoff when needed.
