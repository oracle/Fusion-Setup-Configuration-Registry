# Additional Satisfaction Event Rule Validation

Task: Manage Additional Satisfaction Event Rules (ORA_MANAGE_ADDITIONAL_SATISFACTION_EVENT_RULES).

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and rule identity | create or update; ContingencyName | Return MISSING | Ask for intended action and exact rule name | Every request |  |
| Create business values | ContingencyName, AdditionalSeTypeCode, Priority, EnabledFlag, conditions | Return MISSING | Ask for missing business values; EnabledFlag must be explicit for FSM | Create |  |
| Update baseline | Exact same-task current export; unique ContingencyName; requested field changes | Return MISSING | Refresh authorized task export; preserve all unrequested fields | Update |  |
| Automatic fulfillment | ExpirationDays | Return MISSING | Ask for positive days after the selected basis | AseFulfillmentDateTypeCode is a supported nonblank basis |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Existing-rule update | Name match is unique and source state is fresh | Apply field-specific update contract; never match by Priority alone |  |
| Choice source or configured DFF evidence missing | evidence_unresolved | Retain value; ask for exact current-environment evidence; do not guess |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| ContingencyName | Nonblank string; maximum80 characters; exact business identity. Do not rename an existing rule through this task. SRC-ASE-EO / SRC-ASE-BO | Create and update identity |  |
| Description | String maximum960 characters. SRC-ASE-EO | When supplied |  |
| Priority | Integer1 through999999, unique across current task baseline; exclude the same rule during an update. Reject Boolean, decimal, zero and negative values. SRC-ASE-EO | Create or Priority change |  |
| AdditionalSeTypeCode | Only source-backed exact package codes or unambiguous labels in the choice table; environment verification remains separate. SRC-ASE-UIVO / SRC-ASE-LOOKUP-SEED | When supplied |  |
| AseFulfillmentDateTypeCode | Optional source-backed basis code. A selected basis requires ExpirationDays. SRC-ASE-UI-AM | Create and update effective state |  |
| ExpirationDays | Decimal greater than zero when present; no unsupported integer-only restriction. SRC-ASE-EO | When provided |  |
| EnabledFlag | Explicit package code Y or N after unambiguous Yes/No normalization; never rely on root UI default for import. SRC-ASE-UIVO / SRC-ASE-VO | Create; update when requested |  |
| Condition ownership | Require at least one intended condition for this rule; retain exact query-group/context bindings. SRC-ASE-UI-AM / SRC-ASE-AMIMPL | Create or conditions change |  |
| SelectStatement | Derived only as the canonical Query Builder detailed expression for one case-sensitive EQUALS predicate. Verify unique current STRING context attribute membership without a value set; allow only ASCII alphanumeric, underscore and hyphen literal characters,1-80 characters, with no comment token. Maximum4000 characters. Reject free-form SQL, grouping, conjunctions, other operators, statement separators and executable expressions. SRC-ASE-QB-ROW / SRC-ASE-QB-UTIL / SRC-ASE-QB-CRITERIA | Condition query changes |  |
| SetId | Task COMMON set0 on create; preserve source value on update. SRC-ASE-VO | Root rule |  |
| ContingencyId and InUseFlag | System identity and observed usage state are not customer-editable fields. Create derives a unique negative source ID for parsing and paired-query linkage; the globally unique ID helper replaces it, and task import remaps QueryName by rule name. Verify the positive persisted ID and exact query linkage without rewriting export evidence. Preserve identity on update. SRC-ASE-AMIMPL / SRC-ASE-EO / SRC-FSM-MIGRATOR-HELPER | Every request |  |
| DFF attributes | Configured context, segment, datatype and value-set evidence required before new or changed Attribute values; preserve existing values otherwise. SRC-ASE-UI-PAGE / SRC-ASE-VO | DFF supplied |  |
| Unknown fields and operations | Retain an explicit supported, unsupported or evidence_unresolved disposition. No fabricated end-date or CSV delete route; StartDate and EndDate are absent from this task package. SRC-FSM-PACKAGE / SRC-ASE-VO | Every request |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ASE_VALIDATE | step | 10 | validate_input | pass->ASE_DEFAULTS;missing->ASE_RETURN_ISSUES;invalid->ASE_RETURN_ISSUES | none | stop | Selected task; evaluate only the documented applicability conditions |

## Rule and Query Builder behavior

On the detail page, Save and Save and Close validate the selected rule's condition. If the current query row belongs to an earlier selection, Fusion retrieves the query for the selected rule ID. The package adapter matches the full task context, query group and rule-specific query name. A statement containing WHERE alone does not establish condition ownership.

For Contract date, First fulfillment date and Fully satisfied date, check the effective expiration days after applying the requested changes to the current row. Missing days and nonpositive days have distinct validation messages. Priority and rule name have independent uniqueness checks.

On an in-use Y rule the row permits Description, EnabledFlag and Priority changes only. A flexfield override cannot expand that list. The condition editor becomes view-only and blocks UI deletion. Other stored values display as No on the manage page. Preserve an exported blank usage value. The native delete handler attempts to delete the associated query in a separate transaction. This UI behavior supplies no CSV deletion or automatic cleanup contract.

Query Builder criteria can describe GROUP or ITEM under QUERY or GROUP. Operator availability depends on the criteria-operation lookup. Bind parameters reference a query and a context attribute. Result metadata can reference a context result and an entity attribute. When a result value set is supplied, its type must pair as NUMBER/NUMBER, DATE/DATE or VARCHAR2/STRING (value set/result). The task compiler accepts one case-sensitive STRING equality and requires an explicitly blank ValueSetCode on the selected exported context attribute. Keep framework-owned criteria, bind, and result records outside customer operations.
