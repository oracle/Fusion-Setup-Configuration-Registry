# Rule-upload entry and ZIP validation

Part of the [shared SRC skill](../../SKILL.md). Load this step only when selected
by that flow. Script paths beginning with `scripts/` are relative to the skill;
full `pillars/...` commands run from the repository root.
Follow [the review and confirmation contract](workbook-review.md) for user interaction.

**Inputs:** Prepared native ZIP or existing combined ZIP, target/workflow context, reviewed contract, complete-rule-set readiness evidence and selected route.

**Outputs / exit evidence:** Target-bound ZIP validation and a verified route; no upload mutation at this entry step.

This procedure belongs to `erp.financials.application-extensions.manage-workflow-rules-in-spreadsheet`, not a
separate task-level skill. Retain the selected profile's `fsmTaskCode` and `workflowName` from
[context selection](select-context.md) as the originating task and workflow.
The design does not establish a released end-to-end SRC REST contract. Every
live step remains conditional on its target-specific route, identity, privilege,
payload, artifact and confirmed deployment-scope checks.

## Accepted input modes and test exceptions

**Accept complete replacement rule sets only.** Show the
[entry notice](../../SKILL.md#full-replacement-tell-the-user-at-entry) before
accepting a prepared ZIP if it has not already been shown for this run. Applying
the upload replaces the selected workflow's existing rules; it never appends or
merges a delta. Require evidence that the artifact is the complete desired
configuration supplied by the user, including every rule to retain. Do not
retrieve existing rules or merge omissions into the artifact. Reject change-only rule files. If completeness is unknown, stop before upload
registration and resolve it; JSON/ZIP validity or a successful prior upload is
not sufficient. The test exceptions below do not waive this complete-rule
requirement or authorize loss of omitted rules.

For policy input, route through [Policy to SRC Workflow Rules](../../SKILL.md).
FSCR validates the rules JSON. The customer imports it into the selected
working template in Excel, saves it for independent readback and accepts the
reviewed copy. The customer then uses **Generate Rule File** in Excel.
Use [ZIP verification](workbook-to-zip.md) before starting deployment approval.
For `prepared-zip` input, begin directly with the ZIP validation below. Both
entries converge on the same immutable ZIP and existing upload/ESS flow.

For user-selected `placeholder-preview`, use the shared skill's
`package-placeholder` command. It combines the unchanged basic workbook and
validated JSON into a marked local preview ZIP and documents every upload stage.
Return its package and `upload-handoff-preview.json`; do not call live upload
stages. The ZIP validator rejects its preview marker. Manual Excel preparation can be
resumed later without blocking completion of this explicitly local preview.

Marked placeholder ZIPs remain local previews. The SRC deployment route
requires a complete ZIP eligible for ESS. Historical placeholder test evidence
is useful for reconciliation and does not select a live deployment route.

Keep readiness states separate: local JSON validity, manual import and saved-workbook readback,
complete-rule-set review and live execution readiness. A copied template is not a
populated workbook. Native macro execution requires the applicable authorization;
never bypass a rejected macro operation with indirect execution.
Record local outputs/runs and token usage in the selected project through
the declared project services; use synthetic fixtures only in this repository.

## Scope and execution readiness

Enter through the implementation router and select the project, originating task,
enrolled environment and workflow. Verify the complete replacement and exact ZIP,
evaluate the ordered task rules, and obtain approval for the exact deployment
preview together with explicit confirmation of the selected operator's required
access. The [SRC deployment contract](../src-upload-contract.md) owns the
combined service, WCC and ESS sequence. The SRC endpoint requires authenticated
user context and uses a delegated BOSS token for that caller.

Keep partial IDs and the checkpoint on failure. Reconcile a pending operation
before deciding on any further action. The production deployment route rejects
preview placeholder ZIPs.

## Native candidate handoff

Continue within this shared skill using [the upload execution procedure](../upload-execution.md)
with `local_rule_zip`, the reviewed template-member contract, semantic/readback
evidence and the immutable ZIP hash. Continue the selected, independently verified route through ZIP
validation, SRC service upload registration, WCC transfer and association, and ESS
submission/status verification. Reuse its clients, target/identity checks and
confirmed deployment scope. Never introduce a direct REST/UCM shortcut or reuse
approval from local macro execution for Fusion mutations.

Before replacement, confirm the complete user-supplied configuration and target.
Confirm the operator's role or configuration privileges and BOSS policies with
exact ZIP deployment approval. Verify the remaining technical prerequisites for upload, association
and ESS execution.
Runtime readback and policy-specific transaction testing are outside this delivery.

## Handoff command and evidence

The existing owning workflow must verify the target, complete supplied rule set and deployment confirmation. For the assisted policy path, its redacted
readiness evidence contains `environment`, `workflowCode`, `candidateSha256`,
`zipSha256` for the exact Excel ZIP, `workbookReview`, `workbookReviewSha256`,
`completeRuleSetReviewed: true`,
`businessReview: approved`, and `reviewedBy`.
These assertions require actual upstream evidence; the preparation script
cannot infer or self-approve them.

For a ZIP supplied without an assisted policy candidate, no SOP or FSCR import
history is required. Confirm the complete replacement for the named target,
binding `environment`, `workflowCode`, `zipSha256`, `completeRuleSetReviewed: true`,
`businessReview: approved` and `reviewedBy` in the readiness record. Then use:

```text
python3 -B pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py prepared-zip-handoff --zip <user-generated.zip> --profile <selected-profile.json> --readiness <confirmation.json> --environment <target> --reviewer <reviewer> --output-dir <fresh-handoff-dir> --project-root <project> --dry-run
```

After the local preview succeeds, omit `--dry-run` to persist/register the
handoff. This discovers the package member names without extraction or macros,
checks bounded ZIP/JSON structure and embedded workbook/workflow identity, and
emits the same `template-contract.json`, `zip-validation.json`,
`zip-verification.json` and `upload-handoff.json` used by the assisted path.
Template version fields are compared only for internal workbook/JSON consistency,
not negotiated against release catalogs. Both paths use the existing
`workflow_rule_upload.py` create/associate/submit stages and exact-plan controls.
Manual structural inspection is not assisted semantic round-trip verification;
ESS performs the downstream business-rule processing.

Preflight the supplied ZIP's path and size before hashing its bytes. Hash in
bounded chunks and reject files that grow beyond the limit during inspection.
The final inspected ZIP hash must still match the deployment confirmation.
Before attachment planning, compare the selected task, product-profile hash and
entry mode in upload-creation and ZIP-validation evidence; conflicting or
partially missing selection context requires reconciliation before side effects.

For the manual path, link the supplied ZIP and summarize its workflow and named
target in the complete-replacement confirmation. Do not request an assisted
workbook-review record. Transfer the recorded confirmation to each unchanged
stage plan as in the workbook-review procedure. Required target authorization
and upload/attachment/ESS prerequisites remain mandatory; downstream runtime
verification and transaction testing are outside this flow.

```text
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py upload-handoff --zip <project>/exports/<generated.zip> --candidate <prepared-dir>/<workflow-code>.json --profile <selected-workflow-directory> --template <original-template.xlsm> --readiness <target-readiness.json> --environment <selected-environment> --reviewer <reviewer> --output-dir <new-handoff-dir>
```

This revalidates the exact ZIP and writes `template-contract.json`,
`zip-validation.json`, `zip-verification.json` and `upload-handoff.json`.
Use the exact ZIP and its handoff evidence with the
[SRC deployment preview](../src-upload-contract.md), preserving the originating
FSM task. Approve that preview before live dispatch.
Do not reuse `LOCAL_PREPARATION` evidence for a real environment.

The assisted policy path verifies the saved workbook and Excel-generated ZIP
against the prepared rules. The standalone ZIP path uses submitted-package inspection. Both continue through
upload/association readback and end at the ESS outcome. Terminal ESS success
completes the flow; delayed jobs are reported as submitted and monitored.
Supplied acceptance fixtures use fictional recipients and have no target-bound
complete-rule-set review; passing local tests does not make them deployment-ready.

## Validate the uploaded ZIP

1. Confirm the registered `workflowCode`, current SRC
   template/version, selected product-task role/custom-role and configuration privileges, and Approval
   Routing Administration prerequisite. Use the ZIP generated by **Generate Rule
   File** in the spreadsheet, preserving its bytes and member names.
2. Inspect locally without executing workbook macros or extracting files.
   Require a readable, nonempty ZIP. Before decompression, set explicit member
   count, total expanded size, per-member size and compression-ratio limits.
   Reject encryption, duplicate names, symlinks, absolute paths and traversal.
   Enforce limits while reading; verify CRCs for all members.
3. Verify the XLSM and JSON members required by the selected template/consumer,
   valid JSON syntax, and matching workflow/version. Do not infer compatibility
   from extensions alone. Obtain SME review of conditions, approvers, data-set
   references and approval groups. ESS remains the business-rule validator.
4. Compute SHA-256 and actual byte size. Record redacted validation results and
   reviewer, bound to environment, workflow ID/code, template version and hash.
   Any byte change invalidates validation and subsequent approval plans.

Run local validation (no profile, login or network required):

```bash
python3 -B pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/workflow_rule_upload.py validate-zip --local-zip /absolute/path/rules.zip --template-contract /absolute/path/template.json --reviewer "Reviewer" --workflow-code <selected-workflow-code> --environment SYNTHETIC_ENV
```

The reviewed template contract identifies expected members explicitly:

```json
{"workflowCode":"<selected-workflow-code>","templateVersion":"<reviewed version>","reviewed":true,"xlsm_member":"<expected workbook.xlsm>","json_member":"<expected rules.json>"}
```

Build this contract for the selected ZIP, rather than copying a prior run's
workbook filename. A filename mismatch alone does not establish incompatibility.
After bounded inspection, compare JSON `workflowName`/`templateVersion` with
the workbook's template and workflow metadata, then record the observed member
names and technical review scope in a fresh contract. Do not mark business SME
review complete from structural review. See the recovery reference for the
metadata locations observed in this template family.

Current local limits are 100 MiB compressed/total expanded, 50 MiB per member,
100 members, and a 200:1 per-member expansion ratio. Validation reads all members
for CRC checking without extracting or executing them. It verifies expected
member presence, duplicate-key-free JSON and exact embedded `workflowName`/
`templateVersion` agreement with the reviewed contract. Native UTF-8/UTF-16
JSON is supported. Identity checks also apply to explicit placeholder exceptions.
It does not verify workbook semantics or business rules.
The output includes status, environment, workflowCode, SHA-256, size, reviewer
and templateVersion, plus `embeddedIdentityVerified: true`. Earlier syntax-only
validation evidence must be regenerated before creation, attachment or ESS;
no external operation is needed to revalidate. Business validation remains pending ESS. Persist only this
redacted evidence through the project workflow; never store the archive there.

## Continue

When ZIP, target, route and technical prerequisite checks pass, continue to
[upload registration](upload-registration.md). Use the
[bundled contract and target checks](../upload-execution.md#bundled-contract-and-target-checks)
to bind the supported route; never treat an example or test exception as general
execution support.
