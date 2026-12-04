# Receivables document sequence defaults

Public business documentation describes sequence start/initial-value behavior, but that does not establish when the task CSV importer applies those defaults. This helper applies no business defaults or mode/code mapping. Supply and review actual values or explicitly qualify the intended blank behavior before handoff.

## Default Rules

| Default | Default Value | Applies When | Resolver | Override Policy |
|---|---|---|---|---|
| Business fields | None applied by this helper | Any preparation |  | Keep explicit reviewed supplied values; do not copy a tenant example |
| Optional identity component | No implicit value | DeterminantValue or MethodCode is part of an assignment key | verify_document_sequence_assignment_scope | Only an explicitly supplied empty CSV string represents blank; missing/null cannot substitute |
| Audit inputs | Empty CSV cells, not a fabricated user/time | Creating a candidate |  | Never populate caller-supplied who values; inspect actual persisted values afterward |

For root-only creation retain the header-only child CSV. On update keep every unrequested business cell from the exact baseline. For assignment creation include only the existing parent's exact baseline business context with audit inputs blank; never manufacture a parent or silently alter its dates.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DOCSEQ.DEFAULTS | step | 40 | apply_default | complete->DOCSEQ.DESIGN;blocked->DOCSEQ.ERROR | DOCSEQ.REFERENCES | stop | Before serializing any implied or blank value |
