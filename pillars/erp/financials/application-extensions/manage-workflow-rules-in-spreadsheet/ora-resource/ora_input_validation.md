# SRC input validation

Source: [entry contract](../references/steps/select-context.md), [policy preparation](../references/steps/doc-to-json.md), [caller contract](../references/caller-contract.md), and [ZIP validator](../scripts/rule_zip.py). These resources express the existing task contract; they do not create a new import route. Rule inventory: SRC.INPUT, SRC.LOOKUPS, SRC.DEFAULTS, SRC.DEPENDENCIES, SRC.DESIGN, SRC.GATE, SRC.READY, SRC.ERROR, RETURN_ISSUES. IDs are unique across this task's resource files.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Workflow identity | workflowCode, workflow_profile, originating fsmTaskCode | Stop as input_validation | Resolve one registered workflow/profile and caller task | All entries | |
| Assisted policy input | Original policy, complete desired configuration, selected template, authored rules and interpretation evidence | Stop before native import | Obtain missing source or resolve policy ambiguity without inventing rules | SOP entry | |
| Prepared archive | Native XLSM plus matching workflow JSON, immutable ZIP hash and embedded identity evidence | Stop before upload | Validate exact supplied ZIP; preview-only archives are not production input | Prepared-ZIP entry | |
| Project and target | Initialized project; environment context for the selected live stage | Stop before persistence or external operation | Select project and target through the active route | Relevant stage | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Rules contract | Enforce selected profile version, workflow/template identity, unique fields and supported rules shape using the owning validators | Policy preparation | |
| Artifact paths | Reject traversal, symlinks, existing destinations and native outputs outside selected project exports | Native workbooks, scratch files, ZIPs and copies | |
| ZIP structure | Require the native workbook/JSON pair, safe members, bounded sizes and matching identities; reject placeholder markers | Upload preparation | |
| Saved workbook | Require independent cell/readback evidence and current candidate/workbook hashes | Assisted workbook review and export | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SRC.INPUT | step | 10 | validate_input | valid->SRC.LOOKUPS;invalid->SRC.ERROR | none | stop | Validate the inputs required by the selected task stage |
