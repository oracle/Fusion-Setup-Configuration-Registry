# Maintenance Cloud Service Mapping Error Handling

## Scope

These rules support local Groovy authoring and its source-resolution handoff. Follow the primary `references/ora_maintenance_program_algorithm_workflow.md` (in the Algorithms skill) for attachment preflight, source discovery, Groovy-first approval, and optional approved local XML updates. Groovy output does not require an active subscription, a published mapping, an import endpoint, or scheduled-process results. Readiness here describes the authored rules, not supplied input validity, deployed configuration, or runtime integration success.

Live export, import, mutation, publication, subscription-state verification, and transfer validation are outside this workflow. Return such requests as unsupported; do not substitute another route. Publication or access prerequisites for a proposed new alias must be reported as manual follow-up, not as a global blocker on a clearly qualified draft.

## Result and operation gates

| Situation | What Should Happen |
|---|---|
| Missing mandatory input | Return the missing input; do not draft from remembered artifacts |
| Missing or ambiguous source | Return needs_describe or needs_decision; no invented alias |
| Unknown target or accepted value | Return the exact field or value gap |
| Groovy-only request | Return complete Groovy proposal with explicit assumptions and manual source-exposure prerequisites; no live publication or transfer evidence is required |
| Unpublished proposed source | Report manual configuration and publication prerequisite; do not claim deployed readiness |
| Local XML update before exact approval | Return complete Groovy first; do not generate XML |
| Live import, publication, mutation, subscription verification or transfer validation request | Return unsupported operation and route to a separately supported workflow; do not call or poll Fusion |
| Registry reports ready | This proves authored rule structure only; evaluate supplied inputs and source/target checks at request time |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MNTSM.CHECK_EXECUTION_CONTRACT | decision | 50 | execution_gate | ready->MNTSM.EVALUATE_HANDOFF;blocked->MNTSM.REPORT_ISSUES;unsupported->MNTSM.RETURN_UNSUPPORTED | MNTSM.ENFORCE_DESIGN | stop | Return scoped authoring findings or block invalid inputs and unsupported live requests; do not claim deployment or transfer success. |
| MNTSM.RETURN_RULE_RESULTS | terminal | 70 | terminal | none | MNTSM.EVALUATE_HANDOFF | stop | Return scoped authoring findings or block invalid inputs and unsupported live requests; do not claim deployment or transfer success. |
| MNTSM.REPORT_ISSUES | step | 80 | error_handler | reported->RETURN_ISSUES | none | stop | Return scoped authoring findings or block invalid inputs and unsupported live requests; do not claim deployment or transfer success. |
| RETURN_ISSUES | terminal | 90 | terminal | none | none | stop | Return scoped authoring findings or block invalid inputs and unsupported live requests; do not claim deployment or transfer success. |
| MNTSM.RETURN_UNSUPPORTED | terminal | 100 | terminal | none | none | stop | Return scoped authoring findings or block invalid inputs and unsupported live requests; do not claim deployment or transfer success. |
