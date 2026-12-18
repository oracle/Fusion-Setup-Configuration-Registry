# Generate the rule ZIP in Excel

Part of the [shared SRC skill](../../SKILL.md). Follow
[workbook review](workbook-review.md) to record acceptance of the exact saved copy.

## Instructions to show the customer

1. Switch to the accepted workbook in supported desktop Excel. Use the same
   workbook you reviewed and saved. If you opened it read-only for review,
   open the same working copy in Excel for generation.
2. Choose **Generate Rule File** on the workbook's Instructions sheet. Wait for
   Excel to finish. If Excel shows a validation or generation error, tell us
   what it reported so we can check the failed step.
3. Return the ZIP Excel generated. If you changed or saved new workbook content
   after acceptance, return that workbook for verification and review again.

Keep the returned ZIP under the project's exports directory. Verify it locally:

```text
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py verify-excel-zip --prepared <prepared-dir> --workbook-review <workbook-review.json> --zip <generated.zip> --project-root <project> --environment <target> --reviewer <reviewer>
```

The check compares the exported JSON and embedded workbook with the prepared
rules and records both VBA hashes. An Excel save can rewrite the VBA binary,
so hash differences are informational.
Preserve the verified ZIP hash in the readiness record as `zipSha256`.
Continue to [rule-upload entry](rule-upload-entry.md) for approval of the exact
ZIP, target and complete replacement scope.
