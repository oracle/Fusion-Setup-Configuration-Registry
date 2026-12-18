# Manage Benefit Carriers Design Enforcement

Source: developer policy prohibiting prompts for the three transfer inputs and
mandating their Create defaults. Input schema belongs in input validation;
lookup mechanics belong in reference lookups.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Resolve authoring gaps | All reachable task nodes must have complete source-backed contracts |
| 2 | Check transfer policy | Never prompt for TransferUserName, TransferHostName or TransferType; verify the Create defaults were applied before validation |
| 3 | Handoff | Return to core.data-loader for its validation, preview and approval workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Intake or missing-input handling for any operation | Blocker | | A workflow asks the user to provide TransferUserName, TransferHostName or TransferType | Suppress those prompts; use the defaulting file for Create and preserve supplied values for other operations; report unresolved metadata validation without requesting replacement transfer inputs | Yes; remove the prompt |
| Create preparation | Blocker | | TransferUserName, TransferHostName or TransferType differs from the mandatory Create defaults | Apply ora_defaulting_rules.md before validation and rebuild the preview if normalized values change | Yes; apply the documented defaults only |
| Route selection | Blocker | | Different object or undocumented alternative execution path | Retain the selected HDL route; resolve metadata mismatch | No silent route substitution |
| Preview preparation | Blocker | | Missing or incomplete reachable task contract | Resolve the authoring gap and recompile | No automatic readiness override |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BEN_CARRIER.ENFORCE_DESIGN | step | 50 | design_enforcement | passed->BEN_CARRIER.HANDOFF_GATE;blocked->BEN_CARRIER.RETURN_ISSUES | BEN_CARRIER.CHECK_DEPENDENCIES | stop | Enforce the no-prompt transfer policy and verify mandatory Create defaults before preview; do not conflate TransferType with TransferTypeMeaning |
