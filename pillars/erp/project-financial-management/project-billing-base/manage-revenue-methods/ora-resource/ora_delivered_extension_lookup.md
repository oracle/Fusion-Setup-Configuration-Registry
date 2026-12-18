# Delivered revenue extension reference lookup

Use the structured lookup in this resource when the user selects a delivered billing
extension, or when their chosen classification/process mode requires its backing
extension. This lookup never decides whether the user wants an optional
association. Capture that choice first and prompt for missing details.

The self-contained catalogue contains only the reviewed delivered extension
values needed for method reference validation. It is available locally with the
skill and has no dependency on external source repositories, remote machines,
storage or framework services.

## Structured lookup

Validate extension dates against qualified target application-date context for every included child. Start and populated end are inclusive; blank/null end is open-ended.
The validator reads this single JSON block; no separate catalogue file is needed.

```json
{
  "schema_version": 1,
  "extensions": [
    {"BillingExtensionName": "Percent Complete Revenue", "CallingProcess": "R", "PredefinedFlag": "Y", "StartDateActive": "1957-01-01", "EndDateActive": ""},
    {"BillingExtensionName": "Percent Current Revenue Fee", "CallingProcess": "R", "PredefinedFlag": "Y", "StartDateActive": "1957-01-01", "EndDateActive": ""},
    {"BillingExtensionName": "Percent ITD Revenue Fee", "CallingProcess": "R", "PredefinedFlag": "Y", "StartDateActive": "1957-01-01", "EndDateActive": ""},
    {"BillingExtensionName": "Percent Spent Revenue", "CallingProcess": "R", "PredefinedFlag": "Y", "StartDateActive": "1957-01-01", "EndDateActive": ""},
    {"BillingExtensionName": "Process Configurator Revenue", "CallingProcess": "R", "PredefinedFlag": "Y", "StartDateActive": "2000-01-01", "EndDateActive": ""}
  ]
}
```

## Resolution

1. Use the exact natural name. A supplied qualified current target observation
   takes precedence, including actual ineligibility or ambiguity; do not conceal
   it with a product default.
2. Otherwise, resolve a known delivered name from this local catalogue. Delivered
   billing extensions need not appear in FSM exports; that absence is expected
   and does not block their reference validation. Record authority as
   `product_reference`, with the containing resource checksum.
3. Resolve a customer-defined name from qualified current Billing Extensions
   export evidence. An arbitrary missing custom name is not a delivered definition.
4. Apply R and predefined-combination rules to the resolved row. Apply inclusive effective-date eligibility using qualified target application-date context. Missing context is REF_UNAVAILABLE; malformed context or date evidence is REF_INCOMPLETE. Ordinary no-child methods need none.
   The lookup does not supply the user's configurator-assignment processing order.
   Capture that input separately when the selected association requires it.
5. Prepare only the user's selected optional assignment, plus disclosed required
   percentage/process backing. The native package uses natural names, not reference IDs.

This reference is not a claim of current target observation, target patch parity or
successful assignment creation. Governed Data Loader validation/import and a
fresh independent saved-state comparison remain mandatory. A real native
reference failure is retained and investigated; do not create or modify a reference
to conceal it.
