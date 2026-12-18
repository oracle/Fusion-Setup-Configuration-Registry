# Invoice Approval acceptance cases

Owner: Payables SME; status: acceptance specification, not runtime proof.
The fictional [policy](fixtures/northstar-policy.md), [expected SRC rules](fixtures/invoice-rules.json)
and [source evidence](fixtures/policy-evidence.json) belong to this product.
Shared contract tests consume them. Their identities must not become tenant defaults.

Derive acceptance cases for each actual policy's attributes, boundaries, routing,
dependencies and outcomes. Apply the categories below when relevant; no fixed
number of business units, manager levels, amount bands or notification recipients
is a universal requirement. Synthetic fixtures exercise the shared output
validator using the selected product profile; they are not deployment defaults.

| Case | Expected evidence |
| --- | --- |
| Policy scope values and boundaries | Exact relevant attributes, types, currency/sign, equality boundaries and intended matching rules |
| Creator, requester and submitter differ | Supported hierarchy start uses the intended identity; no substitution |
| Missing manager, hierarchy upper boundary or self-approval | Product-confirmed fallback or visible routing error; no invented approver |
| Group first response | First approval/rejection determines the outcome as configured |
| Parallel group with all responders | Missing vote stays pending; mixed vote follows the configured rejection/default behavior |
| Direct User dataset variant | User recipient remains distinct from a group; one response resolves the assignment |
| Rejection in an earlier block | Later approval blocks and success-only FYI do not run |
| Successful approval | Intended audit FYI runs once with the reviewed recipient type |
| Unmatched BU/currency/type | Explicit reviewed no-match behavior; no silent broadening |
| Complete replacement | Supplied rules fully replace the selected workflow; omitted rules are not restored or merged; reject change-only input |
| DB persisted but BPM apply fails | Incomplete result, correlated upload/request IDs and safe reconciliation; no blind resubmission |
| Functional/ESS/BOSS access requirements | Listed at selection without an assignment audit, administrator evidence or missing-role-adapter blocker |
| Actual authorization denial during a normal operation | Stop the dependent flow, retain diagnostics and request specific remediation; no identity switching or blind write retry |
| Accepted workbook, recorded deployment consent and configured bundled contracts | Continue through normal adapter stages without requesting user contract verification, another checkout or a separate deployment verifier; do not claim unperformed response/readback checks passed |
| Normal response conflicts with the configured contract | Stop that stage with concrete target/status/correlation evidence; preserve partial writes and do not retry a mutation automatically |

For approved target testing, create representative transactions through the
owning Payables transaction workflow, submit/evaluate, and compare actual
approvers, sequence, pending/rejection behavior and FYI to the approved policy.
Record target, configuration version, transaction IDs and observed outcomes in
redacted project evidence. Use the product-supported cancellation/cleanup route
after review; do not silently delete financial transactions.

The supplied [approval initiation SQL helper](initiate-invoice-approval.sql)
is reference material for internal Fusion test databases with the required
application-schema grants and EDN/SOA services. It defaults to preflight and
contains unset target inputs; its execution path commits internally. It is not
an FSCR execution route. Use it only through a separately approved workflow
that explicitly selects that internal test-database operation. Initiation
history alone does not prove rule evaluation or final approval.

Invoice template native import/export remains unverified on the documented
platforms. Journal Approval and a non-approval consumer require their own
product profiles, contracts and cases before claiming cross-product reuse.
