# Maintenance Cloud Service Mapping Input Validation

## Scope

These rules support local Groovy authoring and its source-resolution handoff. Follow the primary `references/ora_maintenance_program_algorithm_workflow.md` (in the Algorithms skill) for attachment preflight, source discovery, Groovy-first approval, and optional approved local XML updates. Groovy output does not require an active subscription, a published mapping, an import endpoint, or scheduled-process results. Readiness here describes the authored rules, not supplied input validity, deployed configuration, or runtime integration success.

Live export, import, mutation, publication, subscription-state verification, and transfer validation are outside this workflow. Return such requests as unsupported; do not substitute another route. Publication or access prerequisites for a proposed new alias must be reported as manual follow-up, not as a global blocker on a clearly qualified draft.

## Input Requirements

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Business requirement | Requested Maintenance behavior and target field meaning | Request the requirement | Use current request; do not infer business meaning | Every request |  |
| Service Mapping XML | Current XML with contextName MaintenanceProgramInterface | Request valid current XML | Read supplied XML before recommending sources | Every request | validate_mapping_source_xml |
| Source evidence | Exposed aliases or exact described candidates; explicit assumptions separately identified | Return needs_describe or needs_decision | Use companion source-resolution result for missing attributes | Any source reference | resolve_source_evidence |
| Target shape | Documented field names, types, lengths and value rules | Report exact field or value gap | Validate local target references | Any target field | validate_target_fields |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MNTSM.VALIDATE_INPUT | step | 10 | validate_input | valid->MNTSM.RESOLVE_LOOKUPS;invalid->MNTSM.REPORT_ISSUES | none | stop | Validate current mandatory attachments and request scope; return source handoff to Algorithms when applicable. |
| MNTSM.EVALUATE_HANDOFF | step | 60 | evaluate_result | valid->MNTSM.RETURN_RULE_RESULTS;invalid->MNTSM.REPORT_ISSUES | MNTSM.CHECK_EXECUTION_CONTRACT | stop | Validate current mandatory attachments and request scope; return source handoff to Algorithms when applicable. |
