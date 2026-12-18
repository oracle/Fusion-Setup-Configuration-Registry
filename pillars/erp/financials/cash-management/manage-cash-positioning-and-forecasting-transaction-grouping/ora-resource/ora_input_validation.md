# Transaction grouping input validation

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_CE_CP_TRANSACTION_GROUPING::InterfaceColumn, ORA_CE_CP_TRANSACTION_GROUPING::Name, ORA_CE_CP_TRANSACTION_GROUPING::Description, ORA_CE_CP_DIMENSION_SOURCE::ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn, ORA_CE_CP_DIMENSION_SOURCE::Source, ORA_CE_CP_DIMENSION_SOURCE::SourceSystemType, ORA_CE_CP_DIMENSION_SOURCE::SourceTable, ORA_CE_CP_DIMENSION_SOURCE::SourceColumn, ORA_CE_CP_DIMENSION_SOURCE::SourceDefaultValue -->
<!-- fscr-update-fields: ORA_CE_CP_TRANSACTION_GROUPING::Name, ORA_CE_CP_TRANSACTION_GROUPING::Description, ORA_CE_CP_DIMENSION_SOURCE::SourceDefaultValue -->

Run Book owns input collection; Data Loader owns package assembly, preview, approvals and import. Full source headers are read from the exact task template. Import headers are derived in template order by omitting only the descriptor-declared, source-proven service-owned audit fields. Never shorten a source/template/verification export or omit a business/key field.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and scope | Exact FSM ObjectShortName, selected environment and release | Stop | Use selected task export metadata; no BU, ledger or set key exists in these import entities | All requests |  |
| Grouping identity | ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn | Stop | For update resolve existing slot; for create derive from fresh complete baseline using source allocator; never accept arbitrary reassignment | Grouping or source requests | find_grouping_by_interface_column |
| Grouping name | ORA_CE_CP_TRANSACTION_GROUPING.Name | Stop | Ask for a nonblank grouping name | Grouping create |  |
| Source identity | ORA_CE_CP_DIMENSION_SOURCE.ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn, Source, SourceSystemType, SourceTable, SourceColumn | Stop | Require the full source tuple and exact parent; no surrogate IDs | Source create or update |  |
| Source default | ORA_CE_CP_DIMENSION_SOURCE.SourceDefaultValue | Stop | Use supplied value or disclosed explicit create proposal from defaulting rules; do not reset an omitted update | Source create |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn | create=supported; update=unsupported. Immutable serialized portable slot; allocator rules are in design enforcement. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.Name | create=supported; update=supported. Import VO/EO exposes this non-key business field without an update restriction; target by preserved InterfaceColumn. Controlled forward/reverse qualification remains pending. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.Description | create=supported; update=supported. Import VO/EO exposes this non-key business field without an update restriction; target by preserved InterfaceColumn. Controlled forward/reverse qualification remains pending. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.CreatedBy | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.CreationDate | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.LastUpdatedBy | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.LastUpdateDate | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_TRANSACTION_GROUPING.LastUpdateLogin | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.ORA_CE_CP_TRANSACTION_GROUPING.InterfaceColumn | create=supported; update=unsupported. Derived exact parent reference; immutable as part of child identity. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.Source | create=supported; update=unsupported. Part of the source-row alternate identity. A changed mapping is a separately reviewed source-row create, not an in-place key update; no implicit removal. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.SourceSystemType | create=supported; update=unsupported. Part of the source-row alternate identity. A changed mapping is a separately reviewed source-row create, not an in-place key update; no implicit removal. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.SourceTable | create=supported; update=unsupported. Part of the source-row alternate identity. A changed mapping is a separately reviewed source-row create, not an in-place key update; no implicit removal. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.SourceColumn | create=supported; update=unsupported. Part of the source-row alternate identity. A changed mapping is a separately reviewed source-row create, not an in-place key update; no implicit removal. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.LastUpdateDate | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.CreatedBy | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.CreationDate | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.LastUpdatedBy | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.LastUpdateLogin | create=unsupported; update=unsupported. HistoryColumn: reject as business input; retain full source evidence and omit this column from import under the source-backed audit projection. Fusion owns audit history. | Applicable entity create/update |  |
| ORA_CE_CP_DIMENSION_SOURCE.SourceDefaultValue | create=supported; update=supported. SourceDefaultValue is an exposed non-key import field; select the exact existing full source tuple and preserve all other values. | Applicable entity create/update |  |
| CSV shape | Reject short/extra fields, duplicate headers/keys, header order drift, unsafe archive members and mismatched task/environment/release. Preserve explicit trailing blanks. | All packages |  |
| Service precision and UI differences | Import Name80/Description360/InterfaceColumn100 versus UI32/128/32; child SourceDefaultValue import80 versus UI360. Source fields precision30. Byte/character unit remains unproven: no invented length unit, truncation or UI-to-import limit transfer. | String inputs |  |
| Import precision safety | Reject a value whose character count already exceeds the reviewed import precision; it cannot fit either byte/character interpretation. A UTF-8 package value crossing the precision while its character count fits retains an unresolved database-unit blocker, not an invented maxLength unit. | Requested business fields and keys |  |
| Required source default | SourceDefaultValue cannot be explicitly cleared to empty: the import entity requires a value. Omitted update preserves the current value. | Source create or update |  |
| Unknown inputs | Reject audit changes, surrogate IDs, unknown fields and unsupported operations. A lifecycle timestamp is not an end date. | All requests |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TG.INPUT | step | 20 | validate_input | pass->TG.REFERENCES;fail->TG.ISSUES | TG.DEFAULT | stop | create or update |

## Evidence

- SRC-FRESH-TEMPLATE: Reviewed task-specific SRC-FRESH-TEMPLATE; source register retained in the authoring review.
- SRC-CS-PEO: CeCpCubeDimensionsEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-CEO: CeCpDimensionSourcesEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-IMPORT: CubeExtensibilitySetupServiceAMImpl.java; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-UIPEO: CashPositionCubeDimensionEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-UICEO: CashPositionDimensionSourceEO.xml; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.
- SRC-CS-TABLE-P: ce_cp_cube_dimensions.table; reviewed implementation source, exact revision and link retained in developer evidence. This is not a runtime API.

Audit transport evidence: SRC-CS-CSV-NULL (CSVXmlTransform 611–623; ModelUtil 313–315) and SRC-CS-CSV-PROJECTION (CSVXmlTransform 392–440, 890–979). These FSCORE source snapshots are not a verified exact deployment revision; this projection is offline-qualified and its live efficacy remains unproven.
