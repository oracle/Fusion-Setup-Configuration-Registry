# Runtime restrictions

These restrictions make the existing findings in [product semantics](policy-interpretation.md) actionable. They describe reviewed source issues; they do not establish current tenant behavior or repair product mappings. Preserve the registered codes. Remove or change a restriction only with product-owned evidence resolving it. The common binder applies a restriction only when the policy uses that attribute.

| Attribute code | Status | Operations | Reason | Evidence |
| --- | --- | --- | --- | --- |
| ExpenseItem.rcptMissingThresholdFlag | blocked | nativePreparation,deployment | Configured binding name differs from the reviewed VO; correction and target validation required. | policy-interpretation.md |
| ExpenseItem.validationStatusCode | blocked | nativePreparation,deployment | Configured binding name differs from the reviewed VO; correction and target validation required. | policy-interpretation.md |
| ExpenseItem.countryofSupply | blocked | nativePreparation,deployment | Configured binding name differs from the reviewed VO; correction and target validation required. | policy-interpretation.md |
| ExpenseItem.licensePlateNUmber | blocked | nativePreparation,deployment | Configured binding name differs from the reviewed VO; correction and target validation required. | policy-interpretation.md |
| ExpenseItem.trxnAvailableDate | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseItem.ccPaymentDueDate | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseItem.toAddressCity | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseItem.roundtripFlag | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; do not substitute DeductRoundTripFlag. | policy-interpretation.md |
| ExpenseItem.personalAmtPaidFlag | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseItem.taxProductCategoryCode | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseItem.ccMerchantCategoryCode | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseAttendees.emailAddress | blocked | nativePreparation,deployment | Attribute absent from the reviewed evaluation VO; supported exposure and population required. | policy-interpretation.md |
| ExpenseItem.empActiveAndNotInAuditList | blocked | nativePreparation,deployment | Active-assignment EXISTS lacks owner correlation; product review and owner-specific transaction tests required. | policy-interpretation.md |
