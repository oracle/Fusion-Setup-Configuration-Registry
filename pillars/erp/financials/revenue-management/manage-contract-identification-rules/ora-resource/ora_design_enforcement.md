# Manage Contract Identification Rules — design enforcement

Capture which source documents belong together, the grouping attributes, evaluation priority and applicable source types. Distinguish a grouping change from a description edit. Lower priority numbers run first. Preserve predefined rules, and reject deactivation of a predefined rule. For unresolved business attributes, use the applicable Run Book and Data Loader application-validation workflow. Require exact template identity, target release, baseline, preview and candidate approval before any live write. A header description update can also change translation descriptions that share its source language. Before approval, identify the target rule's Language and SourceLang pairs in the baseline and disclose that possibility. If the request requires translation values to stay fixed, hold the update until the preservation method is verified. At the Task Hook, read liveImportReadiness from the task adapter validation of the exact candidate. Hold live submission on HOLD or missing readiness evidence; obtain a current validation report for older candidates. Compare all translation rows after import and report each unexpected change against the original approval.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.DESIGN | decision | 40 | design_enforcement | ready->CIR.END;blocked->RETURN_ISSUES | CIR.READY | stop | Before handoff |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-update-fields: ORA_VRM_CONTRACT_RULE::Description -->
