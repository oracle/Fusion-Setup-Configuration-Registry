# Payables Queue Management end-to-end tests

## Fixtures and execution

Create one invoice import rejection, one validated invoice with a hold, and one approval-rejected invoice; run the corresponding product queue evaluation flow and inspect each assigned queue.

Choose an isolated test scope and record real target-environment names, IDs, currencies, dates and actors. Sample labels such as SRC Test Bank are fixture names, not seeded enterprise values. Use supported product UI, import or transaction APIs to create transactions; do not insert workflow or transaction tables directly.

Test Invoice Amount (SRC display `Invoice Amount`) separately for both supported objects:

- `InvoiceHeader.invoiceAmount`: use a validated invoice with a hold and an approval-rejected invoice.
- `InvoiceInterfaceHeader.invoiceAmount`: use an invoice import rejection.

Use an amount condition such as greater than `1000`, or another valid tenant fixture threshold. For each object and applicable flow, test amounts below, equal to and above the threshold. For a greater-than condition, only the above-threshold amount should match; the other amounts should follow the configured fallback. Keep other rule predicates fixed and record the transaction currency. Record each object and flow as a separate test result.

For additional text policies, use exact-match/nonmatch cases. Test nulls, casing, dates and code-versus-name representation only where applicable to the selected field and its registered type.

## Test cases

| Case | Execution | Expected result |
| --- | --- | --- |
| InvoiceHeader — invoice with a hold | Evaluate eligible validated invoices with a hold using `InvoiceHeader.invoiceAmount` below, equal to and above the threshold. | Queue assignment matches the configured amount condition and fallback for each amount. |
| InvoiceHeader — approval-rejected invoice | Evaluate eligible approval-rejected invoices using `InvoiceHeader.invoiceAmount` below, equal to and above the threshold. | Queue assignment matches the configured amount condition and fallback for each amount. |
| InvoiceInterfaceHeader — import rejection | Evaluate eligible invoice import rejections using `InvoiceInterfaceHeader.invoiceAmount` below, equal to and above the threshold. | Queue assignment matches the configured amount condition and fallback for each amount. |
| Matching condition | For each applicable object and flow, create the anchor transaction with all predicates true. | The configured queue is assigned to the intended transaction only. |
| Nonmatching condition | For each applicable object and flow, change one predicate while preserving eligibility. | The configured fallback applies; the transaction does not match the tested rule. |
| Boundary / value representation | Test equality and other supported boundary or representation cases for the selected field. Test null only where an eligible fixture can contain a null value. | Behavior matches the policy and registered type. Unsupported or unresolved configuration values are rejected during authoring or validation. |
| Scope isolation | Create an otherwise equivalent eligible transaction in another BU or other scope supported by the selected rule. | The rule does not apply outside its configured scope. |
| Multiple matches | Create overlapping rule criteria and record ordering/priority. | Observed queue assignment matches the product conflict-resolution semantics and approved policy. |
| Dataset | Use a supported dataset with one match, no match and duplicate-key case. | The output has the required action type; missing or ambiguous results are handled explicitly. |
| Unsupported dataset configuration | If a supported validation path permits submitting a dataset-based configuration, attempt validation without activating it. Otherwise record this negative test as not executable through the available authoring path. | Dataset-based configuration is not accepted as a supported rule for this workbook; record the actual validation outcome. |
| Invalid configuration | Use an invalid queue value or an action option absent from this workflow sheet. | Validation rejects the invalid configuration before activation. |
| Upload and activation | Validate the workbook, export, upload and complete the supported deployment flow. | Record actual workbook validation, upload and activation outcomes separately. |
| Transaction completion | Execute each of the three transaction flows after activation. | Record transaction ID, object, flow, amount, currency, rule version, expected queue, observed queue, final status and expected-versus-actual result. |

## Results

These are executable test procedures, not recorded test results. Record pass/fail only after running the scenario in the target application. If a fixture or execution path is unavailable, record the test as not run with the reason.
