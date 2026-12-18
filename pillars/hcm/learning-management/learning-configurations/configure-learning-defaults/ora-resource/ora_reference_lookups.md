# Configuration reference evidence

The shared workflow owns read-only collection of evidence. This node verifies
captured evidence without network access or rereading the input workbook.

Apply [availability and intake](../../references/availability-and-intake.md). Exclude Configure Evaluation and server-owned manager prerequisite evaluation type changes. Offer every remaining cataloged property as editable; validate live types, lookup codes, references and dependent values.

## Calendar Templates read intent

For requests to show/get/help with existing calendar body templates, select
[read existing bodies](../../references/calendar-templates.md#read-existing-bodies-before-editing).
Use Core GET collection/item for wlfCalendarEventTemplates, paginate, resolve
recipient and current/requested language, then return selected bodies. Learner
without a format means show both existing formats; learner rich text means
rich only. Do not require new wording, Site Yes, update/loader access, rule-load
approval or a mutation session for a read. Do not create template records.

## Calendar Templates branch

For the Calendar Templates branch of this same task, collect current evidence through Core before capture, then evaluate it here without rereading the workbook. Resolve exact BO display name Calendar Templates and registered resource wlfCalendarEventTemplates, its update keys/attributes and translations components. Use target-environment authoritative self/child links through Core GET, with pagination; resolve actual learner/instructor and language records, never guessed codes or child keys. Check configured Site ORA_WLF_CUSTOMIZE_CALENDAR_TEMPLATES through core.fusion-api.apps-common.profile-options; an effective user override is insufficient. Require Learning setup authorization and the actual registered resource/loader permissions, not learningConfigurations permission. Child presence alone establishes no write method. Preserve baseline, writable/length/markup contract and concurrency evidence for each target. Missing/ambiguous evidence blocks the affected target. The singleton resolver below applies only to learningConfigurations.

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
| LCD.REFERENCES | step | 2 | reference_lookup | pass->LCD.DESIGN;fail->RETURN_ISSUES | LCD.INPUT | stop | Selected configuration update |
