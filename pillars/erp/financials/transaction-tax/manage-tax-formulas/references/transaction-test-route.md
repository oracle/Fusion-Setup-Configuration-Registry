# Transaction calculation test: confirmed service shape and route gap

**Current scope decision — 27 November 2026:** standalone transaction calculation
is excluded from this formula setup skill's readiness gates by user direction.
Applicable formula use will be verified with the other tax setup in integrated
transaction validation. MTF-PENDING-07 is deferred to that workflow, not a
standalone NOT RUN blocker or a calculation PASS. The research below is retained
for a future explicitly selected integrated calculation test; it does not impose
new requirements on formula setup creation or saved-setting verification.

Use this reference for MTF-PENDING-07. It records research and readiness limits;
it is not an executable adapter or authorization to call a service.

## Release and source

The Financials documentation landing page resolved to 26D on 27 November 2026.
The attempted 26D Tax Calculation Service topic was inaccessible. The following
facts come from the accessible [26C service topic](https://docs.oracle.com/en/cloud/saas/financials/26c/oeswf/taxcalculationservice-d16553e4301.html);
their target-release contract still requires verification before execution.

## Corrections to the diagnostic sample

The service topic's business title is Tax Calculation Service, but its QName is
`TaxableTransactionService` and its WSDL path is
`/fscmService/TaxableTransactionService?WSDL`. Do not derive an endpoint from the
business title. The `calculateTransactionTaxEstimate` operation takes
`transactionRow`, not `transaction`, and is described as quote-mode calculation.

The documented [header object](https://docs.oracle.com/en/cloud/saas/financials/26c/oeswf/taxabletransaction-d16553e39121.html)
uses fields such as `BusinessUnitName`, `LedgerName`, `LegalEntityDescription`,
`EventClassName`, `TrxNumber`, `TrxDate` and `TrxCurrencyCode`. It does not establish
the arbitrary numeric identifiers used in the existing diagnostic sample as
valid input fields for this operation. Do not send those examples unchanged.

The documented [line object](https://docs.oracle.com/en/cloud/saas/financials/26c/oeswf/taxabletransactionline-d16553e38319.html)
uses `TrxLineNumber`, `TrxLineQuantity`, `LineAmount`, `ShipFromLocation` and
`ShipToLocation`, among other attributes. LineAmount is an AmountType and
quantity is a MeasureType; confirm their XML shape and element order from the
target WSDL/XSD rather than copying a scalar-only diagnostic template.

## Reuse boundary

The customer-upload skill demonstrates a task-owned fixed-operation read adapter
over the existing core byte transport. It proves that a SOAP-specific adapter
can reuse central OAuth/TLS rather than handling tokens itself. Its customer
operation allowlist does not support tax calculation, and the JSON-only REST
CLI body loader cannot serialize a SOAP envelope. Neither route may be invoked
with an arbitrary tax action as a substitute for an unimplemented tax adapter.

Other tax setup skills provide parent/owner identity validation patterns. Their
setup packages are not transaction requests; a status created with blank
EffectiveTo does not prove update clearing of a formula field.

## Required execution and assertion contract

Before offering execution through the transactional coordinator, establish:

- Target WSDL/XSD and fixed operation binding; central transport and auth
  selection; role evidence; strict one-header/one-line request bounds; no write
  retries; effect/retention and timeout behavior.
- Actual valid target names, event context, parties/locations, effective setup,
  and an independently derived expected result. Synthetic USD 100 and quantity
  1 are acceptable test values; fabricated target references are not.
- Proof that the selected custom formula is invoked through the effective tax
  default or rule. The documented [result object](https://docs.oracle.com/en/cloud/saas/financials/26c/oeswf/detailtaxlineresult-d16553e39629.html)
  exposes TaxAmount, TaxRate, TaxRateCode, Tax and TaxRegimeCode, but does not
  document a formula-code or taxable-basis result attribute. A correct-looking
  amount alone cannot prove that this formula was exercised. A supported
  formula-selection/result evidence path is still required.
- A reviewed offering-owned check with explicit assertions, result parser,
  duplicate/stable-key handling, actual execution preview and separate cleanup
  outcome. Schema-valid text alone is not execution support.

The inspected repository does not supply this complete route. Record the
standalone calculation case as deferred to integrated validation under the
current scope decision. Only a future explicitly selected transaction execution
attempt should report its missing route as that attempt's preflight blocker.
Do not promote a local arithmetic example, XML check or setup import to a
successful transaction test. This test uses its own transaction execution
preview; setup Data Loader approval does not authorize a transaction call.
