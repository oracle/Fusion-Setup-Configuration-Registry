# Import prepared JSON in Excel

Part of the [shared SRC skill](../../SKILL.md).

Use the passed preparation artifacts and a fresh, hash-matching copy of the pinned
Basic Template under the initialized project's exports directory. Use
`list-templates` and `copy-template` with the selected profile when a copy is needed.
Choose the desktop Excel platform supported by the selected template.

```text
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py manual-excel-handoff --prepared <prepared-dir> --workbook <working-copy.xlsm> --project-root <project> --output-dir <project>/exports/<fresh-import-handoff>
```

Use `--dry-run` for a nonwriting preflight. Show the returned
`customerInstructions` and the clickable links to `workbook` and `importJson`.
For informational hierarchy rules, also show each returned `routingUpdates`
entry with the worksheet, cell, expected current value and required FYI value.
The handoff prepares a separate import file for those rules. The original
candidate remains the verification authority. If a listed cell has a different
value, ask the customer to stop and report it.

The customer opens the copy in supported desktop Excel using their organization's
workbook trust process, chooses **Import Rules**, selects the supplied JSON and
applies any listed FYI changes. Ask them to save and return the exact working
copy and to report any Excel error. Generate a rule ZIP after workbook acceptance.

After the saved workbook is available in the project's exports directory, run:

```text
python pillars/erp/financials/application-extensions/manage-workflow-rules-in-spreadsheet/scripts/policy_workflow.py review-manual-workbook --prepared <prepared-dir> --workbook <saved-working-copy.xlsm> --project-root <project>
```

Use `--dry-run` to preview verification without writing a receipt. Continue to
[workbook review](workbook-review.md) only when independent readback, template
identity and macro presence verification pass.
