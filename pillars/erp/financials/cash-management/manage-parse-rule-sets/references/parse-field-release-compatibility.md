# Parse field lookup release compatibility

Parse rules support bank-statement import by extracting content from selected source fields into selected target fields according to the rule expression. SourceField uses CE_PARSE_SOURCE_FIELD; TargetField uses CE_PARSE_TARGET_FIELD. The existence of a corresponding CE_STATEMENT_LINES column does not make a value selectable or importable through either lookup.

## 26.10 contract

The following 27A additions are unavailable in both lookup domains for this 26.10 contribution. Reject their codes and business labels before candidate generation or handoff:

| Code | Business label |
|---|---|
| COUNTERPARTY_NAME | Counterparty Name |
| COUNTERPARTY_IDENTIFIER | Counterparty Identifier |
| COUNTERPARTY_IBAN | Counterparty IBAN |
| CREDITOR_REFERENCE | Creditor Reference |
| COUNTERPARTY_AGENT_NAME | Counterparty Agent Name |
| COUNTERPARTY_AGENT_IDENTIFIER | Counterparty Agent Identifier |
| MANDATE_IDENTIFICATION_NUMBER | Mandate Identification |

MANDATE_ID is an existing distinct lookup code retained in this package. Do not remove it or alias it to MANDATE_IDENTIFICATION_NUMBER. Source and target domains also retain their separate codes, including CUST_REFERENCE versus CUSTOMER_REFERENCE and CONTRACT_ID versus CONTRACT_IDENTIFICATION. Other source-backed legacy values remain in ora_reference_lookups.md and the executable descriptor. Do not infer any new value from a column name.

One unavailable choice stops the whole bulk/mixed candidate. Ask for a supported business choice without creating lookup seed data, silently substituting a field or using a failing import to discover this known constraint. Generic application validation remains authoritative for other product conditions; it does not waive this known release restriction.

## 27A migration: 27.01-maintenance and main (27.04)

Before carrying this skill to either later branch, obtain release-matched seed evidence independently for CE_PARSE_SOURCE_FIELD and CE_PARSE_TARGET_FIELD. Regenerate the allowed code/label domains and tests using that evidence. Review MANDATE_IDENTIFICATION_NUMBER separately from MANDATE_ID; do not equate them by similar labels. Retain 26.10 exclusions only for 26.10, and enable later additions only when the destination release's seeds establish availability. Revalidate package, normalization, validation and supported behavior on the destination release. A design document or a matching database schema alone does not prove deployment to every environment.

## Evidence and boundary

SRC-PRS-27A-LOOKUP-ADDITIONS: TSA - Statement Import and Reconciliation Enhancements, page 21770577469, version 54, Parse rules / Seed Data Changes. The 27A enhancement lists the seven codes above as new entries in each lookup. The task owner's release correction confirms their absence in 26.10. Existing legacy domains retain their separately recorded implementation evidence. The private source capture and review dialogue remain developer evidence, outside customer packaging.

This note changes no record identity, default, supported operation, business field type or cleanup policy. It does not authorize seed creation, bank-statement execution or any import, and it does not constitute 26.10 live qualification.
