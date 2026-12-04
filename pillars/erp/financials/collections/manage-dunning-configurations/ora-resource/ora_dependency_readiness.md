# Dunning dependency readiness

Execution-blocked static task guidance. Field, dependency and execution holds remain. Compiler completeness does not qualify candidate preparation or import.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact task and environment evidence | Establish task/catalog/template identity and retain user-designated release separately from observed build until mapped. |
| 2 | Reference and operation evidence | Establish portable identity, prerequisite contracts and aggregate-preservation behavior. |
| 3 | Candidate readiness | Only a future qualified implementation may proceed through normal Run Book/Data Loader design and approval gates. |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| DUN.SET | Reference-data set | Yes | Plan and selected details | Blocked | Source caller SetIdSetCodeKey(SetCode); target evidence through an approved Reference Data Sets export and exact row scope. No public lookup is qualified by this row | resolve_dunning_reference_set | Set context is required by the import hook | Verify header and selected detail SetCode independently; do not infer BU access, same-name-per-set plan uniqueness or eligibility from set existence | Required evidence: exact SetCode, environment and selected header/detail association; record resolved SetId only from the trusted owning path, never a guessed business input |
| DUN.AGING | Aging bucket and line | Conditional | Aged route | Blocked | Source caller AltKey(BucketName,SetId), then AltKey(BucketSequenceNum,AgingBucketId); approved Aging Methods export for current structural evidence | resolve_dunning_aging_context | Aged prerequisites and portable context must be established | Match the parent bucket in its set and each detail bucket/line in its own supplied set. Existence alone does not establish active/effective eligibility; no implicit bucket/line creation | Required evidence: parent SetCode/BucketName and each detail SetCode/BucketName/BucketSequenceNum; preserve scope and verify the owning bucket/line relationship |
| DUN.METHOD | Methodology choice | Yes | Selected plan | Blocked | Source IEX_AGED_STAGED lookup binding and A/S seed labels; current Collections Lookups export plus applicable selected-value evidence | verify_dunning_methodology | Source selection binding alone does not qualify target values | Retain aged and staged authoring scope; verify the selected target code and active-date/enabled context without claiming the importer rejects every other string | Required evidence: exact AgedStagedFlag, lookup type IEX_AGED_STAGED, LookupCode, selected label, EnabledFlag and effective dates where exposed |
| DUN.TEMPLATE | Correspondence asset | Yes | Selected detail | Blocked | Reviewed BIP report/template provider and current exact-row Dunning export; additional approved target report/layout evidence for the selected template and independent numeric identity | verify_dunning_template_asset | Letter asset and numeric transport identity are incomplete | Apply the Template Identity Contract; do not generate letters or deliver correspondence as a lookup probe. An existing exported pair does not establish a new template mapping or safe ID omission | Required evidence: report path, exact TemplateName, verified XdoTemplateId pair for the selected row/intent or separately qualified omission; layout/locale applicability when required by the actual asset |
| DUN.LANGUAGE | Translation context | Conditional | Translations selected | Blocked | Same-task translation export, reviewed target/original column meanings and native language-LOV reference evidence; import defaults, omission, clearing and preservation are separate | verify_dunning_translation_language | No default locale or translation clearing behavior is proven | Apply the exact LanguageCode preflight in reference lookups to both fields independently. Do not substitute a tag, browser locale or default SourceLang; retain the write-contract hold at DUN.DESIGN | Required evidence: parent Name link, exact Language and SourceLang, corresponding installed/active target language and evidence of its FSM mapping |
| DUN.SWITCHES | Choice switches | Conditional | Bound choice fields selected | Blocked | Source IEX_YES_NO bindings for EnabledFlag/CallbackFlag and page-definition Y/N lists for IncludeCurrent/IncludeDisputed/IncludeCreditMemo; target lookup values through approved evidence | verify_dunning_switch_values | Source code bindings and importer enforcement differ | Validate each field against its actual binding. Do not assign Boolean semantics to IncludeTrxCopy or infer import validation/defaults from a UI list | Required evidence: exact field, supplied package code and bound lookup/list; for IEX_YES_NO include target enabled/effective context; keep IncludeTrxCopy separately unqualified |

## Evidence Collection and Qualification Boundary

The six rows specify evidence sources and required evidence fields, not observed
target values. Their candidate-readiness status remains Blocked. Resolving these
authoring placeholders does not qualify a resolver or an import operation.
Evidence collection may use the separately selected and approved shared
read/export workflow. It must not bypass the business-workflow stop or create,
enable, repair or replace a prerequisite.

For each request, bind the selected values and verification to the exact
environment, task, operation, parent/detail scope, source artifact and time.
Before resuming candidate preparation, refresh affected checks and independently
satisfy DUN.REFERENCES and DUN.DESIGN. No previous export or user approval is
automatically rebound to another environment, record or mutation.

| Evidence result | Required action |
|---|---|
| Exact, unambiguous current match | Record the matched scope and source; retain any eligibility/import-contract gaps. Existence alone is not a satisfied dependency |
| Confirmed missing prerequisite | Retain the original request and exact missing values. Identify an available owning workflow or manual user action; obtain separate creation authorization, verify completion and rerun fresh checks before continuation |
| Ambiguous matches or inconsistent parent/detail context | Stop affected preparation and request exact disambiguation; never choose the first row or an unrelated internal ID |
| Missing workflow, unsupported read route or inaccessible evidence | Record unavailable verification and the owner/next action; no direct-REST, browser-write or setup-creation fallback |
| Stale, mismatched-environment or failed export evidence | Reject it for current qualification and obtain a separately approved fresh read/export when required |
| Uncertain external execution | Preserve the original process identity/outcome gap and stop automatic replay; a new source snapshot alone does not prove that no executable work remains |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Blocked | Material identity/reference evidence unresolved | No |
| Evidence unresolved | Source or target-value contract incomplete; no invalid-value conclusion | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.DEPENDENCIES | step | 20 | resolve_dependency | ready->DUN.REFERENCES;blocked->DUN.RETURN_ISSUES | DUN.INPUT | stop | Selected Dunning task |

## Evidence

| Source ID | Location / revision | Supported claim |
|---|---|---|
| DUN-SRC-AMIMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |
| DUN-SRC-SETUPBUSINESSOBJECTSD | fusionapps/fin/fun/db/data/FinFunShared/SetupBusinessObjectSD.xml (logical view read; 261119.0600.S) | Dunning-only registration entries reviewed: task-to-BO links, service/XML paths, sequence and attribute flags. Not a complete supported-operation or field-mutability contract. |
| DUN-SRC-SETUPTASKBUSINESSOBJECTSD | fusionapps/fin/fun/db/data/FinFunShared/SetupTaskBusinessObjectSD.xml (logical view read; 261119.0600.S) | Dunning-only registration entries reviewed: task-to-BO links, service/XML paths, sequence and attribute flags. Not a complete supported-operation or field-mutability contract. |
| DUN-DOC-POSTINSTALL | https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/post-installation-for-dunning-configuration.html | BIP email/print/fax server configuration is a separate dependency for distributing letters. Does not prove FSM fields, import operations, or delivery outcomes. |

Source code evidence is scoped to FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, label 261119.0600.S where stated. Deployed-source and target-release parity remain unverified. A source link is a navigation pointer, not proof of a fresh search.
