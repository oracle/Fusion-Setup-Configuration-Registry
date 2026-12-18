# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
| --- | --- | --- |
| 1 | Classify the action | Select validation, export, preparation, create, update, or independent readback. |
| 2 | Check scope | An import package belongs to one exact task, target and enterprise and carries one issue type. |
| 3 | Resolve identity | Compare the proposed parent identity with the target baseline. Require absence for create and one exact match for update. |
| 4 | Hand off | Route the validated package to the existing Data Loader workflow and verify saved values independently. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Single create | Mandatory | | The parent name matches an existing target parent, including case or surrounding-space equivalents | Return `PJE_ISSUE_TYPE.NAME_CONFLICT` to keep the load create-only. | No |
| Bulk import | Mandatory | | A create request or proposed import package contains more than one issue type | Return `PJE_ISSUE_TYPE.BULK_NOT_SUPPORTED`. Say that creating multiple issue types in one import is not supported and ask which single type to process. | No |
| Intended display language | Mandatory | | The intended display translation is missing or its Name or Description disagrees with the parent | Require a display row that preserves the intended parent values. | No |
| Korean or other additional translation edit | Mandatory | | The request asks for a separate translation edit or an import ZIP carries an extra locale | Say that editing the requested translation is not supported. For a mixed request, continue only with a supported base operation using a display-language-only ZIP. | No |
| Import package scope | Mandatory | | Metadata identifies an offering, functional area, another task, or another target | Use a native Manage Issue Types task export. Do not relabel another package. | No |
| Proposed change to General | Mandatory | | The requested Name would identify or collide with the protected built-in type | Report `PJE_ISSUE_TYPE.PROTECTED_TYPE`. Obtain a distinct intended customer name when proposing a new type. | No |
| Existing issue type update | Mandatory | | The exact saved name is absent or ambiguous, or the package changes more than one field or an unsupported field | Use the exact unchanged Name. Change From Date, or change or clear Description or To Date. Preserve all omitted values. | No |
| Clear existing Description | Mandatory | | The business request does not explicitly request clearing | Preserve the saved Description unless the user requests a clear or supplies new text. Serialize a clear as an empty Description in the base and source-language rows. | No |
| Rename | Mandatory | | The operation would replace the name of an existing type | Report rename as unsupported. FSM uses the incoming name for matching, and the CSV has no original-name field or issue type ID. | No |
| Enable, disable, or delete | Mandatory | | The requested operation enables, disables, or deletes a type | Report it as unsupported by the native FSM CSV workflow. | No |
| Export | Mandatory | | The requested artifact or evidence is incomplete or belongs to another scope | Use Task Level Export in the requested template mode or authorized populated mode for the exact task. | No |
| Saved-state assertion | Mandatory | | Only local values, a header-only template, an accepted request or detail-row process counts are available | Retain the owning workflow's terminal result and verify each affected base row and supplied translation with an independent export. | No |

Report the actual outcome for the submitted issue type. If the object fails,
use independent readback to establish saved state.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PJE.IT.CHECK_OPERATION | decision | 10 | design_enforcement | supported->PJE.IT.CHECK_CONTEXT;held->PJE.IT.RETURN_ISSUES | none | stop | Select local validation, task export, single-type create or supported update, or independent readback. Only Data Loader can approve or initiate a live skill load. |
