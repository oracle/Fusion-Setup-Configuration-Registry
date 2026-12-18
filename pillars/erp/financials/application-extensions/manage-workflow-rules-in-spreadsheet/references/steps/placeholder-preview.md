# Local placeholder package and upload preview

Part of the [shared SRC skill](../../SKILL.md). Load this step only when selected
by that flow. Script paths beginning with `scripts/` are relative to the skill;
full `pillars/...` commands run from the repository root.

**Inputs:** Explicit selection of placeholder mode, validated prepared rules and unchanged basic template.

**Outputs / exit evidence:** Marked preview package and planned upload stages; native and deployment readiness remain false.

## Mode boundaries

For a consumer-selected fallback after a non-approval import failure or blocked
preflight, retain that error and follow
[non-approval platform support](../non-approval-platform-support.md). Native
template use requires Windows. Local packaging does not establish native import
or authorize upload; the separately authorized upload/attachment-only exception
does not permit ESS submission.

Explain full-replacement behavior even for this preview. Label any change-only
or incomplete policy example as non-uploadable; preview packaging cannot make
it a complete replacement. Resuming the live path requires the complete intended
configuration, including retained existing rules. A placeholder test exception
does not waive complete-rule scope.

Use this mode when the user asks to retain the basic template as a placeholder
and continue local packaging and upload planning. After validated `prepare`, run
`scripts/policy_workflow.py package-placeholder --prepared <prepared-dir>
--template <basic-template.xlsm> --output-dir <new-package-dir>`; preview first
with `--dry-run`. It runs on Mac or Windows with Python and requires no Excel.

The command copies the template unchanged, includes the validated SRC JSON,
creates `WorkflowRules.PLACEHOLDER.zip` with exactly those two members, and writes
`package-status.json` plus `upload-handoff-preview.json`. Hash/CRC checks confirm
the packaged bytes. The upload preview covers registration, attachment and ESS
with required inputs; it does not invent target IDs or successful
responses. No Fusion calls are made. This is completion of the local preview,
not native or deployment verification.

The ZIP comment marks the package as preview-only, and the owning upload
validator rejects it. Keep `populated`, `nativeSpreadsheetImportVerified`,
`semanticRoundTripVerified` and `deploymentReady` false. Resume native mode with
the same reviewed JSON when appropriate; produce a fresh native workbook/ZIP
and rerun target-bound handoff checks. Do not strip the marker and upload the
placeholder. Use the commands below to prepare a local preview.

## Commands and outputs

If the user defers native Excel execution, keep the validated policy JSON and
use the unchanged basic template as a placeholder:

```text
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py package-placeholder --prepared <prepared-dir> --template <basic-template.xlsm> --project-root <project> --output-dir <project>/exports/<new-package-dir> --dry-run
```

Remove `--dry-run` to create the package. The initialized project and fresh
`exports/` destination are required even for preview-only ZIPs. Customer outputs
remain untracked; synthetic fixtures do not bypass export containment.

This pure-Python path works without desktop Excel on Mac or Windows. Outputs:

- `<workflow-code>.json`: validated rules for the selected workflow.
- `WorkflowRules.PLACEHOLDER.xlsm`: byte-for-byte basic-template copy.
- `WorkflowRules.PLACEHOLDER.zip`: exactly the JSON and placeholder workbook.
- `package-status.json`: hashes, counts, CRC/content checks and deferred stages.
- `upload-handoff-preview.json`: registration, association and ESS
  stages, their required inputs and expected evidence. Target identifiers remain
  unset; this is a local flow preview, not a server dry-run result.

The ZIP carries `FSCR_PLACEHOLDER_NOT_FOR_UPLOAD` as its archive comment. The
existing upload validator rejects it even if the archive is renamed. Successful
local packaging does not turn the workbook into populated rules. Native import,
workbook review and a newly verified workbook-plus-JSON ZIP precede a real upload handoff.

## Continue

This completes only the requested local preview. Resume [native import](json-to-workbook.md) when selected. Any explicit test exception must enter through [rule-upload entry](rule-upload-entry.md); this step grants no live authorization.
