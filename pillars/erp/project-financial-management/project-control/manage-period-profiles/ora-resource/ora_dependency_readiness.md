# Manage Period Profiles: Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact target profile and classification | Resolve identity and complete before-state before preparing creation. |

## Dependency Rules

For bulk creation, verify the profile and language dependencies independently for every parent; one resolved row cannot release another. Prerequisites are obtained in preparation before the runtime dependency node is evaluated. If the current header-only template or complete populated baseline is absent, present exact template/data export requests, obtain their owning approvals and acquire both through shared.setup-export.task-level-export. Ask for missing profile/grouping business choices. After preparation hand the package to core.data-loader for preflight; no session provider is required. An actual acquisition/startup failure, denied or pending approval, invalid evidence or unsupported contract has an actionable blocker; a prerequisite not yet created is a workflow next action.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| PP_PROFILE | Target profile | Yes | Create collision check, repeat or independent readback | Lookup | Complete fresh approved populated exact-task native export acquired by the shared task-level exporter | find_period_profile_by_exact_name | Protect exact identity and all exported preserved state | Require verified absence for create or one exact readback match; no surrogate ID prerequisite | Existence; classification; full exported before-state |
| PP_LANGUAGE | Target source-language pair | Yes | Every create | Lookup | The same complete fresh approved task export's translation rows | resolve_period_profile_languages | No arbitrary added-language relationship or unrequested replacement | Use the resolved demonstrated self-source pair | Exact demonstrated Language and SourceLang codes |
| PP_SOURCE_LANGUAGE | Source-language selection | Conditional | Omitted source_language, explicit language label, or a supplied catalog | Lookup | Fresh target language catalog through the public core REST client | resolve_period_profile_source_language | Resolve business choice or documented FSCR default before core preflight | Ask for a business-language choice only when the verified result needs one; lookup failure belongs to the implementation owner | Canonical code and label; explicit or target-base origin; policy and catalog fingerprint |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | All applicable reads complete and unambiguous | Read only; no dependent create |
| Blocked | Declared reader actually unavailable, failed or ambiguous, evidence invalid, approval pending/denied or reference prevents operation | No create; report phase and exact error or required approval; follow the declared acquisition/correction step |
| Downstream handoff | Profile independently verified | Financial/project plan task checks matching calendar and availability; a draft or export alone does not release it |

Spread curves allocate amounts and are independent of period grouping. No spread curve is required to create a period profile. No separate flexfield deployment or activation job is selected.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PP_DEP | step | 30 | resolve_dependency | passed->PP_DEFAULT;issues->PP_ERROR | PP_LOOKUPS | stop | Task Hook evaluation after core preflight and data-load plan resolution: verify applicable evidence obtained through the preparation/acquisition phases |

Calendar G/P is a fixed supported task choice; defining a profile does not require a live accounting-calendar configuration lookup. Calendar configuration and matching belong to the consuming plan. Planning-option usage lookup applies to held deletion only and is not a create prerequisite. Any eventual deletion must still prove no references through its declared owning workflow.
