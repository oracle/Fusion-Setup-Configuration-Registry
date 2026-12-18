# Automatic Approvals for Touchless Expenses end-to-end tests

## Fixtures and execution

Create eligible touchless expense items for two different employees, including a matching item, a nonmatching item, an item with attendees, and items on both sides of the aggregation date boundary. Run the product auto-approval process.

Choose an isolated test scope and record real target-environment names, IDs, currencies, dates and actors. Use supported product UI, import or transaction APIs to create transactions; do not insert workflow or transaction tables directly.

Anchor condition: `ExpenseItem.receiptAmount` (SRC display `Receipt Amount`), with test value `100`. Replace the example value with a valid tenant fixture. For numeric policies use below/equal/above threshold cases; for text policies use exact-match/nonmatch cases. Keep other rule predicates fixed.

| Case | Execution | Expected result |
| --- | --- | --- |
| Matching condition | Create the anchor transaction with all predicates true. | The configured routing/action is applied to the intended object only. |
| Nonmatching condition | Change one predicate while preserving eligibility. | The approved fallback applies; no accidental match or default auto approval. |
| Boundary / value representation | Test equality, null, casing, dates and code-versus-name representation for the selected field. | Behavior matches the policy and registered type; unresolved values fail authoring. |
| Scope isolation | Create an otherwise equivalent transaction in another BU, ledger, project, book or employee scope as applicable. | No rule applies outside its intended scope. |
| Multiple matches | Create overlapping rule criteria and record ordering/priority. | Observed conflict resolution matches the product semantics and approved policy. |
| Dataset | Not applicable: supplied template has Data Sets Feature Enabled=false. | Record N/A, not Pass. Do not generate a dataset rule or change the hidden feature flag. |
| Invalid configuration | Use an invalid lookup value or a routing option absent from this workflow sheet. | Validation rejects the rule before activation. |
| Upload and activation | Validate workbook, export, upload and complete the supported deployment flow. | Record actual workbook validation, upload and activation outcomes separately. |
| Transaction completion | Execute the transaction flow described above after activation. | Record transaction ID, rule version, observed route/action, final status and expected-versus-actual result. |
| Employee/date aggregation | Use equal amounts for two employees and dates across the aggregation boundary. | Each person/period is evaluated separately; matching items AUTO_APPROVED and evaluated nonmatches FAIL. |

## Mapping-specific validation

| Case | Execution | Expected evidence |
| --- | --- | --- |
| Four binding-name candidates | After the product fix exists in the target, test each corrected binding with a known non-null value and matching/nonmatching criteria. | Exact registered SRC code retained; target binding, transaction value and observed outcome agree. A metadata edit alone does not pass this test. |
| Eight missing exposures | Attempt authoring with each unavailable field before any supported product exposure is established. | Authoring excludes the field and reports its missing mapping. If exposure is later added, validate population/null handling and matching/nonmatching criteria before releasing it. |
| Owner-specific active/audit status | After product review, use active and inactive expense owners with and without audit-list membership; include an unrelated active person. | Prove the result follows the expense owner, not another person's active assignment. Keep empActiveAndNotInAuditList blocked if this fails. |
| Distribution-derived flags | Use zero, one and multiple distributions, including mixed project assignments and cost centers and null values. | Record result/error and null behavior. Do not claim an all-distributions result based on a single-distribution fixture. |
| NER resolution | Resolve names in the intended BU/project/value-set scope, then introduce a duplicate name and a stale cross-environment ID. | Unique scoped canonical values are accepted; ambiguity and mismatched identity require clarification. Amounts/flags are not sent to identity resolution. |

These are test procedures, not recorded test results. Record pass/fail only after running the scenario in the target application.
