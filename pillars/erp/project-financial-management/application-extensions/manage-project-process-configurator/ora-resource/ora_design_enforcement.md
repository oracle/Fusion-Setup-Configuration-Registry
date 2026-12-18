# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity | Keep exact parent/children and persisted process |
| 2 | Process design | Apply formula versus grouping rules separately |
| 3 | FSM readiness | Establish task-bound native template, identity matching and requested preservation/clear semantics before Data Loader preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create or update identity | Error | find_process_configurator | Update baseline absent/ambiguous, supplied original locators disagree, or process differs | Preserve exact identity and immutable process; never update-as-create | No |
| Proposed global Name | Error | check_process_configurator_proposed_name | Another identity owns the proposed Name; lookup incomplete | Keep OriginalName and RequestedName distinct; exclude only the selected current identity | No |
| Populated native preservation | Error |  | Required native_preservation_baseline or qualified rename mapping is missing/stale/incomplete | Apply the Native Preservation Evidence contract; preserve original linkage and unrequested language rows. Hold the dependent Update rather than inventing mapping or clear semantics | No |
| Batch effective state | Error |  | After defaults and identity resolution: more than one pending distinct active grouping record for the same process; conflicting repeated ExistingConfiguratorId; or an activation/deactivation switch depends on import order | Reconcile the complete pending set with saved state. No silent winner or inactive conversion. Hold order-dependent switches for separate approved verified stages; keep valid independent plans but do not submit a conflicting combined archive | No |
| Invoice/Revenue source selection | Error | resolve_process_sources | Source of wrong process; input checks must already have passed | One source may repeat with distinct aliases and separately scoped filters | No |
| Main formula and filters | Error | resolve_process_filter_catalogue | Main alias/syntax check or any source-specific filter field/type/syntax check fails | Validate each filter independently of main formula; constant-only formula cannot guarantee runtime evaluation | No |
| Grouping selection | Error | resolve_process_sources | Duplicate underlying grouping source or inapplicable customer formula/alias/filter input; input shape/count/generated-alias checks must already have passed | Burden uses Transaction Number; Asset has its own catalogue. Generate technical aliases/representation internally and preserve retained mappings, not serialized ordering | No |
| Grouping activation | Error | find_active_grouping_peers | Another saved definition active for same process, including defaulted Create activation | Exclude self and preserve peers. On Create, identify the peer and offer inactive creation; wait for user choice before changing Active, then revalidate and refresh preview. On Update report the conflict. Never deactivate a peer automatically | No |
| Source replacement/filter clear | Error | find_process_configurator | Native FSM cannot express the requested change while preserving parent, source/alias mapping and siblings | Qualify native replacement/clear semantics. Alias is independent of SourceName. Do not infer a clear from omission or delete/recreate | No |
| FSM stage only | Error |  | Task CSV support, task-bound template, required values, headers/relationships or Data Loader validation fail; or requested native update lacks preservation/clear semantics | Hold only the affected operation with its exact native limitation. Do not substitute Process Configurator REST POST/PATCH | No |
| Completion | Error |  | Setup save presented as successful downstream business processing | Keep Invoice/Revenue, Generate Burden Costs and Asset jobs as separate authorized scope | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| check_process_configurator_proposed_name | Create or explicit rename | Proposed Name availability excluding selected existing identity | ora_reference_lookups.md |
| find_process_configurator | Identity and preservation | Parent and children | ora_reference_lookups.md |
| resolve_process_sources | Source selection | Process-scoped source references | ora_reference_lookups.md |
| resolve_process_filter_catalogue | Formula/filter types | Allowed fields/types | ora_reference_lookups.md |
| find_active_grouping_peers | Active grouping | Other active identities | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPC.DESIGN | step | 50 | design_enforcement | valid->PPC.EXECUTION_GATE;blocked->PPC.ISSUES | PPC.DEPENDENCIES | stop | Enforce process rules and preservation before preview |
