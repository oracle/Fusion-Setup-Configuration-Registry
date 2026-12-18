# Action Control Input Validation

An action-control rule restricts an existing delivered action for financial-enabled projects imported from its source application during an inclusive period. Execution-only projects are outside this applicability. Source application and Action identify reference values; neither is free text to create here. The task scope is add, validate, and change the To Date of an exact existing native key, including end-date and reopen. A different native From Date proposes an additional rule and preserves the original.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Requested business effect | Explicit add, validate, change end date, end-date or reopen intent | Ask which restriction and date effect is intended before preparing a change | Explain that adding a restriction prevents the selected action; operation intent is not an invented native CSV column | Every request | |
| Source Application | Exact source code, or exact source meaning to resolve | Ask for the intended existing Source Application | Resolve one current target identity; do not request an internal identifier or create the prerequisite | Every row | resolve_mac_source_application |
| Delivered Action | Exact delivered action code, or displayed description to resolve | Ask which existing delivered action should be restricted | Resolve one current target action identity; no business default | Every row | resolve_mac_delivered_action |
| From Date | Explicit intended calendar date; exact saved From Date when changing an existing rule's To Date | Ask for the date; blank, omitted or null native From Date is invalid | Normalize business ISO dates to native YYYY/MM/DD without shifting the day. The UI's session-date initialization is not a native payload default | Every native row and matching operation | |
| To Date effect | Explicit finite end date, explicit open-ended intent, or explicit preserve-current intent | Hold the proposed native payload until retain versus clear is resolved | Native omitted, blank and null To Date clear it. A high-level omission does not itself authorize clearing a saved finite end; show preserve with the exact saved date or clear/open-ended in the preview | Every proposed native change | resolve_mac_current_rules |
| Existing rule selection | Source, Action and exact original From Date | Ask which saved restriction is intended | Read current complete state; require exactly one existing key for an existing-rule operation | Same-key update, end-date or reopen | resolve_mac_current_rules |
| Target and task context | Selected target and task PJF_MANAGE_ACTION_CONTROLS supplied through the invoking framework workflow | Hold validation until the framework resolves the intended target/task | Never use a remembered host or another offering as a different rule set; PFM and GMS share the task identity | All authoritative reads and handoffs | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Source read complete with one exact code | Identity resolved | Carry PmProductCode and displayed meaning; disclose observed disabled/date state without inventing an active-only rejection | resolve_mac_source_application |
| Selected Action outside delivered profile | Unsupported selected reference | Report the exact unsupported selection; do not choose by similarity or extend the delivered definitions. Native FSM resolves target identity for supported codes | resolve_mac_delivered_action |
| Current rules read unavailable or incomplete | Not assessed for identity, uniqueness and overlap | Hold dependent work; restore complete task-bound evidence through its owner | resolve_mac_current_rules |
| Exact existing key and intended resulting To Date already match | Already matches | Preserve state and report no change for that row; do not fabricate a successful write | resolve_mac_current_rules |
| Same key with a different explicit resulting To Date | Candidate same-key update | Check the entire resulting interval against every other same-source/action interval; preserve other fields | resolve_mac_current_rules |
| Same source/Action with changed From Date | Candidate addition | Preserve the original; require explicit recognition of the additional rule and validate it as an add. Non-overlap alone does not bypass references or other validations | resolve_mac_current_rules |
| More than one exact saved key, or an add already has that key with a different end | Conflict | Consolidate exact identity evidence; require a corrected explicit operation instead of silently converting create to update | resolve_mac_current_rules |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Writable surface | Business fields are Source Application, delivered Action, From Date and To Date plus operation/selection intent. Reject unrelated budget/financial-plan, spread curve, period profile, DFF, translation, organization, Business Unit, Project Unit and extra action-definition changes. Native reference columns are preserved technical material, not additional business inputs | All requests | |
| Required Source Application | Omitted, blank or null source cannot identify a rule; source code length is at most 30. Preserve exact case and characters | Every row | resolve_mac_source_application |
| Required Action | Omitted, blank or null Action cannot identify a rule; action code length is at most 30 and description at most 80. Do not silently truncate or convert an unresolved display name into a code | Every row | resolve_mac_delivered_action |
| Required From Date | Require a valid explicit calendar date; reject ambiguous business date text before normalization and keep the supplied calendar day. Do not apply UI current-date initialization to FSM | Every row | |
| Finite date value | A supplied finite To Date must be a real unambiguous calendar date. Resulting interval ordering is enforced by the design resource | Nonblank resulting To Date | |
| Open-ended value | Explicit open-ended intent produces no finite To Date after native serialization is established. Do not invent literal null, #NULL or another CSV sentinel | New open-ended rule or reopen | |
| Identity shape | Each native key has PmProductCode, Action and StartDateActive; EndDateActive is a value rather than another key component. Return complete match counts and existing period values for classification | Add and existing-rule operations | resolve_mac_current_rules |
| Batch shape | One row describes one explicit rule intent. Retain every row and its original index; resulting-key uniqueness, interval conflicts and preservation are owned by design enforcement | Multi-row requests | |

## Reviewed Action Choices

The reviewed descriptions are Add Financial Task; Delete Financial Task; Update Project Number; Update Project Name; Update Project Description; Update Project Dates; Update Project Status; Update Project Organization; Update Financial Task Number; Update Financial Task Name; Update Financial Task Dates; Update Financial Task Description; Update Financial Task Organization. Confirm exact code correspondence and availability in the selected target. Delete Financial Task is a restriction on that project action, not a request to remove this rule.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAC.INPUT | step | 10 | validate_input | valid->MAC.SOURCE_LOOKUP;issues->MAC.ERROR | none | stop | Normalize and validate explicit business intent, scope, required groups and independently assessable fields before the mandatory source REST gate |
| MAC.MATCH | decision | 50 | evaluate_result | classified->MAC.DESIGN;issues->MAC.ERROR | MAC.LOOKUPS | stop | Classify each row as already matches, candidate add or same-key To Date update using complete authoritative evidence; reject ambiguity and preserve original rows for changed From Date |
