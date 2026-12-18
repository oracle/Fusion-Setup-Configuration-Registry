# Manage Payment Instruments Defaulting Rules

## Evidence Boundary

Package/template metadata establishes names and shape. Implementation sources establish the stated mappings and checks; they do not establish deployed release equivalence or successful import. Unresolved values and behavior remain blocked. A source example supplies business values only when the user explicitly selects it; its references still require verification in the chosen target.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|

No automatic import default is enabled. Preserve explicit business values; ask for a missing mandatory business choice. Preserve unrequested exported values on update. A sourced EO/UI expression below is not permission to apply an unqualified import default.

## Observed Default Evidence

| Owning Field | Observed Expression | Import Boundary | Evidence |
|---|---|---|---|
| ORA_CE_PAYMENT_INSTRUMENT_INFORMATION.StartDate / ORA_CE_PAYMENT_INSTRUMENT_USE.StartDate | Current database date with time cleared | EO expression only; import omission/default timing unqualified. Require explicit business date. | SRC-PI-CODE-PAYMENTINSTRUMENTSEO; SRC-PI-CODE-PAYMENTINSTRUMENTSUSEEO |
| ORA_CE_PAYMENT_INSTRUMENT_INFORMATION.ApUseAllowedFlag | UI default Y | UI default is not a CSV default. Never serialize it implicitly. | SRC-PI-UI-VO |
| ORA_CE_PAYMENT_INSTRUMENT_USE.AssetSegments / ClearingSegments / BankLiabilitySegments | Child EO CCIDs derive corresponding parent CCIDs | Import timing and account mappings unqualified; do not assume CSV inheritance. | SRC-PI-CODE-PAYMENTINSTRUMENTSUSEEO |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PI.DEFAULTS | step | 40 | apply_default | checked->PI.DESIGN;missing->PI.ERROR | PI.DEPENDENCIES | stop | Leave values unchanged unless an exact import-applicable default has been independently established |

## Derived helpers are not business defaults

BankName/BankHomeCountry/BankNameT and LegalEntityName/LegalEntityNameT repeat one verified selection. Ledger, term and settlement-BU helpers carry the explicitly selected qualified context. Their serialization introduces no alternative bank, country, legal entity, ledger, term, BU, enterprise or date. Missing context requires clarification.

<!-- E2E-DISCOVERY:PI-JOINED-LEDGER-EXPORT-001 -->
## Export-derived references are not input defaults

No LedgerName input default is enabled. When omitted on create, keep the candidate field blank. A nonblank fresh-export LedgerName can be accepted only under its explicit field-scoped joined export-reference contract and exact verified context. Show that export expectation separately from requested input and defaults. Every other omitted non-audit create field must remain blank unless independently declared by a future reviewed contract; unexplained additions fail reconciliation. Source: SRC-PI-JOINED-LEDGER-EXPORT.
