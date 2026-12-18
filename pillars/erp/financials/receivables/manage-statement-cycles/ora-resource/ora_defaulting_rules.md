# Statement cycle defaulting

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Proposed schedule | None | No business unit, interval or statement date supplied | No | |
| Day | Unresolved for FSM create | Proposed new header | No | |
| Skip | Obtain an explicit decision when a date is added or changed | Date design | No | |

StatementCycleEO marks Day as non-null. Do not infer the write-path default
from the day number of the first statement date, a displayed UI value or
the most common value in an export. Retain existing print history and omit
audit metadata from proposed business intent.
