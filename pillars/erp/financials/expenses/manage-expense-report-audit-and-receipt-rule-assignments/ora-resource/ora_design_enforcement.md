# Assignment preservation and qualification gates

## Enforcement Order

| Order | Gate |
|---|---|
| 1 | Validate exact task template, fresh baseline and supported family inventory. |
| 2 | Resolve target references and complete assignment history through qualified contracts. |
| 3 | Reconcile create versus Edit, validate inclusive intervals and preserve unrelated data. |
| 4 | Return only to the governing Data Loader preview and approval workflow. |

## Design Rules

| Situation | What Must Happen | If Unresolved |
|---|---|---|
| Pending exact-task exports | No template or baseline is inferred from an unrelated task export. | Block package preparation. |
| Release qualification | Require the actual native ProcessRelease in references/live-qualification.json for normal Create or Edit. An unknown release remains a qualification gap even when its CSV headers match. | Stop normal import; qualify that release separately. |
| Incomplete field and package contracts | Native headers, parent linkage and metadata are established in assignment-family-contracts.json. Create and end-date Edit were verified on the releases in live-qualification.json; other releases require qualification before Create. | Block executable import readiness. |
| Target references and assignment history | Require the selected local reference-context resolver to pass with governed Core active-BU identity and actual current-request UI/export provenance. A caller Boolean alone is not verification evidence. | Block overlap clearance and import. |
| Create versus Edit | Match the resolved OrgId, RuleSetType and EffectiveStartDate; RuleSetId is absent from the entity alternate key. Reject ambiguous or conflicting matches. | Block before preview. |
| Overlapping dates | Reject inclusive overlap in the complete reconciled inventory for the same resolved Business Unit and type. Exclude a retained record only by verified identity when reconciling its Edit. | Return affected assignments; do not pick a replacement interval. |
| Export omission | Ended assignments are filtered out of this service export. An absent export row is not proof of create eligibility. | Require complete history evidence. |
| Preservation | Keep rule definitions, identifiers, relationships, unrelated assignments and framework-owned values unchanged. No deletion, key change, reassignment or clearing is qualified. | Block unsupported changes. |
| Coverage beyond receipt management | Use the four owning routes in assignment-routes.md and their native contracts. The receipt task contains receipt objects only; audit/template-type service exports also contain related families and definition children. Presence does not expand mutation scope. | Block a wrong-task package or any unrequested definition/child change. |

Sources: ASSIGN-TASK-BO, ASSIGN-RECEIPT-BO, ASSIGN-RECEIPT-AM,
ASSIGN-RECEIPT-VO, ASSIGN-EO and ASSIGN-OVERLAP-JAVA. See
../references/source-boundaries.md. Incomplete contracts are readiness blockers,
not instructions to call undocumented endpoints or substitute another route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASSIGN_DESIGN | step | 3 | design_enforcement | success->ASSIGN_HANDOFF;failure->ASSIGN_ERRORS | ASSIGN_REFERENCES | stop | Every assignment request; runtime history and import lifecycle require qualification |
