# Payables Document Sequence Defaulting

Apply only the documented creation defaults below to omitted inputs after
reference and dependency checks pass. The runbook owns serialization; this node
performs no Fusion write.

Absence of a source default is not a blocker. No additional default is inferred
for Name, ApplicationId, ModuleId, Type, dates, category, determinant or method.
Request an explicit value only when the accepted input contract requires one;
leave optional values absent. Do not synthesize system history, table names or
DB-sequence names. Backend generation is distinct from a user-input default.

Explicit null/blank input is not omission and must retain its meaning for the
input/serialization rules. Never overwrite a supplied value or apply creation
defaults during update, export, inspection or assignment-only maintenance.

## Migration Boundary

| Situation | What Happens |
|---|---|
| Source row matches an existing target definition | Do not apply creation defaults or change its InitialValue; design enforcement owns equivalence/update decisions |
| New target definition explicitly selected | Apply only the three defaults below to genuinely omitted inputs after the exact task contract and target references pass |
| Source field is blank, explicit null or supplied | Preserve its captured intent; do not turn it into an omitted input or silently overwrite it with a creation default |
| Source task has a different determinant | Determinant type is established by its selected FSM task contract, never by this defaults node |

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| MessageFlag | Y | Definition create and MessageFlag was omitted; supported source default | No | resolve_payables_sequence_contract |
| ValidateTransactionDate | N | Definition create and ValidateTransactionDate was omitted; supported source default | No | resolve_payables_sequence_contract |
| InitialValue | 1 | Definition create, Type is A or G, and InitialValue was omitted; no default for Manual Type M | No | resolve_payables_sequence_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| APDS.APPLY_CREATE_DEFAULTS | step | 35 | apply_default | applied->APDS.ENFORCE_DESIGN;not_applicable->APDS.ENFORCE_DESIGN;blocked->APDS.DIAGNOSE | APDS.CHECK_DEPENDENCIES | stop | Apply only the three source-backed defaults to omitted new-definition inputs; otherwise return not_applicable without changing inputs |
