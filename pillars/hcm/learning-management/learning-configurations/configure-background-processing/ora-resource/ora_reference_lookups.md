# Configuration reference evidence

The shared workflow owns read-only collection of evidence. This node verifies
captured evidence without network access or rereading the input workbook.

Apply [availability and intake](../../references/availability-and-intake.md). Exclude Configure Evaluation and server-owned manager prerequisite evaluation type changes. Offer every remaining cataloged property as editable; validate live types, lookup codes, references and dependent values.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_configuration_evidence | Every update | Same-session configuration readback; registered update metadata; reference results collected by shared workflow | Exact environment, business object learningConfigurations, configKeyId and discovered item key; changed fields must have matching current writable attributes and update mapping; exact lookup type/code; foreign IDs must be uniquely resolved by the owning provider | Verified baseline, item identity, loader key mapping, allowed codes and reference identities | Block affected operation with missing evidence; never choose first match or manufacture identifiers |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Stale or cross-environment evidence | Refresh through shared workflow before building a new preview; never treat an attachment as live access evidence |
| No foreign reference in requested change | Do not require unrelated questionnaire, hierarchy, cover-art or person lookups |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCB.REFERENCES | step | 2 | reference_lookup | pass->LCB.DESIGN;fail->RETURN_ISSUES | LCB.INPUT | stop | Selected configuration update |
