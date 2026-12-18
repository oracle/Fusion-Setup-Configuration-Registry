# SRC reference lookups

Sources: [workflow selection](../scripts/workflow_selection.py), [template selection](../references/steps/select-context.md), [upload adapter](../scripts/workflow_rule_upload.py), and [submission procedure](../references/steps/ess-submission.md). The named repository files are the authority for local profile/template selection only. They do not establish tenant permissions or deployed API support.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_workflow_profile | Selecting or resuming a workflow | references/workflow-directory.json and its registered product profile; requested workflow/task identity | Require one entry matching workflow and profile fsmTaskCode; non-owner task must be registered in allowedOriginatingTaskCodes | profile path/hash, workflowName, fsmTaskCode, product reference root | Stop and clarify or onboard the workflow; never default to the only product |
| resolve_basic_template | Template omitted during assisted preparation | Selected profile seededTemplates and basicTemplate; bundled workbook metadata | Require one declared Basic Template with matching workflowName | template path/hash and template-selection evidence | Stop; do not substitute another workflow's seed |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_policy_business_references | Consumer explicitly requests target business-value resolution before JSON preparation; registered Labor Schedule Cost Distribution Derivation only | Exact organization and expenditure type names, effective date, selected project and expected environment/origin | scripts/reference_lookup.py delegates GET /hcmRestApi/resources/11.13.18.05/organizations and GET /fscmRestApi/resources/11.13.18.05/expenditureTypesLOV through core REST/auth; see references/steps/reference-resolution.md | Name, OrganizationId, ClassificationCode, EffectiveStartDate, EffectiveEndDate; ExpenditureTypeName, ExpenditureTypeId, ExpenditureTypeStartDate, ExpenditureTypeEndDate; complete pagination | Exact names, fixed PA_EXPENDITURE_ORG, effective dates and one distinct positive ID; all pages complete | Target-bound ID strings and safe page receipts; not deployment approval | Stop affected reference; retain partial evidence; do not create fixtures or guess IDs |
| resolve_workflow_identity | After exact ZIP deployment approval | Approved workflow code and expected ID | The SRC service resolves and registers during prepare-upload | Returned workflowId | Require the returned ID to match the approved identity | Verified workflow and partial IDs | Stop and reconcile the created IDs if the returned workflow differs |
| verify_upload_job_binding | After WCC accepted the ZIP and before ESS | Upload ID, Document ID, WCC content identifiers | SRC complete-upload validates the unsubmitted upload and attachment | Workflow, upload and Document IDs, attachment ID, signed download parameters and strong ETag | Require matching identities and verify the WCC bytes before submitting | Verified attachment and ETag | Stop on mismatch, missing version or conflicting request |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Local preparation or pending workbook review | Evaluate local rows only, except the explicitly requested registered resolve_policy_business_references route; that route may perform only its declared GETs |
| Live lookup not selected by the active route | Skip that row; its presence is not permission to browse or call REST |
| Contract already bundled in this skill | Compare the stage plan internally, then let the declared adapter perform its normal target checks; do not require another local project, separate verifier or user attestation |
| Deployment-specific resource missing | Stop with catalog_or_metadata_mismatch and obtain verified target binding through the task route |
| Sensitive response material | Keep credentials, signed parameters, raw payloads and concurrency versions out of generic rule records; record sanitized outcome and evidence references |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRC.LOOKUPS | step | 20 | reference_lookup | matched->SRC.DEFAULTS;unresolved->SRC.ERROR | SRC.INPUT | stop | Run only lookup rows applicable to the current authorized task stage |
