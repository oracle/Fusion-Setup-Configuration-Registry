# Create-only business rules

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
| --- | --- | --- | --- | --- | --- |
| Every create batch | Blocking | | Duplicate proposed Name, any existing Name, or unresolved absence | Choose a new Name or resolve target coverage. | Yes |
| Every create batch | Blocking | | Inputs or rows that request an update, end-date change or deletion | Keep the candidate limited to new messages and their requested language versions. | Yes |
| Every create batch | Blocking | | Target comparison missing, inconclusive or reporting any matching candidate key, or competing writes to a proposed Name remain possible during import | Use the exact-candidate comparison and target change control in the package readiness rules. | Yes |

The StandardTextEO alternate key and migration-view key are Name alone,
with no business-unit, set, language, type or date discriminator. An ended
row retains its identity. User text and the exact name passed to Fusion are
used as authored. Confirm ambiguous case or whitespace behavior against
the target if its comparison semantics differ from the reviewed contract.

Flag each base or translated message over 255 characters in the preview.
This is the documented limit for printed output. Preserve the user-supplied
text within the setup limit and let the user review the warning in the existing
Data Loader approval step.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SM.DESIGN | decision | 70 | design_enforcement | valid->SM.PACKAGE;blocked->SM.ERROR | SM.REFERENCES | stop | Check unique requested names and confirmed absence for this CREATE-only batch. Carry printing length warnings into preview |
