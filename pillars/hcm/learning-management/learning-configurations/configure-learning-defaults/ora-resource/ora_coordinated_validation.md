# Coordinated configuration validation

Use [combined intake](../../references/coordinated-validation.md) on the captured
records supplied by Core. This resource is part of the approval-bound rule plan.
If the sibling partition is empty, pass with evidence that no sibling changes
were supplied. Otherwise evaluate the sibling's input, reference, design and
execution-gate rules from [configure-background-processing](../../configure-background-processing/SKILL.md)
on that partition and the same fresh baseline. Do not recursively invoke its
coordinated node or create another load session. Retain each sibling rule's
identity, outcome, evidence and any explicit waiver in this resource's issues
and changes under the existing Task Validator contract. A failure blocks the
whole delta. Never label a waived failure passed.

## Calendar Templates branch

First partition by registered BO. Calendar Templates remains in this task but is not a Background Processing sibling partition. Validate its rows under LCD.INPUT, LCD.REFERENCES and LCD.DESIGN using its own baseline and contract. Mixed singleton/calendar requests retain separate immutable sources, validation outcomes and independent save/readback boundaries; do not flatten template bodies into prepare_combined or promise atomicity. A profile enablement is a separately approved provider operation, not a body field. A reviewed independent subset must explicitly exclude blocked targets. Apply the sibling procedure below only to learningConfigurations fields.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCD.COORDINATE | step | 4 | validate_input | pass->LCD.GATE;fail->RETURN_ISSUES | LCD.DESIGN | stop | Every configuration update; sibling checks only when sibling fields are supplied |
