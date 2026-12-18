# Input Validation

Apply the parent input contract, using the local Employee Communications template. Every packaged profile must have BnftCagrPrtnCd ORA_EMP_COMMUNICATION. The agent checks this before preview, import and monitoring; automated evaluation is not yet migrated. New profile workbooks require Profile Type Participant (PRTP) and Assignment to Use Specific assignment (APS), accepting labels/codes case-insensitively and rejecting conflicting continuation rows. New ZIP previews and imports require ProfileType PRTP and AsmtToUseCd APS before any session or write. Historical monitoring retains usage-only package checks; evaluation remains unavailable in the initial Markdown route. Never silently replace user values; regenerate and review older ANE packages before any new import. Support every criterion in the parent CRITERION_SPECS and its maintained value/reference rules. Parse populated Postal Code Ranges, Service Areas, and the six derived-factor tabs with the parent converters. Require package-local criterion references and service-area/combined-factor dependencies to resolve within included tabs. Explicit tab exclusion must not leave dangling references. Unknown criteria and unknown populated tabs block; supporting-only workbooks remain unsupported. Task context and previews must identify ORA_IRC_EMP_CAMP_ELIGIBILITY_PROFILE, never the Benefits task code.

Parent contract: [Input Validation](../../../../benefits-configuration/benefits-eligibility/eligibility-profiles/ora-resource/ora_input_validation.md). Load it for this node; the child overrides above take precedence.

Plain-language intake follows references/prompt-profile-workflow.md. Require an
explicit name and criterion list; fix PRTP/ORA_EMP_COMMUNICATION/APS and reject
conflicts. Default Active status, blank description, N exclusions and positive
10-step sequences only for prompt intake, showing them in the preview. Capture
interpreted JSON in memory and validate through the same profile parser. Prompt
intake cannot select supporting tabs or create supporting objects. Workbook
inputs keep their existing supplied-value requirements without prompt defaults.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| COMM_ELIG.INPUT | step | 1 | validate_input | valid->COMM_ELIG.DEPENDENCIES;invalid->COMM_ELIG.FAILED | none | stop | Before workbook preparation or package preview. |
