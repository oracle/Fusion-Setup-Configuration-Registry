# Product Families Duplicate Decisions

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MPF.DUPLICATES | decision | 30 | design_enforcement | changes->MPF.HANDOFF;already_matches->MPF.ALREADY_MATCHES;conflict->MPF.ISSUES | MPF.BASELINE | stop | Complete input and populated export are available |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Proposed records | No repeated canonical code or exact name in the combined input |
| 2 | Existing records | Compare code and name independently against all exported families |
| 3 | Intent | Separate exact existing pairs from new rows and explicitly requested same-code updates |
| 4 | Core handoff | Pass the actual comparison outcomes, export receipt and native candidate to the owner |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Duplicate input | Error | | Proposed rows repeat a code or a name | Identify every repeated row and ask for the intended correction; do not silently keep one | Input correction only |
| Existing code/name conflict | Error | | A requested new pair collides by either independent unique field with a different existing pair | Show the conflicting code/name; do not overwrite or invent a replacement | Input correction only |
| Explicit same-code update | Error | | Proposed new name belongs to a different existing family | Keep the original identity and resolve the name conflict | Input correction only |
| Exact existing pairs only | Info | | none | Return already_matches without an import | No change needed |
| Candidate serialization | Error | | Candidate changes or drops a requested pair, reverses code/name, reimports unrequested baseline rows or changes native metadata | Keep the baseline intact and build only the requested candidate rows from the native template | Source correction only |

No external reference lookup, optional verification gate or readiness override
is part of these duplicate decisions.
