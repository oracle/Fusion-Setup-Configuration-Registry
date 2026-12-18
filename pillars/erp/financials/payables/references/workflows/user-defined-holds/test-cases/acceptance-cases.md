# User-Defined Holds end-to-end tests

## Fixtures and execution

Create a payable invoice with controlled header and line values, then invoke the product validation/hold-evaluation flow. Inspect hold placement. For release tests, create an explicitly identified manual hold and verify the configured release behavior.

Choose an isolated test scope and record real target-environment names, IDs, currencies, dates and actors. Sample labels such as SRC Test Bank are fixture names, not seeded enterprise values. Use supported product UI, import or transaction APIs to create transactions; do not insert workflow or transaction tables directly.

Anchor condition: `InvoiceHeader.invoiceAmount` (SRC display `Invoice Amount`), with test value `1000`. Replace the example value with a valid tenant fixture. For numeric policies use below/equal/above threshold cases; for text policies use exact-match/nonmatch cases. Keep other rule predicates fixed.

| Case | Execution | Expected result |
| --- | --- | --- |
| Matching condition | Create the anchor transaction with all predicates true. | The configured routing/action is applied to the intended object only. |
| Nonmatching condition | Change one predicate while preserving eligibility. | The approved fallback applies; no accidental match or default auto approval. |
| Boundary / value representation | Test equality, null, casing, dates and code-versus-name representation for the selected field. | Behavior matches the policy and registered type; unresolved values fail authoring. |
| Scope isolation | Create an otherwise equivalent transaction in another BU, ledger, project, book or employee scope as applicable. | No rule applies outside its intended scope. |
| Multiple matches | Create overlapping rule criteria and record ordering/priority. | Observed conflict resolution matches the product semantics and approved policy. |
| Dataset | Use a supported dataset with one match, no match and duplicate-key case. | The output has the required action type; missing or ambiguous results are handled explicitly. |
| Invalid configuration | Use an invalid lookup value or a routing option absent from this workflow sheet. | Validation rejects the rule before activation. |
| Upload and activation | Validate workbook, export, upload and complete the supported deployment flow. | Record actual workbook validation, upload and activation outcomes separately. |
| Transaction completion | Execute the transaction flow described above after activation. | Record transaction ID, rule version, observed route/action, final status and expected-versus-actual result. |
| Manual hold release setting | Exercise Release Manual Holds=No and Yes against explicitly selected manual holds. | Only the configured release behavior occurs; placement and release results are recorded separately. |

These are executable test procedures, not recorded test results. Record pass/fail only after running the scenario in the target application.
