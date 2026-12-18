# Schedule of Values Approval end-to-end tests

For standalone business policy inputs and the separate expected-results guide, use the [FSCR policy-document tests](fscr-policy-tests.md).

## Fixtures and execution

Create a schedule-of-values version for an eligible project/contract with known planned allocations and SOV line amounts, then submit that exact version for approval. Create a second version to verify version-specific evaluation.

Choose an isolated test scope and record real target-environment names, IDs, currencies, dates and actors. The synthetic names in the FSCR policy documents are fixture references, not seeded enterprise values. Use supported product UI, import or transaction APIs to create transactions; do not insert workflow or transaction tables directly.

Anchor condition: `SovVersions.sovAmount` (SRC display `Amount`), with test value `1000`. Replace the example value with a valid tenant fixture. For numeric policies use below/equal/above threshold cases; for text policies use exact-match/nonmatch cases. Keep other rule predicates fixed.

| Case | Execution | Expected result |
| --- | --- | --- |
| Matching condition | Create the anchor transaction with all predicates true. | The configured routing/action is applied to the intended object only. |
| Nonmatching condition | Change one predicate while preserving eligibility. | No authored rule matches. Exercise only an explicitly agreed fallback; record framework no-match behavior separately and do not assume automatic approval. |
| Boundary / value representation | Test equality, null, casing, dates and code-versus-name representation for the selected field. | Behavior matches the policy and registered type; unresolved values fail authoring. |
| Scope isolation | Use another eligible project in the same BU and a project in another BU where available. | No rule applies outside its explicit project/BU scope. Do not invent ledger, book or employee conditions absent from this workflow. |
| Multiple matches | Create overlapping rule criteria and record ordering/priority. | Observed conflict resolution matches the product semantics and approved policy. |
| Dataset | Use a supported dataset with one match, no match and duplicate-key case. | The output has the required action type; missing or ambiguous results are handled explicitly. |
| Invalid configuration | Use an invalid lookup value or a routing option absent from this workflow sheet. | Validation rejects the invalid configuration; do not infer a separate activation step. |
| Upload processing | Choose Generate Rule File in a working XLSM, then use the verified FSM task's Upload and Submit flow for the generated ZIP in an agreed isolated write test. | Record native workbook validation, ZIP generation, upload and actual resulting configuration separately. Do not guess an ESS job or activation action. |
| Transaction completion | Execute the transaction flow described above after successful supported upload/configuration processing. | Record transaction ID, rule version, observed route/action, final status and expected-versus-actual result. |

These are executable test procedures, not recorded test results. Record pass/fail only after running the scenario in the target application.

## SOV workflow regression cases

Expected calculations and status transitions below come from the [reviewed source](../source-mapping.md). Cases marked as validation targets require verification in the selected environment.

| Case | Execution | Expected result / validation target |
| --- | --- | --- |
| Version total and isolation | For version A, use line amounts 400 and 600. Create version B with a different total; submit A. | SovVersions.sovAmount is 1000 for A and excludes B. This is a line sum, not one line value. |
| Planned amount | For A, use task-SOV associations with PlannedSovAmount 250 and 350, distinct from the line amounts. | sovPlannedAmount is 600; sovAmount remains 1000. |
| Empty/null aggregate | Where supported, create a fixture with no contributing rows or all contributing values null. Otherwise exercise the getter through an approved integration test. | Each SOV amount getter returns zero. Null contributions do not erase non-null contributions. |
| Contract resolution | Test no active current-version contract link, multiple links to one contract, and links to two distinct contracts. | The SOV contract getter returns null, the one contract ID, and null respectively. Name/number/customer population must be checked separately in the fact payload. |
| Contract customer/population order | Use multiple CUSTOMER parties where supported; inspect related transient fields before and after contract resolution. | Validation target: record the selected party and actual payload population. The getter takes the first header result and does not filter PrimaryYn. Do not assume a primary customer. |
| Contract/project amounts | Link the same contract to projects A and B with different funding/billing values; submit SOV for A. | Contract Amount sums contract lines for the selected contract version. Project funding/billing calculations use A's Bind_ProjectId and active links. Verify that runtime replaces the VO default project bind. |
| Billing-summary grain | For one eligible linkage, provide summary rows at different period, aggregation-level or currency-type grains through supported processing. | Validation target: reconcile returned PcBilled sum against the intended business amount. The reviewed getter/criteria do not filter those dimensions. |
| Status identity | Give the SOV and its project different status codes/display names. | soVersionStatus and sovVersionStatusCode describe the SOV status domain; Project.projectStatusName/projectStatusCode describe the project. |
| Submitter identity | Have one user create the version and another last update/submit it. Inspect username, display name, email and person number. | Submitter User and requester derive from LastUpdatedBy. Optional person/resource details may be absent; they must not be replaced with creator or manager details. |
| Repeating resource scope/dates | Use two assignments where the required role and user occur on different rows; add future-started and expired assignments plus assignments starting/ending today. | Role/user predicates must match one eligible row. Current-date boundaries are inclusive; future/expired assignments are excluded by view criteria. Verify the runtime collection is restricted to the SOV project. |
| Fact/collection compatibility | Upload a compatible workbook and exercise SOV, Project, Contract and Project Resources conditions. Inspect deployed SRC and FARE metadata. | SovVersions is the SRC stage/FactSD collection; ScheduleofValues is the current FARE root. FactSD has workflow-prefixed fact names with separate aliases. Verify the FARE ProjectId-to-ProjectId and ContractId-to-Id bindings and no collection-name mismatch or Zero or Null collections error. |
| Self-approval / sample policy | Submit with the primary project manager as requester and with another requester. Test the explicitly authored auto-approval rule separately from human routing. | Apply the sample rule only to its stated scenario and verify ProhibitSelfApproval behavior. |
| Header currency | Use an SOV currency different from the approver's preference. | Header amount uses the configured SOV currency. Independently confirm CurrencyConvAllowedFlag = N for rule attributes; display currency does not enable condition conversion. |
| Supported postprocessing | For each of the four pending statuses, run APPROVE, FINAL, REJECT, WITHDRAW and ERRORED through a supported test harness. | Validate all 20 outcomes against the [transition table](../policy-interpretation.md#status-transitions-after-workflow-completion), including the persisted status on the exact version. |
| Unsupported postprocessing | Through an approved test harness, use an absent version ID or unsupported status/outcome combination. | The AM raises IllegalArgumentException. For wrapper failures, inspect REJECTED history and attempted reset; a true wrapper return alone is not proof of approval. |
| Approver comments / TAC history | Approve and reject with distinct comments from actual approvers; inspect TAC history, supported history output and notes/history-line linkage through approved diagnostics. | Validate FinancialCommonWorkflow/category PrjPjfScheduleOfValuesApproval, note type PJF_SOV_APPROVAL, visibility INTERNAL and source object PJF_SOV_APPROVAL_HIST. Exact comments and approver identity must belong to the correct transaction/history line. Status success alone does not establish ZMM_NOTES persistence or correct linkage. |
| Notification attachments | Add an attachment through the approval notification where enabled; inspect its supported notification/history access. | Validate category PROJECT_SOV, entity PJF_SOV_VERSIONS_B and key sov_version_id against the submitted version, with access restricted as intended. This verifies workflow attachments, not an application-level SOV attachment UI. |

For every executed case, retain transaction/version/project IDs, fact payload, workbook/configuration version, user, expected versus actual values, approval/history identifiers and final persisted status. Do not insert workflow or transaction tables directly to create fixtures.
