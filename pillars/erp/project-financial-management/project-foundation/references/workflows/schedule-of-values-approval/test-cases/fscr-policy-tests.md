# SOV FSCR policy-document tests

These proposed business policies are inputs for testing FSCR interpretation and rule generation. They are not approved production policies or recorded test results. Run each policy in a separate isolated configuration; do not activate all four together. Pass only the selected policy document to FSCR as the business input. Keep this expected-results guide with the tester.

## Policy inputs

| Input | Purpose |
| --- | --- |
| [Primary project manager](fscr-policy-documents/01-primary-project-manager-policy.md) | Two explicit routing branches matching the supplied template's sample intent, with project isolation. |
| [Amount thresholds](fscr-policy-documents/02-amount-threshold-policy.md) | Numeric boundaries, exact currency, distinct amount meanings and an explicit automatic-rejection branch. |
| [Project and business unit](fscr-policy-documents/03-project-business-unit-policy.md) | Scoped entity resolution, AND conditions and a fixed-user route. |
| [Clarification and unsupported requests](fscr-policy-documents/04-clarification-and-unsupported-requests.md) | Ambiguity, unavailable DFF conditions, unsupported conversion and unspecified fallback behavior. |

## Fixture preparation

Use the supplied ScheduleOfValuesApprovalRulesTemplate.xlsm baseline, version 11.13.26.10.0, and workflow PrjPjfScheduleOfValuesApproval. Confirm its compatibility with the target environment using the [enablement instructions](../enablement.md).

The policy names, usernames and amounts are synthetic test inputs, not seeded enterprise data. Before a positive generation run, replace the references in a working copy with real, uniquely resolved values. Preserve the original documents as reusable inputs. Record project number/ID, business-unit name/ID, approver usernames, requester, currency and submitted version ID. Verify that the fixed reviewers can receive approval assignments. Use a submitter different from the routed approvers for human-routing cases.

Prepare two projects in the relevant business unit and, where supported, another eligible project in a different business unit. Prepare multiple SOV versions with deliberately different totals. For the ambiguous-project test, arrange two permitted lookup candidates with the same project name, or use a controlled resolver fixture returning two candidates; do not claim ambiguity was tested with a unique match.

Resolve names using supported target-environment lookup facilities. This test guide does not assert a REST endpoint or SQL lookup that has not been verified. If the required resolver or fixture cannot be supplied, record that case as blocked rather than generating fabricated values.

## Interpretation oracle

Check these bindings against the [attribute dictionary](../object-attribute-metadata/attributes/src-sov-versions.md), [Project dictionary](../dependent-objects/src-project.md) and [policy semantics](../policy-interpretation.md).

Use the [explicit NER classifications and resolution profiles](../dependent-objects/src-enterprise-context.md) for each recognized entity. Verify that Yes candidates retain the entity's scope and exact selected field projection, while No fields use typed-literal or controlled-value validation. Run the register's NER verification cases alongside the scoped and negative policies below; a Yes classification does not certify a configured live lookup connector.

| Business meaning | Expected binding |
| --- | --- |
| Submitted-version amount | Schedule of Values.Amount / SovVersions.sovAmount, BigDecimal |
| SOV currency | Schedule of Values.Currency Code / SovVersions.sovCurrencyCode, String |
| SOV project number | Schedule of Values.Project Number / SovVersions.sovProjectNumber, String |
| Project business unit | Project.Project Business Unit Name / Project.businessUnitName, String; use businessUnitId only after resolving its canonical ID and choosing that field explicitly. |
| Submitter username | Schedule of Values.Submitter User / SovVersions.submitter |
| Primary manager username | Project.Primary Project Manager User / Project.primaryProjectManager |
| Human approval action | User routing, with the resolved username or the primary-manager attribute reference, as supported by the template. |
| Automatic decisions | Exact Auto Approve or Auto Reject routing values. |

The project condition may use Project.projectNumber instead of SovVersions.sovProjectNumber only when the interpreted object is explicitly Project and its association is preserved. Do not confuse the field codes or display labels. Do not substitute a display name or email address for a username. Keep all amount literals numeric and project reference numbers textual.

The primary-manager policy requires comparing the submitter with the manager reference as the supplied sample rules do. Confirm the generated representation through the template's supported controls; do not flatten the manager into a permanently fixed username or add hidden columns.

## Expected results

| Case | Input / fixture | Expected interpretation or behavior |
| --- | --- | --- |
| PM-1 | Policy 01; different submitter and primary manager. | One matching Medium-priority User route to this project's primary manager. |
| PM-2 | Policy 01; submitter is the primary manager. | Explicit Auto Approve branch; no human self-approval assignment. |
| PM-3 | Policy 01; manager or submitter username missing. | Report uncovered identity behavior; do not infer a comparison result or fabricate an approver. |
| AMT-1 | Policy 02; USD totals 0, 99999.99 and 100000. | Primary-manager branch only. |
| AMT-2 | Policy 02; USD totals 100000.01 and 250000. | Finance-reviewer branch only. |
| AMT-3 | Policy 02; USD total 250000.01. | Auto Reject branch only. |
| AMT-4 | Policy 02; two USD lines 60000 and 50000; planned amount deliberately different. | Version total 110000 selects the finance reviewer; neither one line nor planned amount determines the branch. |
| AMT-5 | Policy 02; another version has a different total. | Evaluate the submitted version only; exclude the other version's rows. |
| AMT-6 | Policy 02; negative total, another project or non-USD currency. | No match to the authored rules. Record actual framework no-match behavior separately; do not assume approval or rejection. |
| SCOPE-1 | Policy 03; matching project number and BU. | Medium-priority User route to the scope reviewer. |
| SCOPE-2 | Policy 03; same BU but another project, or another BU. | AND scope does not match. No implicit fallback is added. |
| SCOPE-3 | Policy 03; unresolved reviewer or ambiguous project/BU. | Ask for missing identity/scope details; leave the affected rule ungenerated until resolved. |
| NEG-A | Request A; no domain specified for Status or Active. | Ask whether the policy means SOV status or project status, then resolve the exact applicable value. Do not silently choose a field or code. |
| NEG-B | Request B with two project-name candidates. | Ask for BU/project number; never choose the first candidate. |
| NEG-C | Request C. | Explain that the reviewed SOV SRC mapping exposes no Risk Category DFF condition. Do not map it to Description, another field or a hidden column. |
| NEG-D | Request D. | Explain that the reviewed rule attributes do not allow currency conversion. Request a policy using explicit supported currencies and thresholds; do not invent a conversion rule. |
| NEG-E | Request E. | Ask for explicit policy coverage/fallback and currency scope; do not invent automatic approval or a framework default. |

For negative inputs, a clarification or unsupported-field response is the expected successful test outcome. Once the missing information is supplied, reassess only the affected request. These are intended results, not claims that the current FSCR implementation has passed them.

## Generation and transaction checks

For each valid policy, retain the original business input, substituted input, interpreted rules, resolved entities, generated workbook and validation output. Check workflow identity, Approval Rules sheet, exact labels, numeric operators, currency/project/BU predicates, priorities and routing-dependent fields. Confirm the amount intervals do not overlap and that no extra fallback, DFF, currency-conversion or unrelated-product rule was generated.

Run workbook validation and supported macro/export/import processing in the target environment; record each outcome separately. Then create and submit the corresponding transactions through supported product flows. Record actual rule matches, approver assignments, automatic decisions, final version status and history. For activation requests, successful approval should produce SOV_ACTIVE and rejection should return SOV_DRAFT; use the existing [transition table](../policy-interpretation.md#status-transitions-after-workflow-completion) for other supported pending states.

Use the broader [SOV regression scenarios](acceptance-cases.md) for comments, attachments, resource scope, contract calculations and other workflow checks. Do not equate successful policy parsing or workbook generation with successful transaction execution.

## Evidence and cleanup

For every case record case ID, environment/release, template version, input revision, resolved fixture identifiers, expected result, actual result, evidence location and Pass/Fail/Blocked/Not run. Do not fill a pass result without execution evidence.

Before changing rules, retain the existing supported configuration and agree the isolated test scope. After testing, withdraw pending test approvals where supported, restore the previous configuration through the supported product process, verify the test rules are no longer active, and remove or retire only test-owned fixtures where the product permits it. Retain required approval/history evidence. Do not delete shared users, projects or business units, or directly modify workflow/transaction tables for cleanup.
