# Customer profile class defaulting

Preserve user-provided values and all unspecified update values. UI-only defaults are evidence about UI initialization, not FSM defaults. Confirm and explicitly serialize those values when requested; never copy numeric UI reference IDs.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| AR_CUSTOMER_PROFILE_CLASS.CreditChecking | Y | Create, omitted value; primary EO source declaration SRC-CODE-CLASS-EO, SRC-CODE-CLASS-VO, SRC-CODE-MIGRATOR, SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML | No |  |
| AR_CUSTOMER_PROFILE_CLASS.CreditItemsFlag | N | Create, omitted value; primary EO source declaration SRC-CODE-CLASS-EO, SRC-CODE-CLASS-VO, SRC-CODE-MIGRATOR, SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML | No |  |
| AR_CUSTOMER_PROFILE_CLASS.DisputedTransactionsFlag | N | Create, omitted value; primary EO source declaration SRC-CODE-CLASS-EO, SRC-CODE-CLASS-VO, SRC-CODE-MIGRATOR, SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML | No |  |
| AR_CUSTOMER_PROFILE_CLASS.MatchByAutoupdateFlag | N | Create, omitted value; primary EO source declaration SRC-CODE-CLASS-EO, SRC-CODE-CLASS-VO, SRC-CODE-MIGRATOR, SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML | No |  |
| AR_CUSTOMER_PROFILE_CLASS.PrefContactMethod | PRINT | Create, omitted value; primary EO source declaration SRC-CODE-CLASS-EO, SRC-CODE-CLASS-VO, SRC-CODE-MIGRATOR, SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML | No |  |

## UI Initialization Evidence

| Entity | Field | Observed UI Rule | Import Handling | Source IDs |
|---|---|---|---|---|
| AR_CUSTOMER_PROFILE_CLASS | AutoRecInclDisputedFlag | Create UI default Y; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | CreditBalanceStatements | Create UI default Y; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | CreditChecking | Source default Y; owner EO. Serialize the reviewed value explicitly for create; do not assume blank CSV triggers framework defaults. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | CreditItemsFlag | Source default N; owner EO. Serialize the reviewed value explicitly for create; do not assume blank CSV triggers framework defaults. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | DiscountTerms | Create UI default Y; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | DisputedTransactionsFlag | Source default N; owner EO. Serialize the reviewed value explicitly for create; do not assume blank CSV triggers framework defaults. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | DunningLetters | Create UI default Y; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | InterestCharges | Create UI default N; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | MatchByAutoupdateFlag | Source default N; owner EO. Serialize the reviewed value explicitly for create; do not assume blank CSV triggers framework defaults. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | OverrideTerms | Create UI default N; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | PrefContactMethod | Source default PRINT; owner EO. Serialize the reviewed value explicitly for create; do not assume blank CSV triggers framework defaults. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | Statements | Create UI default Y; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | Status | Create UI default A; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |
| AR_CUSTOMER_PROFILE_CLASS | Tolerance | Create UI default 0; no import VO/EO default declaration. Do not silently default import; explicitly confirm/serialize intended value. | Require explicit confirmed value; no silent import default | SRC-CODE-CLASS-EO; SRC-CODE-CLASS-VO; SRC-CODE-MIGRATOR; SRC-CODE-CUSTOMERPROFILECLASSCREATEUIVO-XML |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARPC.DEFAULTS | step | 20 | apply_default | pass->ARPC.REFERENCES;fail->RETURN_ISSUES | ARPC.INPUT | stop | Selected task create or update; evaluate applicable rows only |
