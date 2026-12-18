# Policy-specific operation capabilities

Use this contract after authoring the complete native SRC document, before deciding which dependent operations to offer. Discovery and policy interpretation do not prove native coverage.

```bash
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py assess-capabilities --profile <registered-workflow-directory> --draft <authored-rules.json>
```

The command prints JSON and creates no files. It reads local maintained templates and product references; it does not open Excel, authenticate or call Fusion. Optional `--template` pins an intentional override and `--task-code` retains a registered originating task. Exit 1 denotes invalid authoring input; unsupported dependent operations remain inspectable in an exit-0 report.

For a derived matrix across explicitly supplied documents, use:

```bash
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py capability-report --draft <first-workflow.json> <second-workflow.json> --format markdown
```

The default format is JSON with source/contract hashes, requested features and diagnostics. Each document must identify a distinct registered workflow. The command selects that workflow's maintained Basic Template; use individual assessments for intentional template overrides or originating-task context. Reports summarize only the supplied documents and retain `nativeQualification: not_assessed` and `targetQualification: not_assessed`. Persist requested reports through the active project's normal artifact workflow; the command only prints.

## Correlate recorded native qualification

Use the separate read-only report for existing native import plans and optional package results:

```bash
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py qualification-report --project-root <project> --plan-dir <first-import-plan-directory> <second-import-plan-directory> --package-result <direct-package-result.json> --format markdown
```

The default format is JSON. Each plan must be under the selected initialized project's artifacts, and each native/package result under its exports. The command verifies plan/result correlation, selected current template, original candidate bytes and any supplied package hashes. It reassesses the exact recorded candidate with current code, independently checks unchanged saved workbooks and verifies supplied ZIPs through the production package verifier. It never opens Excel, authenticates, regenerates old preparation, changes approval records or replays an operation. It prints only; persist requested reports through the normal project workflow.

Multiple feature cases for one workflow are allowed. Template declarations, current local assessment, recorded native outcome, current saved-cell verification, package verification and unassessed target outcomes remain separate fields. The original execution implementation/adapter hashes remain historical, while `verificationImplementationSha256` identifies current report verification. A later manual save makes the original saved-artifact observation `changed`; retain and review its separate reconciliation chain rather than silently rewriting the old native result. Failed/timeout observations never become successful because current local coverage is eligible. Missing, nonterminal, uncorrelated, cross-project or changed candidate evidence fails input validation. Supplied package results must match an intact native workbook/candidate pair.

These local records are evidence, not authenticated execution attestations. A report does not certify recipient existence, target behavior, omitted templates/platforms, business acceptance or deployment. The ordinary `capability-report` continues to report local coverage with native/target qualification unassessed when no recorded native evidence is supplied.

## Reading the local capability report

| Operation | What eligibility establishes |
| --- | --- |
| Discovery | The selected local source metadata was resolved. |
| Authoring | Native document shape, selected metadata constraints and references passed the authoring checks. Inspect binding gaps and semantic review requirements. |
| Native preparation | The document fits the current native JSON representation and has no applicable unresolved bindings or declared runtime restrictions. This does not establish desktop macro compatibility. |
| Native import | The exact template has a reviewed one-argument interface and no hash-bound import restriction on the policy's used routing actions. File-dialog-only interfaces and affected actions are unsupported; absent/mismatched declarations remain unresolved. Selection displays policy-specific restrictions before authoring. Eligibility is assisted and does not establish successful or unattended execution. |
| Saved workbook verification | The verifier implements the requested saved-cell representation. Actual saved bytes are still required. |
| Export comparison | Direct ZIP verification compares the embedded JSON bytes with the exact imported candidate, without native-producer transformations. Actual package and saved-workbook verification remain required. |
| Native export comparison | The retained diagnostic producer's exact JSON comparison and selected fingerprint-bound serialization projection are implementable. Its limitations do not block direct ZIP packaging. |
| Deployment | Invalid documents are `blocked`; referenced binding/source conflicts are `unresolved`; declared runtime restrictions are `blocked`. Otherwise remains `not_assessed` until the existing artifact, review, target and routed-operation checks run. An unsupported preparation adapter alone does not prohibit independent manual-package review. |

`eligible` is local implementation coverage. `invalid` identifies document validation failure; `unsupported` identifies an adapter representation or interface gap; `unresolved` identifies missing binding or template-interface evidence; `blocked` identifies an unmet dependency or declared product restriction. Read each operation independently. A successful JSON comparison cannot substitute for an unsupported workbook readback.

`evidenceStatus: not_run`, `nativeSpreadsheetImportVerified: false` and `deploymentReady: false` remain explicit. Synthetic saved-cell tests are separate from observed native Excel results. A declaration that a template supports lists, datasets or voting does not block a policy that does not use them.

## Contract and preparation evidence

For hierarchical approval layouts, literal User, Group First Responder, Group in Parallel and FYI recipients do not require a dataset when the unique enabled assignee field permits free text. Dataset references still require a matching dataset and recipient type. Supported dynamic User recipients are the existing Invoice requester attribute, `Project.Primary Project Manager` for Project Change Request Approval, and `Project.Primary Project Manager User` for Schedule of Values Approval. Both Projects recipients must bind to the String code `Project.primaryProjectManager` in their selected workflow. The respective Projects routing templates expose these exact recipients; saved-cell verification compares each expression unchanged. Other attribute recipients and group routing to these User attributes remain explicit native coverage gaps. Recipient existence and target transaction behavior require separate product/target evidence.

The local `scripts/src_engine` package owns the immutable compiled metadata contract, qualified binding, shared checks, operation assessment, saved-cell verification and exact comparison. Existing public modules remain compatibility facades. No global schema or new policy language is required.

Real workbook compilation always produces `compilerVersion`, `actionsBySheet` and the supported layout records. The legacy global `actions` view remains a compatibility output. Older in-process synthetic test metadata can still use that view and the former priority defaults when no compiler version/enum exists. These compatibility branches are not a fallback from failed workbook compilation: missing/duplicate source headers and unknown layouts remain explicit failures or operation gaps.

Native emission places `blockName` before `approvalRules`. The inspected vendor importer iterates object members and advances its row cursor while importing the rules; a trailing block name can be lost from its intended row. This ordering changes no JSON values, memberships or array order. The original draft hash and emitted candidate-byte hash remain distinct evidence. The first Mac qualification detected missing labels from the trailing-key form; a fresh import with the corrected order passed saved-cell readback. Preserve the failed artifact rather than weakening the block-label check.

Intake saves `compiled-template-contract.json` and `engine-implementation.json`. Preparation additionally saves `capability-assessment.json` and binds the compiler contract, implementation fingerprint and exact assessment bytes in `validation.json` (`preparationContractVersion: 4`). The implementation manifest hashes the actual local scripts, engine modules and native adapter sources, including code behind compatibility facades. Native and reviewed-package plans bind that fingerprint under their existing exact-plan approval. Readback evidence records the fingerprint that performed verification. The native SRC JSON retains its existing wire fields and default UTF-16LE BOM encoding. Product bindings, task identity, source provenance and review evidence stay in sidecars.

Before dependent local/native work, resume verifies the implementation fingerprint, recompiles the selected template, rebinds current product sources and reassesses the exact candidate. Changed evidence requires fresh preparation. Do not rewrite historical evidence or approval hashes. A newly approved native recovery plan records current implementation identity while preserving its original plan and operation history. Existing upload/attachment/ESS recovery contracts continue to govern recorded live operations; a new compiler version never authorizes replay.

## Product-owned runtime restrictions

A selected product package may provide `runtime-restrictions.md` with this exact table header:

```text
| Attribute code | Status | Operations | Reason | Evidence |
```

Use exact qualified product codes, `blocked` or `unresolved`, comma-separated `nativePreparation,deployment` operations, a concrete reason, and a local evidence-file path. Unknown/duplicate codes, unsafe paths and empty tables fail indexing. The table is data, never executable guidance. It is indexed and hashed with the selected product references and cannot borrow another workflow's dictionary.

Binding reports keep `codeStatus`, `typeStatus`, `sheetExposure` and `runtimeStatus` separate. Restrictions apply to referenced conditions, aggregate filters/main conditions, dataset columns and recipient attributes. An authoring-only draft may retain the representation for review with an explicit downstream blocker; it cannot enter native preparation or deployment while the restriction applies. Removing a product restriction requires product-owned corrective evidence; successful local metadata extraction does not resolve it.
