# Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task and target | Retain exact task/offering and selected target |
| 2 | Process and parent | Establish current process, create absence or exact update baseline |
| 3 | Source references | Resolve process-scoped sources and applicable filter/type evidence |
| 4 | Grouping peers | Check relevant process before activation |
| 5 | Native FSM contract | For create, reconcile the task template, target release, language evidence and qualified native field mapping without a populated export. For the bounded create qualification in SKILL.md, record the candidate mappings as test assertions and retain the normal preview and approval gates. For update, also qualify matching and applicable preservation. No Process Configurator REST mutation fallback |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PPC.PROCESS | Current process | Yes | Every parent | Lookup | Target lookup | resolve_process_business_code | Rules vary by process | Supply code or exact meaning | Code, meaning, eligibility |
| PPC.BASELINE | Parent and children | Conditional | Update or uniqueness | Lookup | Target records | find_process_configurator | Preserve identity and unrequested values | Identify exact Name and requested delta | Parent/assignment baseline |
| PPC.CREATE_LANGUAGE | Target language scope and source code | Conditional | Create language code or translation verification needed | Lookup | Target language catalog | resolve_create_languages | Language identity and native field requirements are separate | Resolve the source language independently of existing setup rows. Use the task's Native CSV contract to select a qualified translation strategy | Installed language scope, source code when applicable and evidence for readback |
| PPC.NATIVE_BASELINE | Populated native preservation baseline | Conditional | Preservation-dependent Update, including rename | Verify | Supplied provenance-bound populated export or approved shared task-level data export after Export artifact safety | verify_native_preservation_baseline | REST does not expose every Description/language field | Resolve this gate to Satisfied only after verifying native_preservation_baseline as defined in ora_reference_lookups.md Native Preservation Evidence; a template is insufficient. Hold missing/stale evidence | Original native parent/source/translation rows, provenance, digest and preservation comparison |
| PPC.PROPOSED_NAME | Proposed global name availability | Conditional | Create or explicit rename | Lookup | Target records | check_process_configurator_proposed_name | Existing identity and proposed-name availability are separate facts | Exclude only the selected existing ID for rename; never locate baseline using RequestedName | Proposed Name availability |
| PPC.SOURCES | Allowed sources | Yes | Assignment | Lookup | Process-specific JSON in ora-resource first; contextual live lookup only for unresolved data or concrete conflicts | resolve_process_sources | Task assigns process-scoped seeded product definitions | Select within this process; a unique seeded match needs no live source LOV | Canonical source references |
| PPC.FILTERS | Source/filter types | Conditional | Invoice/Revenue source datatype or supplied filter eligibility | Lookup | Selected process's product seed definitions | resolve_process_filter_catalogue | Valid main syntax does not prove eligible filters | Resolve only the matching source/filter within this process; no PJC customer filter authoring or filter-field check for an omitted filter | Types and allowed fields |
| PPC.PEERS | Active grouping peers | Conditional | Explicit or defaulted grouping activation | Lookup | Target grouping records | find_active_grouping_peers | One active per exact grouping process | Preserve peers; no automatic switch. On Create conflict offer inactive creation and await the user's choice, then revalidate the revised request | Other active identities |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All applicable references and operation semantics established | Continue through owning workflows |
| Missing input | Required business value absent | Ask for that value; assess independent rows |
| Reference unavailable | Denied/incomplete read or unqualified contract | Hold dependent checks; implementation owner resolves access/contract |
| Proven conflict | Complete evidence establishes wrong process, duplicate or active peer | Correct request and preserve baseline |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPC.DEPENDENCIES | step | 40 | resolve_dependency | ready->PPC.DESIGN;blocked->PPC.ISSUES | PPC.DEFAULTS | stop | Resolve applicable dependencies and per-record readiness |
