# FSM package sequencing

`NodeSequence` is package-local ordering metadata, not a business-object identity.
The task enables the runtime's `export-local` policy. Validate positive integer
values and reject collisions within the same XML file and hierarchy level.
Numbers may repeat in different files or levels, and need not be contiguous or
numerically place parents before children. Keep exact task, environment, release,
member, node-path, header and attribute-type validation.

The XML-file groups below come from the explicit `XmlFileName` declarations in
the reviewed setup business-object metadata, not CSV names or inferred path
prefixes:

| Business object | XML file | Declaration lines |
| --- | --- | --- |
| EXM_AUDIT_RULE | EXM_AUDIT_RULE.xml | 13221–13245 |
| ORA_EXM_AUDIT_RULE_ASSIGN | EXM_AUDIT_RULE.xml | 32819–32843 |
| ORA_EXM_EXPENSE_TYPE_RULE_SET | EXM_TEMPLATE_TYPE_AUDIT_RULE.xml | 33807–33831 |
| EXM_EXPENSE_TYPE_RULE | EXM_TEMPLATE_TYPE_AUDIT_RULE.xml | 14683–14707 |
| ORA_EXM_EXPENSE_TYPE_AUDIT_RULE_SET_ASSIGN | EXM_TEMPLATE_TYPE_AUDIT_RULE.xml | 33691–33715 |

Evidence: `SRC-CODE-BO` in [the source register](evidence.md), rechecked on
2026-11-17 in `SetupBusinessObjectSD.xml` on the recorded development branch.
The shared sequencing contract is implemented by `_node_sequence_policy` and
the package reader: sequence uniqueness is scoped to XML file and path level.
The policy source is [fsm-node-sequence-policy.json](fsm-node-sequence-policy.json).
The original entity sequence values remain authoring provenance; they are not
replaced with a newly observed number.

Preserve baseline metadata byte for byte when building a candidate. An independent
verification export may carry a different valid order. Its business identity,
schema, environment and release must still match before reconciliation can pass.
Source review and offline package validation do not establish live import
acceptance or development-branch equivalence to every target release.
