# Event Group Design Enforcement

## Minimum Release Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Minimum-release eligibility is checked by EVENT_GROUP.CHECK_RELEASE | Blocker | find_target_environment_release | Current releaseVersion is missing, malformed, unverified for the exact target, or lower than 11.13.27.01.0 | Compare the five numeric components as an integer tuple against (11, 13, 27, 1, 0), inclusively; never compare version strings lexicographically. A lower release is unavailable; unknown or invalid evidence is blocked. Stop at EVENT_GROUP.RELEASE_BLOCKED before task input validation, event or reference reads, metadata, sample generation, export, preparation, preview, approval, or import. No waiver, alternate route, or registry-readiness override may bypass eligibility. | No |

## Minimum Release Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_target_environment_release | Every task operation before task-specific reads or artifacts | Verified current target releaseVersion and target identity | ora_reference_lookups.md |

## Operation Scope

The creation-purpose enforcement order and design rules below apply to create
and amend. For deletion use Deletion Design Rules; retain the minimum-release
gate and shared prohibition on undocumented execution routes.

## Deletion Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every deletion | Blocker | find_event_group_delete_target | Existing identity or LDG is ambiguous, or a supplied key conflicts with the resolved record. | Resolve exactly one existing target before preparing loader input. Do not default a code or select a similarly named group. | Yes |
| Every deletion | Blocker | verify_event_group_delete_metadata | Target support for DELETE, discriminator, complete keys or required effective dates is unverified. | Verify component support and required keys using the target business-object authority. Preserve unsupported cases as blockers. | Yes |
| Whole-group deletion | Blocker | find_event_group_delete_target | Scope does not include the owned monitored events and other owned children, or impact evidence is incomplete. | Validate a parent EventGroup DELETE through HDL, which removes owned children. Do not require child-first deletion or reinterpret the request as one monitored event removal. | Yes |
| Child-only deletion | Blocker | find_event_group_delete_target | The proposed artifact deletes the parent or another child, or the intended child is not uniquely identified. | Keep the parent and unrelated children; validate only the selected component DELETE and any metadata-required parent grouping. | Yes |
| Every deletion | Blocker | | Known external references, protected/predefined restrictions, or an unresolved server deletion restriction prevent removal. | Resolve the dependency or restriction under its owning workflow before a separately validated load. Owned-child cascade does not authorize deleting consuming elements, Event Actions or other independent objects. | No |
| Every deletion | Blocker | | An effective as-of date is used to claim a single-slice deletion, or create-purpose defaults and child-design requirements are applied to a root DELETE. | Treat whole-group deletion as removal of the complete logical object; require only existing identity, delete capability, keys and shared execution checks. | Yes |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Choose purpose | Require Proration, Action, or Retroactive as the business type; for Proration, require Calendar Year, Financial Year, Past Period Adjustment, or Payroll Period. Action denotes the Event Action group category. |
| 2 | Review existing setup | Reuse a suitable predefined group and avoid unexamined overlap. |
| 3 | Define monitored changes | Select source object, column, update type, effective context, and needed condition hierarchy. |
| 4 | Confirm consumer and test | Identify the element, retroactive flow, or Event Action and its expected controlled outcome. |
| 5 | Gate production preparation | Use current target metadata and the approved HDL route. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every group | Blocker | find_existing_event_group | A proposed group duplicates or overlaps an existing trigger without a documented reason. | Reuse a suitable predefined group or define the distinct need. | Yes |
| Every group | Blocker | verify_event_group_metadata | Technical codes, source object, column, or update type are copied from a sample without target-release verification. | Confirm every technical value from current metadata. | Yes |
| A monitored entity supplied by name is mapped | Blocker | resolve_event_group_entity | Entity resolution is unresolved, malformed, or lacks a required explicit candidate choice; a documentation-derived or constructed name is used instead of the resolved source. | Complete the declared entity resolver before mapping the monitored event. | Yes |
| Every group | Blocker | | Event Group type is missing or is not Proration, Action, or Retroactive. | Select one of the three allowed business types before HDL mapping. | Yes |
| Proration group | Blocker | | Proration Period is missing or is not Calendar Year, Financial Year, Past Period Adjustment, or Payroll Period. | Select one of the four allowed periods before resolving its target-pod ProrationType value. | Yes |
| Proration group with Payroll Period | Blocker | verify_event_group_metadata | The Payroll Period lookup code is placed in TimeDefinitionId or TimeDefinitionCode instead of ProrationType. | Put the verified period code in ProrationType. Populate a time-definition field only for a separately resolved PayrollTimeDefinition. | Yes |
| Element association or payroll outcome testing is requested for a Proration group | Blocker | resolve_event_group_time_definition | Consuming recurring element, proration points, time definition, or style is absent or incompatible. | Enable proration on the element and associate the selected group; test an in-period change. | Yes |
| Parent-only group | Verify | | A DateTrackedEvent is absent. | Permit parent-only creation; define monitored changes later if the group must trigger proration. | Yes |
| Retroactive group | Blocker | | Expected notification and approved retroactive payroll flow are undefined. | Define a backdated-change test and expected retroactive result. | Yes |
| EventGroupAction association or action outcome testing is requested | Blocker | resolve_event_group_action | The existing action, its effective context, or manual/automatic submission behavior is undefined. | Confirm action association, notification, and submission path. Parent-only Action creation does not require an existing action. | Yes |
| EventGroupAction is proposed | Blocker | resolve_event_group_action | An event-action type code is used as EventActionCode without confirming the configured action's own code. | Resolve one existing action and use its confirmed EventActionCode or EventActionId. | Yes |
| EventValueQualifier is included | Blocker | verify_event_group_qualifier | Qualifier, sequence, or parent-condition hierarchy is inconsistent or unsupported. | Use only required conditions and verify hierarchy and qualifier domain. | Yes |
| DateTrackedEvent without value condition | Verify | | The requirement needs value filtering but the event would monitor every matching change. | Add a supported value-change condition only when the action requirement needs it. | Yes |
| Proration or Retroactive group | Blocker | | EventValueChange, EventValueQualifier, or EventGroupAction is included. | Remove Event Action-only child components. | Yes |
| Every load | Blocker | | An undocumented REST substitute, guessed internal ID, or unapproved upload route is proposed. | Use documented user keys and the declared HDL workflow. | Yes |
| Country-specific design | Blocker | verify_event_group_metadata | A country-only schema, technical-code, or label change is assumed from the reference. | Check current country guidance and target LDG metadata; do not invent localization differences. | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_existing_event_group | Before accepting new or amend design | Existing identity or confirmed absence | ora_reference_lookups.md |
| verify_event_group_metadata | Before accepting technical values or production file | Current schema and supported values | ora_reference_lookups.md |
| resolve_event_group_entity | Before accepting a monitored entity supplied by name | Resolved entity with any required explicit selection | ora_reference_lookups.md |
| resolve_event_group_time_definition | When proration uses a time definition | Compatible definition | ora_reference_lookups.md |
| resolve_event_group_action | When an EventGroupAction association or action outcome test is requested | Existing effective action | ora_reference_lookups.md |
| verify_event_group_qualifier | When qualifiers are selected | Supported name and value | ora_reference_lookups.md |
| find_event_group_delete_target | Any deletion | Unique existing identity, scope and owned-child impact or selected child | ora_reference_lookups.md |
| verify_event_group_delete_metadata | Any deletion | Verified selected-component deletion support and complete keys | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| EVENT_GROUP.CHECK_RELEASE | decision | 2 | design_enforcement | supported->EVENT_GROUP.VALIDATE_INPUT;unsupported->EVENT_GROUP.RELEASE_BLOCKED;blocked->EVENT_GROUP.RELEASE_BLOCKED | EVENT_GROUP.LOOKUP_RELEASE | stop | Every task operation; evaluate only minimum-release eligibility, not later event design rules |
| EVENT_GROUP.DESIGN_GATE | decision | 7 | design_enforcement | pass->EVENT_GROUP.EXECUTION_GATE;blocked->EVENT_GROUP.RETURN_ISSUES | EVENT_GROUP.DEPENDENCY_GATE | stop | For deletion enforce Deletion Design Rules and shared release/HDL boundaries; create/amend purpose rules do not apply. For create/amend enforce purpose, selected components, applicable consumer behavior and localization. |

## Source

- User request to handle deletion through HDL.
- Oracle current HCM Data Loader guide, Data Deletion Using HCM Data Loader: https://docs.oracle.com/en/cloud/saas/human-resources/fahdl/data-deletion-using-hcm-data-loader.html (reviewed 2026-11-20). Describes parent/child deletion and checking references from other business objects; target component support remains a runtime prerequisite.

- Developer-supplied EventGroups-HDL.md: Supported use cases; Setup and validation; Limitations; Localization Input Validations; Standard Instructions.
- User clarification on 2026-10-01: a DateTrackedEvent is not mandatory for parent-only Event Group creation.
- User instruction on 2026-10-01: constrain business types and Proration Period values to the enumerated choices in Input Validation.
- Developer-supplied EventGroups-HDL.md: Limitations distinguish action-type codes from an existing EventActionCode; Localization Summary identifies no verified country-specific label or schema changes.

## Minimum Release Enforcement Source

- Developer instruction: all Payroll Events and Retroactivity tasks must be unavailable in environments below 11.13.27.01.0. Only release-discovery preflight may run before eligibility passes. Informational help may explain availability without executing the tasks.
