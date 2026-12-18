# Balance forward billing cycle defaulting rules

## Existing values

Preserve the schedule in the verified export. Establish the intended first billing date, daily, weekly or monthly frequency, repeat interval, applicable days and weekend settings explicitly. The entity initializes new rows with daily frequency. Target FSM create defaults and date generation remain unqualified.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARBFB.DEFAULT | step | 40 | apply_default | reviewed->ARBFB.DESIGN | ARBFB.REF | stop | Document explicit settings |
