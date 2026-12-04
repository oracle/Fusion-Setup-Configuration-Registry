# Funds capture payment method design enforcement

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: IBY_FC_PAYMENT_METHOD::Attribute1, IBY_FC_PAYMENT_METHOD::Attribute10, IBY_FC_PAYMENT_METHOD::Attribute11, IBY_FC_PAYMENT_METHOD::Attribute12, IBY_FC_PAYMENT_METHOD::Attribute13, IBY_FC_PAYMENT_METHOD::Attribute14, IBY_FC_PAYMENT_METHOD::Attribute15, IBY_FC_PAYMENT_METHOD::Attribute2, IBY_FC_PAYMENT_METHOD::Attribute3, IBY_FC_PAYMENT_METHOD::Attribute4, IBY_FC_PAYMENT_METHOD::Attribute5, IBY_FC_PAYMENT_METHOD::Attribute6, IBY_FC_PAYMENT_METHOD::Attribute7, IBY_FC_PAYMENT_METHOD::Attribute8, IBY_FC_PAYMENT_METHOD::Attribute9, IBY_FC_PAYMENT_METHOD::AttributeCategory, IBY_FC_PAYMENT_METHOD::Code, IBY_FC_PAYMENT_METHOD::Description, IBY_FC_PAYMENT_METHOD::EndDate, IBY_FC_PAYMENT_METHOD::FormatValue, IBY_FC_PAYMENT_METHOD::InactiveDate, IBY_FC_PAYMENT_METHOD::InstrumentType, IBY_FC_PAYMENT_METHOD::PaymentChannelCode, IBY_FC_PAYMENT_METHOD::PaymentChannelName, IBY_FC_PAYMENT_METHOD::SeededFlag, IBY_FC_PAYMENT_METHOD::StartDate, IBY_FC_PAYMENT_METHOD_TRANSLATION::Description, IBY_FC_PAYMENT_METHOD_TRANSLATION::Language, IBY_FC_PAYMENT_METHOD_TRANSLATION::PaymentChannelCode, IBY_FC_PAYMENT_METHOD_TRANSLATION::PaymentChannelName, IBY_FC_PAYMENT_METHOD_TRANSLATION::SourceLang, ORA_IBY_FC_PAYMENT_METH_ATTR::AttributeApplicability, ORA_IBY_FC_PAYMENT_METH_ATTR::AttributeCode, ORA_IBY_FC_PAYMENT_METH_ATTR::PaymentFlow, ORA_IBY_FC_PAYMENT_METH_ATTR::PaymentMethodCode -->
<!-- fscr-update-fields: IBY_FC_PAYMENT_METHOD::Attribute1, IBY_FC_PAYMENT_METHOD::Attribute10, IBY_FC_PAYMENT_METHOD::Attribute11, IBY_FC_PAYMENT_METHOD::Attribute12, IBY_FC_PAYMENT_METHOD::Attribute13, IBY_FC_PAYMENT_METHOD::Attribute14, IBY_FC_PAYMENT_METHOD::Attribute15, IBY_FC_PAYMENT_METHOD::Attribute2, IBY_FC_PAYMENT_METHOD::Attribute3, IBY_FC_PAYMENT_METHOD::Attribute4, IBY_FC_PAYMENT_METHOD::Attribute5, IBY_FC_PAYMENT_METHOD::Attribute6, IBY_FC_PAYMENT_METHOD::Attribute7, IBY_FC_PAYMENT_METHOD::Attribute8, IBY_FC_PAYMENT_METHOD::Attribute9, IBY_FC_PAYMENT_METHOD::AttributeCategory, IBY_FC_PAYMENT_METHOD::Code, IBY_FC_PAYMENT_METHOD::Description, IBY_FC_PAYMENT_METHOD::EndDate, IBY_FC_PAYMENT_METHOD::FormatValue, IBY_FC_PAYMENT_METHOD::InactiveDate, IBY_FC_PAYMENT_METHOD::InstrumentType, IBY_FC_PAYMENT_METHOD::PaymentChannelName, IBY_FC_PAYMENT_METHOD::StartDate, IBY_FC_PAYMENT_METHOD_TRANSLATION::Description, IBY_FC_PAYMENT_METHOD_TRANSLATION::PaymentChannelName, IBY_FC_PAYMENT_METHOD_TRANSLATION::SourceLang, ORA_IBY_FC_PAYMENT_METH_ATTR::AttributeApplicability -->

Source authority: reviewed exact-task FSM metadata, ADF service/EO contracts and Oracle documentation identified below. Validation of supplied values and package structure uses those explicit contracts. Live values require the named read-only resolver; cached examples are not target authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCPM_DESIGN | step | 50 | design_enforcement | passed->FCPM_GATE;failed->FCPM_STOP | FCPM_DEFAULT | stop | Selected task request; apply only the conditional source rows relevant to the request |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and intent | Confirm exact entity operations, keys and requested changes |
| 2 | Dates and relationships | Apply design rules below |
| 3 | Review design | Show complete normalized request, defaults, preserved values, unresolved relevant facts and business effect before central preview |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| All operations | Error |  | Rename, key conflict or parent mismatch | Use stable key; never mutate another parent or flow | Only corrected business input |
| StartDate and EndDate present | Error |  | StartDate after EndDate | Require ordered ISO dates. InactiveDate is independent; no inferred alias | Only corrected business dates |
| Nonblank semantic DFF request | Error |  | Current deployed context/segment/value-set mapping not established | Use lookup-resource configured metadata review; preserve existing raw values when unchanged | No guessed mapping |
| Billing address or security code requirement | Error |  | Trying to persist transient root InstrBillingAddress or InstrSecurityCode | Target the explicit applicability child composite key; do not use root transient setter | Explicit corrected target |
| CVV enforcement outcome requested | Warning |  | Claiming stored REQUIRED proves transaction enforcement | Reviewed Get_Payment_Channel_Attribs consumer returns security-code OPTIONAL. Establish transaction-consumer behavior separately | No enforcement promise |
| Physical removal requested | Error |  | No source-qualified FSM CSV delete mechanism | Explain unsupported removal boundary; offer end-date only when it meets business intent | Explicit business decision |
| Root name or description changed | Warning |  | Root/TL business text conflicts or unintended translation changes | Reconcile all language rows from fresh export. Do not assume automatic TL propagation | Explicit resolved text scope |
| Bulk operations | Error |  | Duplicate/conflicting identities or unsupported entity ownership | Validate every requested record, preserve non-target rows, and preview complete scope | Correct explicit input |


Create and update are source-supported; end-dating is an update. Import persistence requires fresh target and non-target reconciliation. End-dating does not restore prior absence. Seeded UI read-only controls and service mapping differ; disclose relevant differences rather than infer universal immutable fields. Source: SRC-CODE-01/03/04/05/07/09/10/11/12, SRC-DEEP-CONSUMER, SRC-DEEP-MLS, SRC-DEEP-ASSOC-TL.
