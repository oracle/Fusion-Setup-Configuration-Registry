# Project Note Type dependency readiness

## Dependency Rules

| Dependency ID | Related Setup | Mandatory | Applies When | Resolver | What Happens |
|---|---|---|---|---|---|
| PJF.PNT.DELIVERED_PARENT | Existing Extension-level Notes lookup | Yes | Always | resolve_projects_note_lookup | Confirm one delivered parent in the current populated export. For create or readback with a verified header-only data export, use resolve_projects_note_lookup_snapshot. |
| PJF.PNT.CUSTOMER_OWNERSHIP | Saved child identity and customer ownership | Conditional | Guarded update | resolve_projects_note_lookup | Require corroborated customer ownership and a current baseline. A delivered audit marker or inconclusive ownership blocks changes. |
| PJF.PNT.RUN_BOOK | Active Run Book and exact task | Conditional | Import | | Confirm the current project, target, active Run Book and exact task through the owning Run Book workflow before Data Loader approval. Follow the skill workflow for submission and association reporting. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF.PNT.BASELINE | decision | 20 | resolve_dependency | resolved->PJF.PNT.DEFAULTS;blocked->PJF.PNT.RETURN_ISSUES | PJF.PNT.INPUT | stop | Resolve the completed data export through Task-Level Export. Use resolve_projects_note_lookup for populated data. When both native CSVs are header-only, the documented Apps Common read workflow supplies resolve_projects_note_lookup_snapshot evidence for create or readback. Retain the original native archive and applicable target-bound evidence |
