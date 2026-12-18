# Policy Retention Precedence

## Effective Purge Retention

| Situation | Effective Purge Duration |
|---|---|
| BSV override exists | BSV detail RetentionYears |
| No BSV override; ledger override exists | Ledger detail RetentionYears |
| No ledger override | Business-object RetentionYears |

Both detail scopes reference their BO using BusinessObjectCode. Only the BO
has archive retention. The ledger/BSV creation rule and new-ledger purge default
are owned by ora_defaulting_rules.md; identities and native fields are owned by
ora_input_validation.md.

## Source Basis

The agreed rule set combines user requirements, reviewed populated FSM export
structure, and the reviewed setup-service model. Parent purge >= archive and
purge precedence are documented in Oracle How You Archive and Purge Accounting
Data, policy setup section:
https://docs.oracle.com/en/cloud/saas/financials/26c/faigl/how-you-archive-and-purge-accounting-data.html.
The 27A/26D topic pages were unavailable when rechecked; 26C is the accessible
policy documentation source, reverified on 2026-12-03. Its policy section
describes ledger/BSV override additions and retention settings. The whole-year range 1 through 100 and defaulting
behavior above are explicit skill requirements accepted by the user.

The reviewed native detail representation confirms -99 for ledger scope and
blank LegalEntityIdentifier where no entity is carried. Do not treat examples
or another environment's export as a current target baseline. This skill does
not claim to validate ledger-to-BSV or BSV-to-entity assignment mappings.
