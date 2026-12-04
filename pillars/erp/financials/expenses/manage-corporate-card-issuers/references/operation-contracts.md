> Current qualification update: see adapter-semantics.md and additional-source-review.md. Historical template/duplicate/status gaps below are superseded only where those reviews explicitly resolve them. Other source gaps remain visible.

# Issuer create and update review

Create is source-evidenced: CorporateCardProgramServiceAMImpl.importData creates missing OrganizationParty/profile/usage and Location/PartySite records. The supported operation is distinct from payload qualification. Template/alias isolation, resolver ambiguity and downstream validations still block execution.

Ordinary updates of an existing issuer and existing site are unsupported by the reviewed issuer import path. Existing branches reuse IDs and do not assign the requested party name, status or address. Post-create number corrections operate only on newly created IDs. Card-program readXML behavior belongs to separate entities and cannot justify issuer update support. Creating a missing site on an existing party is an additive create, not scalar update.

Source: SRC-CS-IMPORT, issuer section ending before EXM_CARD_PROGRAMS.xml. This conclusion is scoped to the reviewed maintenance source and FSM path; it is not a claim that all Oracle UI or other services lack update support.

The adapter must reject update intent and retain a blocked create build until the exact template and resolver contracts are qualified. No analysis-only redacted ZIP is an import candidate.

## Default payment method

Select the [REST payment-method workflow](payment-method-workflow.md) only when REST is authorized. The first planner supports Check assignment create, promotion of an existing nonprimary Check when no different primary exists, and no-op reconciliation for an already primary Check. It requires an existing issuer-address PAYABLES_DISB payee. Creating payees, replacing another primary, bank assignment and payment execution remain unqualified. An FSM-only request remains BLOCKED_FSM_CONTRACT; no payment field is added to the issuer CSV.
