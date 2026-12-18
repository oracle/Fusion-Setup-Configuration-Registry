# Manage Capitalized Interest Rates errors and results

## Error Situations

| Code | Condition | Message | Next Action |
| --- | --- | --- | --- |
| CIR_INPUT_REQUIRED | Required input is missing, malformed or unsupported | Enter a valid value for the listed field and action. | Specify the intended value or choose a supported action. |
| CIR_LOOKUP_FAILED | Target evidence is unavailable or incomplete | The target lookup did not establish the state of this reference. | Recover the read through its owner. Mark dependent checks not assessed. |
| CIR_REFERENCE_MISSING | Complete lookup found zero matching references | The referenced setup value was not found in the target scope. | Correct the reference or have its owner complete setup. |
| CIR_REFERENCE_AMBIGUOUS | More than one exact candidate was returned | The reference matches more than one target record. | Confirm the scoped business identity. |
| CIR_REFERENCE_INELIGIBLE | The selected reference was checked and failed a verified eligibility rule | The selected reference is ineligible for the requested operation. | Use an eligible value or resolve the reported setup condition. |
| CIR_EXECUTION_HELD | The active workflow cannot establish the current native package, route or verification contract | Only a local proposal can be returned for this operation. | Resolve the technical gap with the owning setup or Data Loader team. |

Deduplicate repeated causes across affected rows. Report the exact occurred outcome, evidence and next action. An unknown prior submission requires recovery and independent readback through the owning workflow before any consideration of retry.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CIR.PROPOSAL | terminal | 5 | terminal | none | CIR.DESIGN | stop | Return an evidence-backed local proposal or no-change outcome |
| CIR.HOLD | terminal | 6 | terminal | none | none | stop | Return consolidated blockers and mark dependent checks not assessed |
