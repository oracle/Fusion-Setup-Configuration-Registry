# Manage Source Document Types Design enforcement

Keep seeded mutations, rename, deletion, mapping writes and default revenue rule edits blocked pending release-specific qualification. Hold creates and updates without operation and field evidence. Use the task-bound Run Book and Data Loader for any qualified future write, with an immutable preview, execution approval and persisted-state reconciliation.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SDT.DESIGN | decision | 40 | design_enforcement | ready->SDT.END;blocked->RETURN_ISSUES | SDT.READY | stop | Before handoff |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_VRM_SOURCE_DOCUMENT_TYPE::Name, ORA_VRM_SOURCE_DOCUMENT_TYPE::DocumentTypeCode, ORA_VRM_SOURCE_DOCUMENT_TYPE::ActiveFlag, ORA_VRM_SOURCE_DOCUMENT_TYPE::DefaultSatisMeasureModel -->
<!-- fscr-update-fields: ORA_VRM_SOURCE_DOCUMENT_TYPE::ActiveFlag -->
