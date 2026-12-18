# Labor Schedule Cost Distribution Derivation end-to-end tests

## Fixtures and execution

Create a labor schedule and controlled payroll-cost distribution input with an effective person assignment, run labor distribution, and inspect the derived expenditure type on the resulting distribution.

Choose an isolated test scope and record real target-environment names, IDs, currencies, dates and actors. Sample labels such as SRC Test Bank are fixture names, not seeded enterprise values. Use supported product UI, import or transaction APIs to create transactions; do not insert workflow or transaction tables directly.

Anchor condition: `LaborScheduleCostDistribution.ExpOrganizationNameId` (SRC display `Expenditure Organization Name`), with test value `SRC Test Organization`. Replace the example value with a valid tenant fixture. For numeric policies use below/equal/above threshold cases; for text policies use exact-match/nonmatch cases. Keep other rule predicates fixed.

| Case | Execution | Expected result |
| --- | --- | --- |
| Matching condition | Create the anchor transaction with all predicates true. | The matching rule overrides the expenditure type on the intended labor cost distribution line. |
| Nonmatching condition | Change one predicate while preserving eligibility so that no rule matches. | The line's existing expenditure type is retained. |
| No rules configured | Create labor cost distributions in an isolated test scope with no override rules configured. | Distribution creation succeeds and the existing expenditure type is retained. |
| Boundary / value representation | Test equality, null, casing, dates and code-versus-name representation for the selected field. | Behavior matches the policy and registered type; unresolved values fail authoring. |
| Scope isolation | Create an otherwise equivalent transaction in another BU, ledger, project, book or employee scope as applicable. | No rule applies outside its intended scope. |
| Multiple matches / First matching row | Make two spreadsheet rows match with different expenditure types and record their row numbers. | The lowest spreadsheet row number determines the expenditure type. |
| Dataset | Use a supported dataset with one match, no match and duplicate-key case. | The output has the required action type; missing or ambiguous results are handled explicitly. |
| Invalid configuration | Use an invalid expenditure type or condition lookup value. | Validation rejects the invalid configuration. |
| Upload and activation | Validate the workbook, export and upload it, and complete the supported upload processing. | Successful upload makes the latest uploaded rules active, with no additional activation step. Record workbook validation and upload outcomes. |
| Transaction completion | Create labor cost distributions after successful rule upload. | Record transaction ID, rule version, resulting expenditure type, final status and expected-versus-actual result. |

These are executable test procedures, not recorded test results. Record pass/fail only after running the scenario in the target application.
