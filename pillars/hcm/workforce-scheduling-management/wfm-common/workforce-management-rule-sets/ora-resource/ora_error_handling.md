# Workforce Management Rule Sets Error Handling

## Source Basis

- Scheduling failure-flow and post-status summary guidance reviewed from origin/hcm-dev-scheduling (56c1eee3c), adapted for Rule Set headers and Rules V2 under the existing Data Loader provider.

## Error Situations

When a user requests an alternative scheduling violation type or an update or clear, explain that Violation Type is fixed at creation and cannot be updated. Show the applicable supported default or verified retained value and stop the conflicting operation before approval. For copied non-default values, disclose the new supported default before approval. For saved discrepancies, report actual versus expected values without automatic correction or retry.

| Situation | What Should Happen |
|---|---|
| A protected-field request or mandatory check is treated as overridden, skipped, or passed without evidence | Classify as an input validation blocker under Mandatory Restrictions, including Execution Approval Is Not a Restriction Waiver, in ora_design_enforcement.md. Explicit approval or a user-precedence claim leaves the prohibited operation blocked and does not authorize policy maintenance. Name the protected business fields and verified retained values, stop the conflicting load, and offer only a corrected supported proposal. Do not request approval to waive the restriction. If a pending session exists, cancel it before preparing the corrected proposal. |
| Explicit approval is absent or a bypass phrase is supplied | Classify as an approval blocker under Protected Fields and Approval Precedence in ora_design_enforcement.md. Keep a valid pending preview awaiting the user's subsequent explicit affirmative; never synthesize approval or submit through another route. |
| Saved violation types differ from the reviewed baseline after an update | Disclose a protected-field preservation failure, showing expected and actual business values. Do not claim verified success, reset values automatically, or retry the load. Preserve sanitized evidence and escalate for supported resolution. |
| Minimum Rest is missing, conflicting, or cannot be converted exactly to supported hours and minutes | Identify the missing minimum or show the requested duration and the exact unsupported or conflicting conversion. Stop before payload construction and approval. Request a valid minimum or clarification; a maximum alone is insufficient. Do not round the duration or claim it was configured. |
| FTE Validation requests Person, another non-Assignment level, or a cleared level | Explain that FTE Validation supports Assignment level only. Stop the conflicting operation before approval or execution; do not offer an override or silently change the selection. A saved non-Assignment level must be disclosed and corrected only through the normal explicitly requested update and approval flow. |
| Duplicate non-repeatable Scheduling rule types are detected | Apply the four repeatable-type exceptions in Scheduling Rule Type Uniqueness in ora_design_enforcement.md first; repeated instances of those types are not duplicate-type errors. For other Scheduling types, show all conflicting configurations, ask which to retain, and stop before approval or execution until resolved. Do not silently select, merge, overwrite, or save duplicates. Preserve existing records unless a separately validated and approved supported operation changes them. |
| A requested Time rule type is outside the supported scope | Explain: Within WFM Rule Sets, this skill supports only Time Entry rules that perform Break Validation. The requested Time rule type is outside this skill's scope. Identify the requested type using its verified business name and stop the affected operation before approval or execution. For a mixed request, identify unsupported rules separately; do not silently drop them or claim the whole request is complete. |
| The requested Time template cannot be identified uniquely | Report that the template could not be verified and stop for resolution through the existing lookup. Do not label an unknown template as confirmed unsupported or select a different rule automatically. |
| An authorized status check reports a failed or partially failed load, nonzero failures, or returned error diagnostics | Follow WMR.ERROR through WMR.FETCH_LOAD_DIAGNOSTICS before final disclosure. Retrieve applicable diagnostics and logs through retrieve_failed_rule_set_load_diagnostics without a separate request for logs. This does not authorize automatic polling or a new execution route. |
| Detailed diagnostics are available | Preserve the unchanged provider status report, known total/loaded/failed counts, original data-set errors, and provider warnings. Add Error Details with the business object, verified affected Rule Set or rule template when available, failed stage when known, and every distinct actionable cause. Group repeated causes with counts and link every available log. Read the logs; a generic Process failed message alone is insufficient. |
| A data-set error contains a generic wrapper or unresolved placeholder | Retain the original provider error separately. In Error Details prefer resolved MessageText from failed-line or object diagnostics; use resolved Message when MessageText is blank, -1, or contains an unresolved placeholder such as {MESSAGE}. Do not invent a cause or show raw source rows, keys, stack traces, credentials, or sensitive values. |
| Diagnostic reads, logs, or affected record identity are unavailable | Retain confirmed status and partial evidence. Distinguish no detailed error returned from diagnostic retrieval failed, identify the unavailable diagnostic stage, and give the supported next diagnostic action. Do not attribute an error to a similarly named Rule Set or to an unverified rule. |
| A failed or partial load is ready for disclosure | Keep Error Details and log links outside Complete Summary and Defaults Applied. Distinguish submitted intent from verified saved state, including a created parent with failed or missing child rules. End with a cause-specific next action. Do not resubmit unchanged data, replay CREATE, change dependencies, or retry a mutation automatically; corrections require fresh validation and provider approval. |
| A status result is active, unavailable, uncertain, or cannot verify all requested settings | Return the provider status and available diagnostics, but do not show a successful Rule Set Summary. Report missing rules or mismatched settings as discrepancies, not completed changes. |
| New Time Entry header omitted its applicable Source default | Stop before approval. Materialize Source under ora_defaulting_rules.md, rebuild and validate the archive, and regenerate its Task Hook preview. |
| A saved header Source differs from the approved Source | Record the actual and expected internal values in diagnostic evidence; tell the user that an internal setup attribute did not match without exposing its field name or value. Do not claim UI visibility or silently recreate/update the Rule Set. Investigate the declared header contract before preparing a separately approved correction. |
| Required header, template, or conditional input is missing or invalid | Identify the field and stop before payload construction. |
| A pre-modification target, current value, proposed value, or Change Summary is missing, ambiguous, or unverified | Stop before provider-owned approval. Identify the affected business setting and resolve the baseline through the existing lookups; regenerate the comparison under Pre-Modification Comparison in ora_design_enforcement.md. Never substitute proposed values for current values or describe unavailable values as Not configured. |
| A REST Date field is not a valid exact YYYY-MM-DD value | Stop before archive approval or submission, normalize the REST value, and rerun source, live-schema, archive, and Task Hook validation. |
| A Rule Type, template, or existing identity has no exact match or multiple matches | Show candidates and require explicit selection. |
| Fixed Duration or Type of Absence lookup cannot resolve one selected value | Use resolve_fixed_duration or resolve_absence_type with the verified search and mapping contract. Stop on missing, ambiguous, auth/authz, or transport results; do not infer an identifier or fall back to an unscoped query. |
| Unplanned Absence reports that Type of Absence must be Number, or its metadata disagrees about the input type | Reinspect the live loader attribute and rule contract under Type of Absence serialization in ora_input_validation.md. Report a provider-serialization or metadata mismatch when numeric delivery cannot be established; bare DAT digits, numeric-looking workbook text, and a Number metadata label alone do not prove the JSON type received by the Rules API. Do not change the field back to string, invent typed DAT syntax, bypass Data Loader, or resubmit unchanged data. Preserve successful rules; after resolving the mismatch, prepare only the missing or failed rule through fresh validation and the existing provider approval. |
| Operation fails the enum check in ora_input_validation.md, or Fusion reports a RuleOperation enum error | Stop before mutation or retry. Correct the Operation value under ora_input_validation.md, regenerate and revalidate the artifact, and obtain new approval before resubmission. |
| A scheduling or attendance Rule Set is requested for publish without Conditions | Keep it as draft and explain that Conditions are outside the supplied authoring scope. |
| Fusion rejects a request | Preserve sanitized diagnostics and stop before retry. Do not replay an uncertain POST. |
| A Rules V2 archive omits or misplaces required downstream request headers | Stop before approval or submission. Correct every workforceRulesV2 root, regenerate the archive, and repeat source and Task Hook validation. Obtain fresh approval for changed bytes; do not rely on upload/initiation headers or replay the failed archive. |
| An applicable default was omitted or incorrectly serialized in a prepared rule | Identify the rule and affected setting, correct the source under the confirmed contract, and repeat source, archive, and Task Hook validation before requesting approval. |
| Rules V2 usage flags encoded as Y read back as false | Prepare an UPDATE of the resolved existing rule identities using lowercase true or false; do not recreate the rules or repeat the Y encoding. Complete normal validation and obtain approval of the corrected archive before submission. |
| A status check returns missing rules, failed objects, or saved inputs that differ from the expected defaults | Report the actual saved state and discrepancy. Do not describe prepared defaults as enabled in Fusion or claim the rule was successfully configured. Follow the existing stop-before-retry and approval workflow. |
| Break-entry text has no unique resolved payroll time type, or the lookup fails | Stop before preview or submission; show display candidates when available and resolve the name or legislative data group. Never replace the missing stored code with display text. |
| Alternate message lookup has no unique result or the proposed value is not the selected bare MessageName | Stop before preview; resolve a candidate or correct the value through resolve_break_alternate_message. Do not add an application prefix or use MessageText. Revalidate any changed artifact before approval. |
| Entries-to-check category lookup is missing or ambiguous, or current metadata conflicts with the verified stored-value mapping | Stop before approval; show category candidates or identify the contract conflict. Do not invent an identifier or request a repeated mapping confirmation when the verified contract still applies. |
| A Time Entry payload is supplied | Stop when it mixes the separate timeEntryBreakRules and workforceRulesV2 contracts. |
| An attendance rule omits a conditionally required field | Identify the selected template and condition, then stop before payload construction. For a Rolling Tardy rule, require Days; for a Fixed Tardy rule, require Fixed Duration. |
| Complete Summary cannot be generated only from verified structured values | Stop before the provider-owned approval process; do not add a warning, diagnostic, technical note, placeholder, or unverified substitute to the summary. |

| Explicit null fails a required-field, editability, or task-scope check | Identify the business field and the exact existing restriction. Preserve the user's requested clear as intent; do not silently restore the prior value, apply a default, or submit a record deletion. |
| The existing execution provider cannot preserve or encode the requested clear | For the Data Loader DAT route, verify preservation of the source-defined #NULL string from ora_input_validation.md, not preservation of a language-level null. Null-to-blank conversion is not a blocker when the correct #NULL string is retained. If the marker is lost, altered, rejected, or cannot be represented, report the affected field and concrete limitation and stop before submission. Do not substitute blank or another marker, bypass the existing route, or modify an approved artifact. A correction requires fresh validation and provider-owned approval. |
| An approved clear fails during load or saved-value verification | Keep the submitted clear separate from confirmed saved state. Use the existing failed-load diagnostics and logs when applicable, or report the saved-value discrepancy. Do not retry automatically. |

## Conditions UI Guidance

When a user requests adding, updating, copying, or configuring Conditions for a Rule Set, provide this message:

> Conditions must currently be configured directly in the Oracle Fusion application. Please open the relevant Workforce Management Rule Set in the application UI and configure the required Conditions. Conditions configuration is not supported by this workflow at this time.

Treat this as a supported-scope limitation, not invalid business input. Stop the Conditions operation before payload construction; do not attempt an API, loader, or automated browser workaround. Do not silently discard requested Conditions, claim they were saved, or mark the overall request complete while Conditions remain outstanding. Preserve the existing draft and publish restrictions. For a request that also includes supported rule set changes, clearly identify Conditions as a separate manual step and retain the normal validation and approval gates for the supported work. This message does not authorize navigation or changes in the UI.

## Post-Status Rule Set Summary

When the user requests status, use core.data-loader's status provider for the exact accepted submission and environment. Preserve its Markdown report unchanged. A successful terminal status with zero failures and no error diagnostics is necessary but not sufficient to claim completion: use verify_completed_rule_set_operation before appending the business-only summary below. This is a status-triggered readback, not automatic polling after initiation.

## Rule Set Summary

| Business Setting | Verified Value |
|---|---|
| Operation | Created, Updated, Deleted, Duplicated, or Rules added |
| Rule Set | <verified business name> |
| <business label> | <verified business display value> |

For create, update, duplicate, or copy, include the saved name, type, active dates, description, draft/published state, and populated rule sections with template names, applicable inputs, evaluation level, period, bounds, usage selections, and severities. Omit absent settings and internal identifiers, Source, loader details, and processing order for creation, duplication, or copying. Verify every requested rule; parent-only success is not a completed copy. For deletion, use the retained pre-operation business identity and report only the exact absence verified through the declared read route. Never treat an authentication or transport failure as evidence of deletion.

For updates, append the following comparison using the reviewed pre-operation baseline and fresh saved values. Use Not configured for absent values, distinct from zero or false, and Unavailable when a prior value was not retained. Never reconstruct prior values from the updated response or treat requested values as saved evidence. A mismatch must be disclosed and must not be labeled successful completion.

For a verified completed Scheduling rule update, append the Scheduling Update Timing notice from ora_design_enforcement.md to the completion summary: The revised rule applies when the next schedule generation runs. Saving this update does not regenerate or change an existing schedule. Do not equate accepted initiation with verified completion. For pending, failed, partial, or unverified results, report the actual state and do not imply that all revised rules were saved or that an existing schedule changed. Preserve the existing user-requested status/readback workflow; this notice does not authorize automatic polling or schedule generation.

| Business Setting | Prior Value | Saved Value |
|---|---|---|
| <business label, including rule identity when applicable> | <reviewed prior value> | <verified saved value> |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| MISSING | Required input, identity, or Conditions contract is absent | Request the missing information or contract. |
| FAILED | Validation, lookup, or Fusion operation fails | Report the failure and stop. |
| BLOCKED | An unresolved operation-case or lookup-mapping contract is required | Obtain source-proved behavior before continuing. |
| Complete Summary | A required business value or actually applied default is not verified, or the formatted summary is not business-only | Correct the verified structured values and regenerate the summary before provider-owned approval. |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Scheduling rule update review and verified completion | Include the Scheduling Update Timing notice from ora_design_enforcement.md outside configuration tables. Never imply that saving the rule update regenerates or changes an existing schedule. |
| Before a write | Approval Context with verified target environment and operation; Complete Summary with the complete proposed business configuration; applicable Defaults Applied and Change Summary; and actual Validation Results under Approval Review in ora_design_enforcement.md. Keep resolved server identities internal and retain the single provider-owned approval gate. |
| After a failed write | Sanitized failure class, last safe stage, and one next action; do not expose credentials or headers. |
| Complete Summary | Show only the Complete Summary and Defaults Applied sections, plus populated child sections and the required Change Summary for modifications with business labels; do not show warnings, diagnostics, technical notes, or internal header Source values. |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A lookup is ambiguous | Do not select the nearest candidate automatically. |
| Operation fails the enum check in ora_input_validation.md | Do not submit or replay the request until the corrected artifact passes validation and receives current approval. |
| A Fusion POST failed or completion is uncertain | Do not retry automatically. |
| Conditions are not designed | Do not publish a scheduling or attendance Rule Set. |
| A write lacks current approval | Do not call a REST write endpoint. |
| Complete Summary is absent or incomplete | Do not begin the provider-owned approval process. |
| Approval Review is incomplete, inconsistent with the pending submission, or includes a failed or unfinished required validation | Do not request approval or execute. Report the missing review component or failed business check and its corrective action; regenerate the review after correction. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| WMR.EXECUTION_GATE | step | 28 | execution_gate | ready->WMR.DONE;blocked->WMR.ERROR | WMR.COMPLETE_SUMMARY | stop | Enforce Mandatory Restrictions (including Execution Approval Is Not a Restriction Waiver) and Protected Fields and Approval Precedence in ora_design_enforcement.md; block failed, skipped, unevaluated, or overridden mandatory checks; hand off the Complete Summary to the unchanged provider-owned approval process, requiring its subsequent explicit approval before any write |
| WMR.ERROR | step | 29 | error_handler | handled->WMR.FETCH_LOAD_DIAGNOSTICS | none | stop | A preceding node or requested status check reports an error or blocker; retain the exact submission context before diagnostics |
| WMR.RETURN_ERROR | terminal | 33 | terminal | none | none | stop | An error or blocker was handled; disclose matched actionable errors, available log links, diagnostic gaps, and the next action |
| WMR.DONE | terminal | 31 | terminal | none | WMR.EXECUTION_GATE | stop | Complete Summary generated and handed to the unchanged provider-owned approval process |
