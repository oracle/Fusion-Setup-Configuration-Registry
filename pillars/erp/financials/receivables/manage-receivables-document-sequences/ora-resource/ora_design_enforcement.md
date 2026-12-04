# Receivables document sequence design

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation |
|---|---|---|---|---|
| Existing target | Blocker | find_document_sequence_by_exact_name | Missing/ambiguous identity or inconsistent current evidence | Stop; refresh the exact target without replacing its identity |
| Assignment | Blocker | find_document_sequence_category_by_code | Category/application or intended context is unresolved | Resolve the existing reference; do not guess |
| Assignment interval | Blocker | verify_document_sequence_assignment_scope | Relevant intervals overlap or coverage is incomplete | Inspect all matching parents. Treat shared boundaries and open ends conservatively; do not rely on importer rejection |
| Initial value or mode change | Blocker |  | An existing initial value or unsupported mode change is requested | Initial value cannot be changed after definition; mode changes after use are restricted. This helper does not implement those updates |
| Explicit initial value | Blocker |  | More than eleven digits or incompatible metadata type | Correct the business input; no truncation/coercion |
| Field/operation acceptance remains uncertain | Review required |  | Exact uncertainty or target applicability has not been assessed | Keep its known limits visible. Obtain explicit field-scoped application-validation acceptance only after hard controls pass; it is not candidate/import approval |

## Design Lookup Requirements

| Resolver | When Required | Values Needed |
|---|---|---|
| find_document_sequence_by_exact_name | Any change | Current exact identity/absence and original parent dates/creation metadata |
| find_document_sequence_category_by_code | Assignment | Category Code and its application |
| verify_document_sequence_assignment_scope | Assignment | Complete category/application/method/determinant scope and date intervals |

Only the three helper preparation surfaces are implemented: new root definition, finite root EndDate update and finite assignment under an existing parent. This is an implementation limit, not a claim that Fusion cannot perform other operations. Qualify other fields, clearing, root determinant variants or bulk requests separately.

The helper checks explicit dates and rejects an end preceding its start. Distinguish those setup intervals from Receivables accounting/transaction sequencing rules. Preserve source format and inspect calendar equivalence in REST without silently changing the CSV expectation.

The original sequence identity and creation metadata must survive update/assignment. On verification compare both CreatedBy and CreationDate to the original REST readback; record changed LastUpdate values without treating them as creation metadata. Physical deletion is unqualified. A reverse is a new reviewed update derived from the authoritative prior finite value, with its own confirmation, candidate approval and actual verification; no blank clearing or inherited authority.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCSEQ.DESIGN | step | 50 | design_enforcement | valid->DOCSEQ.GATE;blocked->DOCSEQ.ERROR | DOCSEQ.DEFAULTS | stop | Before presenting the exact normalized design |
