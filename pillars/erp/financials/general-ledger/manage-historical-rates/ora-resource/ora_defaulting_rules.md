# Manage Historical Rates Defaulting Rules

These are local structural rules for a new preparation candidate, following
the Account Combinations pattern and the inspected 26D CSV-generation macro.
They never repair supplied CSV/ZIP bytes after capture or override user values.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| End marker | END at position 44 | Constructing a CSV from named values before field validation | No |  |
| Unused physical segments | Blank in explicitly unused SEGMENTn positions through SEGMENT30 | Constructing a CSV with an unambiguous ordered or named physical mapping; never shift interior gaps | No |  |
| Optional DFF slots | Blank through ATTRIBUTE5 | Constructing a CSV with no supplied DFF values and no known applicable target required-field rule | No |  |
| Business fields | No default for ledger, action, period, target currency, AMOUNT/RATE, numeric value or YES/NO | Always | No |  |
| Import group and request identifiers | No candidate column and no generated timestamp | Always; loader assigns interface tracking | No |  |

## Pre-Import Default Derivation

Use the first applicable same-task source below; retain its release, target,
artifact reference and field mapping in the readiness record. A setup export
with conversion-type configuration is not a Historical Rates data baseline.

| Priority | Source | Derivation boundary | Missing evidence |
|---|---|---|---|
| 1 | Same-task exported metadata or native file template, when applicable | Use only evidence matching this artifact type and field; preserve the inspected 26D CSV positions | Do not require an unrelated FSM export or its metadata XML for an FBDI load |
| 2 | Selected owner read-only Fusion metadata | Resolve current target identifiers, chart roles, publication and applicable requirements through their declared contracts | Block the affected required value; a failed lookup is not an absence/default |
| 3 | Current Oracle functional/FBDI documentation | Use documented literals and file encodings, including END; keep business choices explicit | Preserve a contract gap; never discover known defaults by submitting a trial import |
| 4 | Oracle Enterprise Data Model | Corroborate meaning, relationships and loader-managed fields, with older-release gaps disclosed | Do not turn database codes, primary keys or mandatory table columns into extra CSV inputs |

END and explicitly unused slots are local preparation facts from the captured
candidate and inspected file contract. Ledger, action, period, currency, value
type, numeric value and roll-forward remain user decisions or verified target
references. Do not invent reserved segment values or defaults for all 30 slots.
GROUP_NUMBER, ROW_NUMBER, LOAD_REQUEST_ID, CODE_COMBINATION_ID, USAGE_CODE and
status/audit fields are not generated CSV columns. Their EDM requiredness does
not override the file template. Sources: native workbook/hash in input rules;
26A interface EDM and its release limitation in SKILL.md.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MHR-005-APPLY-DEFAULTS | step | 5 | apply_default | defaulted->MHR-010-VALIDATE-INPUT | none | stop | Apply documented structural defaults only to new named-value candidates before field checks; supplied CSV/ZIP pass through unchanged |
