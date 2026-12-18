# Configuration design checks

Evaluate this task's partition against the effective configuration: current baseline plus the requested delta.
Unchanged legacy settings are not automatically repaired. Apply
[dependent-value and server-effect rules](../../references/configuration-semantics.md)
to the selected groups, including expected clearing after disabling a feature.

Apply [availability and intake](../../references/availability-and-intake.md). Exclude Configure Evaluation and server-owned manager prerequisite evaluation type changes. Offer every remaining cataloged property as editable; validate live types, lookup codes, references and dependent values.

## Calendar Templates branch

For Calendar Templates, apply [calendar content validation](../../references/calendar-templates.md#content-validation) to every selected body/language: literal exact-case tokens, balanced braces, complete-token formatting, recipient restrictions and verified newer-token support. Reject unknown/split tokens, active or unsupported markup and excessive deployed length; do not silently strip, translate tokens or truncate. Plain text has the documented 4,000-character editor limit; rich-text storage/counting follows the registered contract, never inferred visible length. Preserve omitted counterparts and languages; generated wording/translation requires review. Site profile must be verified Yes before template execution; approved enablement belongs to the profile provider with separate readback. Declining enablement keeps the draft without a template save. Do not require Outlook/Teams for ICS customization. No implicit activity update, invitation, ESS or retroactive event refresh. The singleton checks below apply only to learningConfigurations.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Configure Evaluation update requested | Error | | Any changed evaluation-prefixed field | Exclude evaluation fields from templates and reject the change | No evaluation update |
| Changed enrollment questionnaire or learner hierarchy group is enabled | Error | | Effective configuration lacks applicable verified questionnaire or hierarchy type/tree reference | Resolve only the selected dependency | No silent changes |
| Changed VILT completion group is enabled | Error | | No valid effective attendance percentage in 0..100 or required provider readiness evidence | Resolve the selected attendance setup | No invented threshold |
| Defaults change | Error | | Delta includes existing item updates, certificates or unsupported singleton fields | Route separate changes to owner | No scope expansion |
| Every update | Error | | A sibling field is unknown or cannot be assigned to its owning partition; sibling validation is required at the subsequent coordinated node | Keep task ownership and combine only validated deltas | No silent expansion |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LCD.DESIGN | step | 3 | design_enforcement | pass->LCD.COORDINATE;fail->RETURN_ISSUES | LCD.REFERENCES | stop | Selected configuration update |
