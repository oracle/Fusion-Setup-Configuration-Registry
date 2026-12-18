# Coordinated configuration validation

Use [combined intake](../../references/coordinated-validation.md) on the captured
records supplied by Core. This resource is part of the approval-bound rule plan.
If the sibling partition is empty, pass with evidence that no sibling changes
were supplied. Otherwise evaluate the sibling's input, reference, design and
execution-gate rules from [configure-learning-defaults](../../configure-learning-defaults/SKILL.md)
on that partition and the same fresh baseline. Do not recursively invoke its
coordinated node or create another load session. Retain each sibling rule's
identity, outcome, evidence and any explicit waiver in this resource's issues
and changes under the existing Task Validator contract. A failure blocks the
whole delta. Never label a waived failure passed.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCB.COORDINATE | step | 4 | validate_input | pass->LCB.GATE;fail->RETURN_ISSUES | LCB.DESIGN | stop | Every configuration update; sibling checks only when sibling fields are supplied |
