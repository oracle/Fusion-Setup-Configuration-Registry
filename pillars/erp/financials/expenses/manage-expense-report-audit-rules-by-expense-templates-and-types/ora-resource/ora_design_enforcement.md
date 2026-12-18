# Template and type assignment preservation

Apply [assignment preservation gates](../../manage-expense-report-audit-and-receipt-rule-assignments/ora-resource/ora_design_enforcement.md).
Require this owning task's compatible template and fresh current baseline.
Preserve every definition/criteria child and metadata member byte for byte,
and every unrelated assignment cell. Change only requested EXPENSE_TYPE
assignment rows. Reconcile the shared entity key and inclusive intervals
against complete current history. Create audit defaults and live acceptance are qualified only for the releases
listed in the assignment skill's references/live-qualification.json. Other
releases require separate qualification before Create. A valid ZIP is
not successful import. The assignment helper always leaves readiness false
until the governing workflow completes these gates.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TYPE_ASSIGN_DESIGN | step | 4 | design_enforcement | success->TYPE_ASSIGN_HANDOFF;failure->TYPE_ASSIGN_ERRORS | TYPE_ASSIGN_REFERENCES | stop | Every supported assignment-only request |
| TYPE_DEF_DESIGN | step | 9 | design_enforcement | success->TYPE_DEF_HANDOFF;failure->TYPE_ASSIGN_ERRORS | TYPE_DEF_REFERENCES | stop | Definition-only Create/Edit after verified current references |

## Enforcement Order

| Order | Applies When | Rule |
|---|---|---|
| 1 | Definition mode | Reconcile exact keys and observed UI edit eligibility |
| 2 | Definition mode | Build and compare a definition-only candidate against the full fresh native baseline |

## Design Rules

| Applies When | Severity | Required Lookup | What Blocks Preview | Fix Allowed? | User Guidance |
|---|---|---|---|---|---|
| Definition Create | Blocker | verify_template_type_definition_context | Existing global Name or existing template/type/period key; wrong BU/template/type/currency/period choice; unknown parent | No guessed match or default | Resolve exact target choices and distinguish Create from Edit |
| Definition Edit or adding criterion to existing set | Blocker | verify_template_type_definition_context | Missing exact saved key, View-only UI state, rekey/clear/delete operation or duplicate conflicting changes | Only a separately specified supported change | Blank mutable values preserve; existing keys stay fixed |
| Definition packaging | Blocker | verify_template_type_definition_context | Missing compatible owning-task template or fresh full baseline; changed metadata, assignment or unrelated child values; incomplete parent references | Rebuild against fresh full baseline | definition_package.prepare_candidate changes only requested parent Description or requested criterion values/new definition rows; preserve unrelated setup |

Create audit defaulting and server Edit acceptance remain a separate runtime
qualification gate in the enclosing workflow. This validation graph returns
facts without declaring a candidate import-ready or requesting load approval.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_template_type_definition_context | Definition-only request | Current exact choices, UI edit eligibility and baseline-bound provenance | ora_reference_lookups.md |
