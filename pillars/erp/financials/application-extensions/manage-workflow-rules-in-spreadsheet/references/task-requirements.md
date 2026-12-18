# Task requirements and execution ownership

## Present requirements when the task is chosen

For the user-facing security portion, the
[selection display checkpoint](steps/select-context.md#requirements-at-selection)
is authoritative. Display only the requirements contained in
[the security file](manage-workflow-rules-security.md), directly in chat and in
full. Do not expand that list with access requirements from this table or other
references. The table continues to describe execution ownership; listing it or
returning it from `select-workflow` does not itself satisfy the security display.

Immediately after selecting the exact task/workflow, present the applicable
requirements below in one checklist, before collecting the policy or preparing
artifacts. Include the full-replacement notice. Show known values, missing user
inputs, execution-owned checks, and known capability gaps; a requirement listed
here is not evidence that it passed. In the customer security checklist, show
the seeded role or custom-role privileges and required BOSS policies. Ask for
confirmation in the exact ZIP deployment approval. Obtain confirmation
without checking assignments or asking for proof. Keep service details in
the execution checks. Load the selected product enablement and
security references to expand product-specific requirements in that same list.
Reuse supplied information. On resume, show only changed requirements or newly
observed blockers, with a reference to the original checklist.

`select-workflow` returns this document as `taskRequirements.content`, with
`assessmentStatus: not_assessed`. It is local requirement discovery, not a live
readiness assessment, privilege check, or execution authorization.

| Requirement | What is required | Execution owner and timing |
| --- | --- | --- |
| Complete configuration | Complete desired rules and dependencies, including every rule to retain; uploads replace the whole selected workflow and do not merge omitted rules | Consumer supplies policy or prepared ZIP; skill establishes completeness at intake |
| Product and scope | One supported workflow/profile, originating task, supported attributes/actions, exact conditions, currency/sign/boundaries, sequence, recipients, hierarchy and exception semantics | Skill resolves and checks policy/template bindings; ask consumer only about material business ambiguity |
| Project and task plan | Initialized project, catalog-backed ordered task mapping, canonical plan, persisted runs/artifact index and token log; active Oracle Run Book before Fusion submission | Routed project/core skills own preparation and binding; list the run-or-skip prevalidation choice at entry and honor the recorded choice |
| Target and authentication | Exact environment and HTTPS origin, enrolled trust, user-context OAuth for ERP Data Insights, and standard OAuth for WCC and ESS. The SRC service delegates BOSS access to the authenticated caller. | Use the selected enrolled environment and announce its name and origin. Resolve missing or conflicting configuration. Authenticate through core after workbook acceptance. |
| Application access | Selected product-task seeded role name/code or an approved custom role with every associated configuration privilege name/code from `securityRequirements`, with applicable data/configuration scope | Present the role options and obtain confirmation with exact ZIP deployment approval |
| Workflow availability | Approval Routing Administration enabled; selected workflow provisioned | Resolve workflow identity and supported feature/configuration checks within the selected execution route |
| BOSS access | In oraErpCoreWorkflows, AllRowsAllFields grants: read ErpWorkflow, ErpWorkflowRuleUpload, Document, ErpWorkflowRuleUploadAttachment; create ErpWorkflowRuleUpload, Document, ErpWorkflowRuleUploadAttachment; update ErpWorkflowRuleUpload and Document | Present the BOSS groups and security views and obtain confirmation with exact ZIP deployment approval |
| ESS processing | CreateWorkflowRules under oracle.apps.ess.financials.commonModules.workflow.setup, bundled FscmEss/FUN Scheduler binding and ordered upload-ID/workflow-ID/comments parameters | Compare the exact plan with the bundled contract and retain Scheduler response and outcome evidence |
| Policy dependencies | Exact active users/groups and business-unit mappings as required by the actual policy; effective hierarchy start, depth/boundary, self-approval, missing-recipient and rejection/pending/FYI behavior | Skill resolves through owning supported workflows and records unverified runtime dependencies; no fixture identities or invented defaults |
| Excel preparation | Installed supported desktop Excel, maintained immutable seed copied into project exports, permitted macros, isolated workbook session, any OS/Excel-required file access | Open the staged copy directly on cold launch; ask save/close only for actual unrelated workbooks. Explain accepted assisted consent/success prompts once; skill imports once, saves and verifies without an extra readiness question |
| Deployment contracts | Bundled public BOSS resources/payloads and ESS binding; workflow identity, upload relationship/readback, requestIdentifier, strong ETag, FUN_WF_ZIP association and trusted WCC transfer with unchanged signed parameters | Skill checks exact plans against its maintained contract and performs normal target lookups/response/readback checks at the owning stages; no external checkout, separate deployment attestation or user contract verification; security requirements are declared without an access-evidence gate |
| Artifact integrity | Verified complete candidate and saved workbook, accepted workbook/display hashes, isolated export paths, bounded native workbook/JSON ZIP and immutable hash, attachment download/hash verification | Skill owns validation and evidence; generate ZIP only after upfront target-specific authorization, final spreadsheet acceptance and technical prerequisites |
| Consumer decisions | Explicit upfront target-specific authorization to replace the complete workflow after spreadsheet acceptance; final verified spreadsheet acceptance | Record deployment intent once at intake; accepting the exact spreadsheet is the final checkpoint, with no second deployment prompt for unchanged scope |
| Completion and recovery | Correlated upload/attachment/job evidence, same-request bounded polling, terminal ESS result, safe logs and partial-state persistence | Skill monitors and reports within the session; no new submission after uncertainty and no added BPM/transaction test completion gate |

Oracle's current [26D spreadsheet guidance](https://docs.oracle.com/en/cloud/saas/financials/26d/fafcf/manage-workflow-rules-using-a-spreadsheet.html)
documents the Financial Application Administrator role for the common Financials task, Approval Routing
Administration prerequisite and spreadsheet workflow. BOSS, WCC, evidence and
session requirements above are FSCR implementation contracts. Verify their
resource, payload and artifact contracts against the selected deployment;
role/privilege and BOSS access are declared requirements, not verified assignments. Documentation release and actual target release remain separate.

## Keep checks in the execution session

The selected SRC skill owns coordinating technical checks and declaring security requirements through
its declared core/product adapters, retaining sanitized results and continuing
independent permitted steps. Spreadsheet policy review is the normal consumer
validation checkpoint. Upfront deployment authorization remains required by the routed
workflow; final spreadsheet acceptance binds the reviewed rules to it. Credentials, material policy
ambiguity, platform consent and confirmed missing grants can require specific
consumer/administrator action when the skill cannot resolve them.

Inspect local adapter availability when selecting the task and disclose known
gaps in the initial checklist. Do not defer discovery of a known missing adapter
until after spreadsheet review. Each selected template's `nativeImportInterface`
reports its local macro-signature compatibility before policy authoring. Disclose
an unsupported file-dialog interface or unresolved declaration then; a compatible
signature still requires policy-specific assessment and actual execution checks.
Live target checks still wait for policy
acceptance; listing requirements or inspecting local capability does not authorize
login, exploratory calls or writes. Local-only preparation may continue with an
explicitly disclosed deployment limitation.

Do not check role membership or BOSS policy assignments or request access
evidence. Include explicit confirmation of required access in the same prompt
as approval for the exact ZIP deployment.
Wait for the customer’s confirmation before dispatch. If a downstream error occurs,
preserve its diagnostics and partial progress and present the security requirements
as possible checks for the user and their security administrator. Missing access
is a possible cause, not an automatic diagnosis. Do not switch identities or
retry writes automatically.
Reuse valid evidence for the remaining technical checks. Bundled contracts are
sufficient to plan the supported operations; a separate contract-verification
adapter or backend source checkout is not a prerequisite. Never ask the consumer
to verify or resupply configured API/attachment/ESS contracts. If an actual
required execution route or adapter is missing, retain REVIEW NEEDED as a framework limitation,
identify the missing adapter/contract and accountable FSCR owner, and report one
concrete recovery action. Never mark the check passed, waive it implicitly,
probe writes, switch identities, or invent a live route. Provisioning/granting
missing access is separate administrator remediation; this skill does not grant
roles. Do not repeatedly seek permission for the same unresolved blocker.

## Review of existing handoffs

| Existing checkpoint | Result of review |
| --- | --- |
| Policy interpretation, JSON output, native import/save/readback and ZIP integrity | Technical checks owned by this skill in the same session; consumer does not create JSON, run macros or certify the checks |
| Seeded role or custom-role privileges and BOSS policies | Present the requirements and confirm them with exact ZIP deployment approval |
| Environment and deployed API/attachment/ESS contracts | Technical checks coordinated by this skill; support handoff only for a specific unresolved non-access capability |
| Spreadsheet content acceptance | Required consumer business review; retain the verified workbook and actual response |
| Upfront target-specific authorization and final spreadsheet acceptance | Authorize complete replacement at intake; accept the exact spreadsheet as the final checkpoint; no additional deployment prompt for unchanged scope |
| Save and close other spreadsheets | Ask only when an actual unrelated workbook blocks isolation; never create Book1 as a probe or close consumer files automatically |
| Excel file/macro consent, credentials or actual authorization denial | Exceptional platform/security inputs or remediation; report the exact issue when encountered, not a routine extra review round |
| Manual template preparation | Consumer work only when the consumer explicitly chooses that option; assisted preparation keeps it inside the skill |
| Denied-caller/security-negative tests | Adapter/security integration qualification, not a demand to switch accounts or run another caller during a consumer execution |
| Transaction tests, BPM readback or activation checks after ESS | Outside this task's completion scope; terminal ESS outcome completes the declared flow |

See [security requirements](manage-workflow-rules-security.md),
[deployment checks](upload-execution.md), and
[review and authorization](steps/workbook-review.md) for their owning contracts.
