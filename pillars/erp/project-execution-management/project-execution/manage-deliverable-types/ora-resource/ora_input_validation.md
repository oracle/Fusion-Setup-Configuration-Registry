# Input Validation

Validate the create/update request before reference resolution. Business dates
are date-only values; the observed native CSV format is YYYY/MM/DD. Never
silently truncate text, shift a calendar day or replace a supplied date.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and target | Exact task code PJE_MANAGE_DELIVERABLE_TYPES; selected environment and project context | BLOCKED; no executable artifact | Obtain the exact task and approved environment through the invoking workflow | Always | |
| Operation | create or update | VALIDATION_FAILED | Obtain one supported intent per record | Always | |
| Customer type name | Name; nonblank text with maximum length 80 | VALIDATION_FAILED | Ask for the intended customer deliverable type name | Create; update identity or explicit Name change | |
| Original identity | Original Name and resolved target identity separate from proposed values | BLOCKED | Resolve one existing type before applying updates | Update | find_deliverable_type_by_identity |
| Effective start | From Date / StartDateActive; valid supplied calendar date or eligible creation default | Defer omission handling until identity is established; Defaulting Rules own assignment | Validate a supplied date; preserve omission for requested-field comparison and conditional default resolution | Create or supplied update date | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name | Require nonblank text with maximum length 80; reject explicit blank/null; do not trim, case-fold or truncate silently | Create or supplied update Name | |
| Proposed create names | Within the complete request for one selected target, require distinct exact Name values among all proposed create rows. Two rows with the same supplied Name return VALIDATION_FAILED for the whole request before reference acquisition; report the conflicting row positions. Do not deduplicate, merge rows, rename or prepare a partial package | Multi-record create input, including creates in a mixed request | |
| Description | Accept optional text with maximum length 150; reject excess length without truncation | Description supplied | |
| From Date | Require a valid date-only business value; accept unambiguous YYYY-MM-DD input or native YYYY/MM/DD. Reject invalid dates, explicit blank/null and ambiguous locale text. Preserve the supplied calendar date and serialize YYYY/MM/DD without deriving a replacement | Supplied From Date | |
| To Date | Accept an optional valid date; when both dates are supplied require To Date on or after From Date; equality is valid. Reapply this same date-order rule after default assignment against the effective From Date; stop with VALIDATION_FAILED before package preparation if reversed | Supplied To Date; repeat after defaults when From Date was defaulted | |
| Disabled input shape | Recognize an unambiguous Yes/No choice for request validation only; this does not establish a native column, serialized Y/N value or stored state. Field applicability is enforced by Design Rules | Disabled supplied | |
| Translation field shapes | Parent-reference Name and translated Name are distinct; translated Name is nonblank, maximum 80; Description maximum 150; Language and SourceLang required, maximum length 4. Shape checks do not prove valid target language membership | Translation data present | |
| Parent schema | PJT_PROJECT_DELIVERABLE_TYPE.csv header order: Name, DeliverableTypeClass, Description, EndDateActive, StartDateActive, EnterpriseId | FSM preparation | |
| Translation schema | PJT_PROJECT_DELIVERABLE_TYPE_TRANSLATION.csv header order: PJT_PROJECT_DELIVERABLE_TYPE.Name, Description, Language, Name, SourceLang | FSM preparation | |
| Parent-child linkage | Every supplied child PJT_PROJECT_DELIVERABLE_TYPE.Name must identify its intended parent Name; child Name is translated text. Reject orphaned or ambiguously linked rows | Translation CSV present | |
| Task package | Retain ASM_SETUP_CSV_METADATA.xml, exact task ownership and current native members; do not invent additional headers | FSM preparation | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Existing-state read fails or is ambiguous | BLOCKED | Resolve reliable identity before evaluating missing, duplicate or already-matching state | find_deliverable_type_by_identity |
| Template or release contract differs from the selected target | BLOCKED | Acquire matching schema and establish compatibility before an import proposal | verify_deliverable_type_task_schema |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJE.DT.VALIDATE | decision | 10 | validate_input | valid->PJE.DT.IDENTITY_GATE;invalid->PJE.DT.RETURN_ISSUES | none | stop | Evaluate Required Groups and supplied Field Validation across the complete request, including proposed create-name uniqueness, before reference resolution |
| PJE.DT.VALIDATE_EFFECTIVE_DATES | decision | 45 | validate_input | valid->PJE.DT.DESIGN;invalid->PJE.DT.RETURN_ISSUES | PJE.DT.DEFAULTS | stop | Reapply the To Date field rule against each effective supplied or defaulted From Date; equality is valid; invalid rows prevent the whole package |
