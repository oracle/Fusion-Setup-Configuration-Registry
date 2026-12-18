# Maintenance Cloud Algorithm Reference Lookups

## Scope

These rules support local Groovy authoring and its source-resolution handoff. Follow the primary `references/ora_maintenance_program_algorithm_workflow.md` (in the Algorithms skill) for attachment preflight, source discovery, Groovy-first approval, and optional approved local XML updates. Groovy output does not require an active subscription, a published mapping, an import endpoint, or scheduled-process results. Readiness here describes the authored rules, not supplied input validity, deployed configuration, or runtime integration success.

Live export, import, mutation, publication, subscription-state verification, and transfer validation are outside this workflow. Return such requests as unsupported; do not substitute another route. Publication or access prerequisites for a proposed new alias must be reported as manual follow-up, not as a global blocker on a clearly qualified draft.

## Local Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| validate_mapping_source_xml | Every request | Supplied Service Mapping source XML | Local supplied XML; no network request | contextName, Products and CoveredAssets entities, exposed aliases and types | Require contextName MaintenanceProgramInterface; preserve exact source names | source_entities, source_aliases, source_types | Request current valid source XML |
| resolve_source_evidence | A source value is used | Business requirement, current XML, companion source-resolution record | Local source XML first; otherwise companion describe evidence or explicit named no-describe assumption | Exact source object, attribute, alias, type, evidence, assumptions and exposure prerequisites | Use an exposed alias; missing attributes require permitted describe evidence or explicit implementer assumption; ambiguous candidates need a decision | selected_sources, source_types, evidence_source, assumptions, prerequisites | Return needs_describe or needs_decision; never invent aliases from target names |
| validate_target_fields | A target field is proposed | Target table, field, business meaning and value rule | Local references/ora_mnt_programs_int_reference.md and references/ora_mnt_work_requirements_int_reference.md | Field name, type, length, meaning and documented accepted values | Match exact documented field; do not infer source aliases or undocumented enum values | target_fields, source_target_pairs, type_checks, value_gaps | Request missing field or accepted-value evidence |
| validate_source_handoff | Source analysis returns to Algorithms | Current requirement, selected sources and target fields | Local companion source-resolution record | Aliases, exact attributes, types, evidence, assumptions, unresolved decisions and manual prerequisites | Bind source-to-target pairs to the current requirement; distinguish proposed aliases from exposed ones | handoff_status, selected_sources, source_target_pairs, prerequisites, unresolved_items | Return missing evidence or unresolved decisions explicitly |
| validate_algorithm_xml | Every Algorithms request | Supplied Algorithm_BO.xml | Local supplied Algorithm_BO.xml; no network request | Algorithm identity, VersionNum, ActiveFlag, current ActionExpression | Require Subscription Maintenance Program Integration and highest VersionNum ActiveFlag=Y | algorithm_identity, selected_version, existing_groovy | Request current valid Algorithm_BO.xml |
| validate_groovy_approval | Only when applying an already presented draft to local XML | Exact Groovy proposal and subsequent explicit implementer approval | Local conversation or supplied approval tied to the exact Groovy body | Approved body, proposal identity, current source artifacts and approved scope | Drafting needs no prior approval; local XML generation needs approval of the exact presented Groovy | approval_status, approved_groovy, approved_scope | Return Groovy for approval; do not create XML |

## Conditional source discovery

If a value is absent from source XML, route to the Service Mappings companion under the primary workflow. Only product describe `/crmRestApi/resources/11.13.18.05/subscriptionProducts/describe` and covered-level describe `/crmRestApi/resources/11.13.18.05/subscriptionProducts/describe?partialDescription=coveredLevels` are permitted there. This local node consumes the returned evidence; it does not initiate REST calls. If discovery cannot complete, return `needs_describe` or `needs_decision` unless the implementer explicitly accepts a named no-describe assumption. Do not claim assumed aliases are exposed or published.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MNTALG.RESOLVE_LOOKUPS | step | 20 | evaluate_result | resolved->MNTALG.CHECK_DEPENDENCIES;unresolved->MNTALG.REPORT_ISSUES;incomplete_contract->MNTALG.REPORT_ISSUES | MNTALG.VALIDATE_INPUT | stop | Evaluate local XML, source-resolution evidence and target reference checks; use companion results for conditional describe discovery. |
