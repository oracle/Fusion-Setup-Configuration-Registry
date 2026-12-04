# Evidence and qualification boundaries

Owner/reviewer: ERP financials pillar team. Static implementation and human semantic review are separate gates. This file records source-backed interpretations; it does not assert that a live mapping import has passed.

## Reviewed source closure

| Source IDs | Reviewed fact | Scope limit |
|---|---|---|
| SRC-CATALOG-HIERARCHY, SRC-CATALOG-TASKS | Exact task identity and CSV support in the selected maintenance checkout | Catalog flags are not import qualification |
| SRC-FSM-PACKAGE | Ten CSV entities, exact node paths, headers and types from same-task current-data/template exports | Observed release 11.13.27.04.0 is environment provenance, not a 26.10 release claim |
| SRC-CODESEARCH-CANDIDATE-1 | CardExpenseTypeMapVO binds Name to ExpenseTypeId and Name1 to AutoItemizeDfltExpType | Display aliases need contextual import resolution |
| SRC-CODESEARCH-CANDIDATE-3, SRC-CS-SERVICE-AM | ExpenseTemplateService importer resolves names within template; separate readXML/commit phases | No atomic rollback promise; no-match messages alone do not prove final process failure |
| SRC-CS-MAP-EO, SRC-CS-MAP-EOIMPL | Template/card-code composite key; Y/N flag; enabled EXM_CARD_EXPENSE_TYPE code; mapped type belongs to template | No inferred default for omitted create flag |
| SRC-CS-TEMPLATE-VO-RESTORED, SRC-CS-TEMPLATE-EO, SRC-CS-BU-VO, SRC-CS-BU-EO | Template key OrgId/Name; BU key Name/EnterpriseId supplied by importer | Local contextual matching rejects ambiguous names |
| SRC-CS-TYPE-VO, SRC-CS-TYPE-EO | Expense-type alternate key ExpenseTemplateId/Name | No cross-template alias fallback |
| SRC-CS-ITEMIZE-ASSOCIATION, SRC-CS-LOOKUP-VO | Differing default must be an itemization child; mapping lookup filters type and enabled flag | No inferred active-date filter |
| SRC-CS-SETUP-BUSINESS-OBJECT-SEED | Task entity and service metadata, mapping node and keys | Key UpdateEnabledFlag is not a blanket prohibition on business-field updates |

Twenty-eight source captures and hashes, the dependency-key review, and the original source register are retained in the project's builder evidence. Internal source URLs and environment data are not runtime dependencies. The similarly named CorporateCardExpenseTypeMapping BOSS object maps EXM_MAP_CODES and must not replace this task's EXM_CARD_EXP_TYPE_MAPS model.

## Deliberate operation boundaries

Create/update allowlists are independent and entity-qualified in the adapter. Only the mapping entity is directly writable. Dependency entities remain preservation targets, not implicit authoring targets. The adapter produces requested mapping rows plus deduplicated existing template ancestor rows required by the FSM CSV-to-XML hierarchy. ExpenseTemplateServiceAMImpl resolves mapping references against existing expense types; no expense-type or policy rows are added. Exact task import diagnostics corroborate that omitting the template ancestor skips the child mapping. Preserve ancestor business values and blank audits; reject absent, ambiguous, missing, extra or changed ancestors. Acceptance and persistence require the governed live campaign. Do not label offline simulation as a successful Fusion import.

Changed Name1 with effective flag other than Y remains unqualified because the importer resolves that alias only for Y. Physical delete is unqualified and not exposed. A complete target-bound export and independently captured enabled-code lookup are required before candidate preparation. Local checks reject missing or ambiguous contextual references instead of assuming generic helper behavior.

## Documentation and release applicability

The exact [26D Expense Types topic](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/expense-types.html) was rechecked on 2026-11-19. The next-release 27A exact topic was inaccessible; 26D is the latest verified topic used. It supports the default-itemization requirement and configurable card expense types. [Mapping Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiex/mapping-rules.html) distinguishes feed mapping from this template-specific mapping. Neither document establishes CSV lifecycle behavior.

The local repository base is erp-pillar-maintenance-26.10. Exact package identity, metadata, headers and types are verified separately from the environment's observed release. A successful source/schema check does not qualify a different Fusion release. Target-specific live success, guardrail evidence and preservation reconciliation must be recorded in the active project; prior qualification does not replace these checks.
