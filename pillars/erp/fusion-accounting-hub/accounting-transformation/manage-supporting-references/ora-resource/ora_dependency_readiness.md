# Supporting References Dependency Readiness

Data Loader registration and live REST operation support are separate gates. Unneeded dependencies do not
block a simple browse.

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| sr_transport | Target REST contract | Yes | Required resource first use or changed target | Verify | Live current-target describe | verify_supporting_reference_transport | Methods and writable fields must match the target contract | Use only described supported operation | Methods, types, keys and finder contract |
| sr_naming | Generated create identity | Conditional | New parent omits name or code | Verify | Requested purpose, resolved context, current limits and complete global identity scope | resolve_supporting_reference_create_naming | Missing naming fields are derivable; generated values must be unused and fit final limits | Derive only omitted fields and advance generated suffixes; preserve explicit fields | Final identity, provenance, absence evidence, limits and batch reservations |
| sr_existing | Parent identity/current state | Conditional | Exact read, mutation, collision or JERS identity resolution | Verify | Live parent REST collection/item | find_supporting_reference | Global identity and omitted-field preservation | Resolve one exact parent or complete collision evidence | Header, candidates and completeness receipt |
| sr_delete_readiness | Dimension and JERS deletion guards | Conditional | Whole parent DELETE only | Verify | Current exact parent and complete live accountingJournalEntryRuleSets line assignments | verify_supporting_reference_delete_readiness | Do not delete dimension-enabled or JERS-referenced supporting references | Block dimension true immediately; otherwise require complete no-match JERS evidence. Missing/failed/incomplete reads block; do not disable or detach automatically | Current dimension, exact code/type, checked scope, completeness, usage matches or blocker and as-of time |
| sr_children | Existing source state | Conditional | Source changes, relevant parent changes or verification | Verify | Exact parent's live child collection | find_supporting_reference_sources | Preserve unrelated children and enforce one source per event | Read complete affected scope | Source set, exact child identity and conflict receipt |
| sr_application | Event/source application | Conditional | Application label or explicit source context supplied | Verify | Current application LOV | resolve_subledger_application | Event and source application may differ | Preserve separately resolved contexts | Canonical application identity |
| sr_event | Event class | Conditional | New/changed source assignment | Verify | Current application-scoped event LOV | resolve_event_class | Candidate selection requires event context | Resolve exact class; choose omitted class only from complete sole-class evidence | Event application and class |
| sr_source | Eligible typed source | Conditional | Source add/replacement/origin change | Verify | accountingSourcesLOV SR-specific finder | resolve_supporting_reference_source | Base-source existence alone is insufficient | Resolve exact eligible source tuple | Type, code, application, event and origin |
| sr_capacity | Balance-definition capacity | Conditional | New balance-enabled definitions | Verify | Complete global live parent collection and proposed batch | verify_supporting_reference_capacity | 5 seeded slots plus 25 customer slots, maximum 30 balance-enabled definitions; count enabled and disabled separately by verified ownership before payload preparation | Report existing seeded/customer counts, requested count, projected count and remaining capacity upfront; stop insertion payload preparation if exceeded or unproved | Seeded/customer/proposed counts, ownership evidence and completeness |
| sr_loader | Registered template and key mapping | Conditional | Mutation/sample | Verify | Current core Data Loader registration/schema receipt | verify_supporting_reference_loader | Registration is independent of REST exposure | Core must supply exact root/child layout and action/linkage mapping | Template, attributes, keys, current mappings and archive-record validation |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Required current evidence exists | Declared read-only lookup; writes only through core approval |
| Technical lookup gap | Required identity, scope, finder, template or key mapping cannot be established | No guessed values or alternate transport |
| Unsupported target contract | Selected operation or required field is not exposed/mapped | Stop affected operation; retain supported reads |
| Blocked | Ambiguous identity, capacity, privilege, unsafe destructive change or missing approval | No automatic mutation or dependency removal |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SR.CHECK_DEPENDENCIES | step | 30 | resolve_dependency | ready->SR.APPLY_DEFAULTS;blocked->SR.HANDLE_ERROR | SR.RESOLVE_REFERENCES | stop | Evaluate only operation-applicable evidence and core handoffs |
