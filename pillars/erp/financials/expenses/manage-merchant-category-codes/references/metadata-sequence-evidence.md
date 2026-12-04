# Merchant Category Codes metadata sequence contract

## Validation contract

The descriptor selects the existing `export-local` sequence policy. Accept a changed NodeSequence only when the exact task, entity, path, field types and ordered headers still match. Require positive integer sequences and reject duplicate sequences within the same XML file and hierarchy level. Repeated values across separate files or hierarchy levels are permitted. Preserve baseline metadata bytes during package generation and validation.

| Entities | XML file |
| --- | --- |
| ORA_FINANCIALS_GENERIC_LOOKUP_TYPE and ORA_FINANCIALS_GENERIC_LOOKUP_TYPE_TRANSLATION | FUN_APP_GENERIC_LOOKUP.xml |
| FUN_APP_GENERIC_LOOKUP and FUN_APP_GENERIC_LOOKUP_TRANSLATION | FUN_APP_GENERIC_LOOKUP_CODES.xml |

## Evidence references

The following identifiers bind the descriptor to its reviewed authoring evidence. They are evidence references, not public documentation claims or a substitute for source review:

- SRC-MCC-FSM-SEQUENCE-PRODUCER
- SRC-MCC-FSM-SEQUENCE-CONSUMER
- SRC-MCC-LOOKUP-XML-GROUPS

Detailed source captures, their provenance and review dispositions belong in the access-controlled development evidence, outside the distributable task package. Retain their integrity and registration when packaging the task; missing or unreviewed evidence does not authorize this policy.

## Existing-run boundary

This descriptor policy does not modify an existing run, approval, source binding, candidate, requirement or historical result. Verification following a source change requires the tester's declared continuation and original-authority checks. Do not replace a controller, manufacture historical proof, force PASS, resubmit a completed load or restore data automatically.
