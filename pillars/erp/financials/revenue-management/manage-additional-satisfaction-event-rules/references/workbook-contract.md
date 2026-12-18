# Additional satisfaction event rules in 27A and 27B

The **Manage Additional Satisfaction Event Rules** workbook governs both the 27A and 27B ports. This reference uses revision SHA-256 `9ee330ae160e6cb4fdd1d1d4055731817de1417b972d455fdfad0a18a433dbfe`. Use Design Status and the current attribute, search and reference chapters ahead of historical inventories. A proposed read contract supplies no deployed endpoint or execution authority.

## Manage and detail workflows

Search the Manage page using the five optional AND criteria: name, description, additional satisfaction event, fulfillment basis and enabled flag. Use the exact rule name to target an import. Detail Save and Save and Close check the selected basis/days and require a condition. Manage-list Save and Save and Close check days on the selected row. Check effective days even when only its description changes. Preserve other rows.

For condition ownership, a missing nested module, missing current row or stale rule suffix triggers lookup of the selected rule's query. A present module with no query view returns false. Test the selected query for WHERE with native case handling. Continue to compile only the qualified single STRING equality for FSM input. An initial dummy SELECT does not satisfy the condition requirement.

Duplicate creates and selects a new row named “Copy of ” followed by the source name. It copies Description, Comments, SetId, BusinessUnit, StartDate, EndDate, RevenuePolicyId, PrimaryRemovalEvent, OptionalRemovalEvent, ExpirationDays, AttributeCategory, Attribute1 through Attribute15, ModuleId and PolicyAttached. Recheck all remaining required values and the condition graph. Deletion of an in-use rule is blocked. Otherwise native deletion requests confirmation and attempts child-query deletion. No FSM delete, end-date or duplicate workflow is qualified. Native projected StartDate and EndDate are absent from the FSM rule payload.

The Receivables taskflow view privilege is VRM_MANAGE_REVENUE_SET_UP_ADMINISTRATION_PRIV. Check the caller's actual grant and context independently of loader privileges. The proposed RMCS_SETUP_QUERY get/describe capability requires separately qualified authorization. Apply row and field visibility before predicates, projection, joins, counts, ordering and pagination. Never leak inaccessible values via errors, expansion or counts. Preserve authorized parent identity, language, date and bind context throughout a read. Inspect stored values without invoking maintenance getters, compiling customer SQL, submitting ESS or committing changes.

## FSM package registrations

- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_CONTEXT`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_CONTEXT_ATTRIBUTE`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_CONTEXT_ENTITY_REFERENCE`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_CONTEXT_RESULT`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_QUERY_GROUP`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_CONTEXT_ENTITY_REFERENCE_ATTRIBUTE`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_QUERY`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE_QUERY_GROUP_RESULT`
- `ORA_REVENUE_MANAGEMENT_ADDITIONAL_SATISFACTION_EVENT_RULE`

## Native projections and field contracts

The field index identifies each registered field by owner and ID. Search and sort proposals describe the workbook design. Runtime segment metadata, logical-value qualification and projection-only entries retain their restrictions. A matching CSV header alone gives no write permission. See [field and rule index](workbook-fields.csv).

## Current filter and sort proposals

| Field ID | Attribute | Native BO role | Filter status | Operators | Sort status | Directions |
| --- | --- | --- | --- | --- | --- | --- |
| AT-12a3dc87131f | CriteriaId | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-4992ef668add | SequenceNumber | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-8450868e3dd7 | CriteriaType | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-567d7d364867 | ParentId | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-7069bf5e0ed8 | ParentType | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-5ec2d1578761 | ConjunctionOperator | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-8670096d0b69 | LeftHandExpType | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-6ef295f14680 | OperationName | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-58b66abd3c74 | OperatorCode | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-15b3254cee2b | LhsleftOperandType | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-a377495e2cb1 | LhsleftOperandVsFlag | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-1121a4adb155 | RhsOperandType | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-18ca89149b7c | RhsLiteralValue | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e33b4ff6cdde | RhsValuesetNumberValue | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-a964d1637876 | RhsValuesetDateValue | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-7923fafd55bb | RhsNumberLiteralValue | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-061cfc2a9489 | RhsDateLiteralValue | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-f856d8e92a46 | LhsleftOperandIdentifier | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-8308185506c9 | LhsrghtOperandIdentifier | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-7b97ec87b4e7 | RhsOperandIdentifier | recursive criterion tree projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-ed0bc09e09eb | CriteriaString | recursive criterion tree projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-5af6b3ce67de | CriteriaId | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-167bd78b88ea | SequenceNumber | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-edb916338469 | CriteriaType | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-d8982cff3eb7 | ParentId | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-dcadca7f2c95 | ParentType | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-109b1bd56ba1 | ConjunctionOperator | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-934fc5e06af0 | LeftHandExpType | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-5f73d66ae551 | OperationName | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e4e553b72748 | OperatorCode | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-47554a4594b0 | LhsleftOperandType | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-a15a3ab3165b | LhsleftOperandVsFlag | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-b3132ddfd4ac | RhsOperandType | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-ff4d0e6345c9 | RhsLiteralValue | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e38d5da28e43 | NumberLiteralValue | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-b1a15300ca99 | DateLiteralValue | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-0e5ff1146728 | CaseSensitiveFlag | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-bc9c381c1267 | RhsValuesetLiteralValue | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-2fa01a4fdff5 | RhsValuesetNumberValue | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-cc6cf78f82de | RhsValuesetDateValue | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-f511eb58c20b | LhsleftOperandUserName | entity-cache selected-criterion editor projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-0c74a9974dfb | LhsrghtOperandName | entity-cache selected-criterion editor projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-e5db2169ca7f | LhsrghtOperandUserName | entity-cache selected-criterion editor projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-71719d50db54 | RhsOperandName | entity-cache selected-criterion editor projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-a60d36219e1a | RhsOperandUserName | entity-cache selected-criterion editor projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-3b94e6956482 | OperatorLookupType | entity-cache selected-criterion editor projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-c54430968b31 | OperandValueSet | entity-cache selected-criterion editor projection | EXPLICIT_EVALUATOR_OR_PROJECTION_ONLY | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-63cdf0a578ba | OperandListType | entity-cache selected-criterion editor projection | EXPLICIT_EVALUATOR_OR_PROJECTION_ONLY | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-7ae315036999 | LhsleftOperandIdentifier | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-bad79894e0c2 | LhsrghtOperandIdentifier | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-44cea96a6fed | RhsOperandIdentifier | entity-cache selected-criterion editor projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e3dbdee0ed35 | ShowValuesetLovFlag | entity-cache selected-criterion editor projection | EXPLICIT_EVALUATOR_OR_PROJECTION_ONLY | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-6910e5528318 | BindParamId | configured query bind parameter projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-5a5150c6c7b6 | QueryId | configured query bind parameter projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-eb7ff23e314b | AttributeId | configured query bind parameter projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-8935c12fd55d | BindParamName | configured query bind parameter projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-ae093dba73dd | ResultValueId | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-982960464794 | QueryId | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-b442ec4e518d | ResultId | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-31a141e63a3d | ResultValue | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-9313a906697d | AttributeReferenceId | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-7d3c8d14c978 | DateResultValue | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e6e38ccb64ab | NumberResultValue | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-56490a35bef1 | ValuesetStringValue | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-64f60317b485 | ValuesetDateValue | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-29dedf5b5c22 | ValuesetNumberValue | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-66394e38044d | DataTypeCode | configured query result assignment projection | PROPOSED_REQUIRES_LOGICAL_VALUE_QUALIFICATION | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_REQUIRES_LOGICAL_VALUE_QUALIFICATION | ["ASC", "DESC"] |
| AT-1e19380679f7 | ResultId1 | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-bd06cd94ab23 | SequenceNum | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-404a0e31eb4a | FlexValuesetId | configured query result assignment projection | PROPOSED_REQUIRES_LOGICAL_VALUE_QUALIFICATION | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_REQUIRES_LOGICAL_VALUE_QUALIFICATION | ["ASC", "DESC"] |
| AT-47c8c7b125cd | ResultType | configured query result assignment projection | PROPOSED_REQUIRES_LOGICAL_VALUE_QUALIFICATION | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_REQUIRES_LOGICAL_VALUE_QUALIFICATION | ["ASC", "DESC"] |
| AT-3896d145a922 | ResultUserName | configured query result assignment projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-951079e7d2c9 | StringResultValueTransient | configured query result assignment projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-d910e79fe19d | NumberResultValueTransient | configured query result assignment projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-cba062b31734 | DateResultValueTransient | configured query result assignment projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-07c5b355e213 | QueryId | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-9bab49ddcdd9 | QueryName | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-259648cb4c52 | EnabledFlag | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-5529beb15537 | SequenceNum | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-ccab4cf6567a | QueryUserName | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-57900e0a9e97 | QueryDesc | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-55cf3cf3c5d7 | QueryString | embedded rule-condition query projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-e59e6acdb53f | WhereClauseForUser | embedded rule-condition query projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-f38a5f0f8a95 | SelectStatement | embedded rule-condition query projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-56c4db9a80e1 | QueryGroupId | embedded rule-condition query projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-b254d24bb081 | EnabledFlagMeaning | embedded rule-condition query projection | NOT_PROPOSED_MODEL_NONQUERYABLE | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-a5530d567f8d | QueryResults | embedded rule-condition query projection | EXPLICIT_EVALUATOR_OR_PROJECTION_ONLY | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-330b6f061dd6 | ContingencyId | same-row flexfield facet | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-6194f3a26394 | _FLEX_ValidationDate | same-row flexfield facet | RUNTIME_SEGMENT_METADATA | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-81dd86ca7a29 | __FLEX_Context | same-row flexfield facet | RUNTIME_SEGMENT_METADATA | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-3c4472144b83 | _FLEX_NumOfSegments | same-row flexfield facet | RUNTIME_SEGMENT_METADATA | [] | NO_STATIC_PUBLIC_SORT | [] |
| AT-fa8646355d7d | ContingencyName | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-c100683ce422 | Description | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-9059c60f14ca | SetId | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-c9b419a36258 | RevenuePolicyId | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-35a10ccaf069 | PrimaryRemovalEvent | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-9e33b907247b | OptionalRemovalEvent | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-b718d426b596 | ExpirationDays | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-966c4a0b4e41 | StartDate | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-ca6ce77e446a | EndDate | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-72e6ae688107 | Attribute1 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-fbc23aa73904 | Attribute10 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-f0a2fdcfb1de | Attribute11 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-8803c0286d5c | Attribute12 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-01f1b994a81a | Attribute13 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-bf04b2366b27 | Attribute14 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-f616e178a848 | Attribute15 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-8608645b3929 | Attribute2 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e12a7ac89bb0 | Attribute3 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-5a0b0b906783 | Attribute4 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-fd90812852a3 | Attribute5 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-ed514c908e52 | Attribute6 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-c791b357469a | Attribute7 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-194ed29b28e3 | Attribute8 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-1d84ec2593b2 | Attribute9 | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-6139c13cd55c | AttributeCategory | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-6267a2da5eb9 | Comments | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-1fbabf512361 | ContingencyId | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-55fecb2b4a09 | CreatedBy | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-4bfe7350c395 | CreationDate | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-e781aa7b2c1e | LastUpdateDate | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-628518bbc8d1 | LastUpdateLogin | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-bf3c01879a57 | LastUpdatedBy | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-95c3107231a6 | ModuleId | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-7b9ae725ba81 | ObjectVersionNumber | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-f4debce192e2 | PolicyAttached | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-1f4d0b23e8a3 | AdditionalSeTypeCode | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-5701d981bce2 | AseFulfillmentDateTypeCode | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-af03d7eba906 | EnabledFlag | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-c5d0d81c1223 | InUseFlag | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between", "startsWith", "contains", "endsWith"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |
| AT-183490f95a83 | Priority | owned setup root projection | PROPOSED_STATIC_SCALAR_FILTER | ["eq", "ne", "in", "notIn", "isNull", "isNotNull", "gt", "ge", "lt", "le", "between"] | PROPOSED_SAME_SCALAR_ORDER | ["ASC", "DESC"] |

## Query Builder ownership and editing

See **Query Builder Behavior** in the workbook for the native branches and required inputs.

## Native design boundaries

| Aspect | Contract |
| --- | --- |
| All source candidates | All249 currently cataloged core projection kinds reconciled. This is not complete business-rule, adapter, authorization, lifecycle or shared setup design. |
| Open scope | [{"id": "SCOPE-NOTE-TARGET", "setup": "ORA_VRM_MANAGE_REVENUE_MANAGEMENT_NOTE_TYPES", "gap": "Captured task route does not specify fixed LookupType; preserve actual generic-BO target context and verify effective read scope. SeedApplicationId and create defaults do not establish a filter."}] |
| Static resolved question | [{"id": "SCOPE-MAPPING-VC", "contract_file": "framework-criteria-contracts-v14.json", "contract_id": "ADF14-SEQUENTIAL-VC", "remaining_boundary": "This describes ordinary applied names in inspected bundled classes. It is not execution evidence or a claim about the final SQL: mandatory criteria, base WHERE, view links, security, inherited state and caller context need separate closure. No source defect or row disclosure is asserted."}] |
| Relationship helper gap | ViewLinkDefImpl.getAssociationClause delegates generated clauses to AssociationEnd.getAssociationWhere. Entity-association/discriminator resolution for the two unequal endpoint arrays remains open; do not truncate or zip arrays. |
| Library labels | Framework and ApplCore library labels are preserved separately from the FPH27B enclosing label. Source inspection does not execute the product. |

## Authorization and read context

See **Auth Local Model v18** in the workbook for the native branches and required inputs.

## Read security design

| Section | Detailed source/proposed design |
| --- | --- |
| 1 | # 27B FPH read-security design v20  Eight new source contracts refine the actual consumer/route questions left by v19. Local full candidates only until publication and independent readback. Complete design remains incomplete.  Pinned enclosing source: FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261126.1200.S. Each archive/member source record retains its independent bundled platform label.  |
| 3 | Testing and evidence boundary  Fourteen source-derived test designs cover lookup flag/anonymity combinations and runtime value activation/failed-context cases. They have not run against Oracle. Selection/base restrictions, endpoint permission, parent identity, task grants and field authorization compose separately.  |
| 4 | Query-skill implementation consequence  Choose the source route, BO and context through the server registration. A client must not select a maintenance versus runtime-security mode or provide raw FinderContext, anonymous-user state, SQL or data-security predicates. Keep stored setup state browsing and eligible runtime LOV candidates as distinct registered operations. Missing required policy resolution must not silently become global access.  |
| 5 | Remaining full design scope  This closes specific static consumer/class-chain questions, not every task-specific security or business-rule path. Remaining work includes exact adapter activation for the task/BO graph, source row/reference/field decisions, applicable lifecycle/helper/attribute rules and110 referenced shared setup designs. Public/main remain verified v17 until later publication/readback.  |

## Validator stages

| ID | Source-qualified interpretation |
| --- | --- |
| VAL76-REGEX | Default regex validation returns raw true for null, otherwise compiles contextual pattern/flags and uses whole-input Matcher.matches. FIELDTYPE_REGEX_PATTERN/flags can override the declaration. Probe uses raw declared text; no backslash collapsing or intended-name inference. Inversion and activation remain separate. |
| VAL76-STRING-LITERAL | CompareValue is read as a string and set as RHS; a nonempty literal null string is not Java null. Null/empty LHS returns !inverse before the comparison; other nonempty String cases use the configured equality expression. No trim/case fold inferred. |
| VAL76-MANDATORY | JboMandatoryAttrValHelper validate methods return true and provide retained helper/message context. AttributeDefImpl stores it separately. Required-value enforcement is traced in JboMandatoryAttributesValidator: eligible entity/hint gates, converted storage value, zero-length-to-null, non-LOB check and isAll/message/aggregation behavior. Do not test the helper alone and call mandatory coverage complete. |
| VAL76-PRECISION | Context precision validation takes effective AttributeDef precision/scale. With scale-127, ordinary strings/non-LOBs use Java String.length rather than encoded bytes; BigDecimal and LOB branches differ. Database byte limits and conversion are separate. Cases condition precision150/String/non-LOB/scale-127 explicitly. |

## Reference and uniqueness semantics

| ID | Source-qualified interpretation |
| --- | --- |
| EX77-NULL | All three contextual existence implementations return raw true when the assembled value array is all null. The common helper returns false as soon as any component is nonnull. Empty strings and partially null tuples do not meet that bypass. This does not waive mandatory or other rules. |
| EX77-EO | Ordinary non-effective-dated EO lookup requires initialized source attributes/target definition and a transaction; it calls target EntityDef.findByAltKey(transaction, altKey, key, true, true) and returns whether an entity was returned. Missing prerequisites return false. Date-effective lookup takes a separate path. |
| EX77-VO | Ordinary non-effective-dated VO lookup calls findByAltKey(altKey, key, 1, false) and returns iterator.hasNext(). TargetAttributes and actual alternate-key initialization remain separate from merely observing this lookup call. |
| EX77-ACCESSOR | VO_USAGE requires an EntityImpl source. Its accessor can refresh based on changed triggers; prefetched candidates can be requalified against current bound-variable expressions and cache criteria. A prefetched key hit alone need not produce raw true. Bulk validateMany has not been qualified. |
| UK77-ERROR | JboUniqueKeyValidator.validateValue(Object) is a true-returning stub. The contextual entry dispatches to validateValue(Object, EntityImpl); that path can raise a uniqueness exception and otherwise returns true. A true Boolean alone is not a uniqueness-success oracle. |
| UK77-BRANCH | Attribute-level uniqueness skips lookup for an unchanged value when the attribute is not marked changed, and for a key containing null or a component whose toString() is empty. Entity-level invocation has different completeness/entity-level-only/logic-unit/group gates. These are path-specific source observations, not database uniqueness semantics. |
| EX77-ACTIVATION | The raw lookup result precedes the outer validator inverse/error handling and source activation guards. A declaration with OnCondition false must have an explicit skipped-invocation expectation; an artificially invoked raw stage does not prove UI reachability. |

## Read, edit and validation boundaries

* Preserve the full application/context/group/query identity for conditions. Treat the recursive criteria tree, current selected-criterion editor, query bind parameters, result assignments and same-row flexfield facet as distinct projections. An empty editor cache cannot establish that there are no persisted criteria. Resolve related results and translated labels with the authorized parent, language and effective-date context.
* On native Duplicate, verify each copied field against Imperative Rule Candidates!H1181, including removal/basis dates, set, policy and flexfields. Recheck the new name, priority and condition before save. Do not reuse a source rule's query identity.
* A typed read design requires server-authorized field descriptors, validated operators, typed bind values, stable row identity, deterministic tie-breakers and scoped continuation. Preserve the route's fixed source predicates and bind slots. Never use free-form expressions, client-supplied security context or a child sort as a root sort. Refuse unresolved join cardinality, null semantics, bind datatype conflicts and unsupported field/provider scope. Zero captured UI items establishes only absence in the workbook capture.
* Read a configured DFF through its qualified active context and segment datatype. Treat projection, filter, ordered comparison, lookup display and returned owner value as distinct capabilities. Check valueset security, date and language before claiming provider equivalence. Translation joins must retain the underlying identity and authorized language fallback.
* Context result names and bind names use their own whole-input identifier predicates. Keep ContextId/ResultName and ContextId/ResultUserName uniqueness independent. Persisted QueryName has its own identifier rule. A negative temporary import ID can put a hyphen in the staging alias; verify the remapped persisted identity before evaluating persisted-name expectations.
* A null FlexValuesetId skips the corresponding method validator by guard. A supplied missing result or incompatible type rejects. Accepted pairs are NUMBER/NUMBER, DATE/DATE and VARCHAR2/STRING for value set/result. This is separate from the condition compiler's explicit no-value-set requirement.
* The native SQL validator rejects a blank statement. Its typed null binds distinguish DATE, NUMBER and STRING. Only handled bind or execution SQL exceptions establish a false result. Other failures retain their own error path. Pure reads and offline task validation never invoke this validator.
* Distinguish a raw predicate, an activated validator, UI editability and the final transaction. Test create and update separately after invocation is established. Uniqueness assertions must identify the named key and error channel. The database constraint, entity-cache and pending/committed cases can have different evidence.
* Use independently scoped examples for mismatched parent identity, absent grant, absent or ambiguous lookup, empty collection, language/date changes, stale cursor and wrong-shaped input. Validate that refused reads disclose no restricted data and cause no writes, jobs or refresh. No private registry, draft API or source-only example establishes a runtime grant.

## Read design and verification examples

The server issues the authorized descriptor. Check the exact Receivables resource, stripe, action and permission matcher on the authenticated principal. A seeded duty grant or an implementation user's name alone cannot establish the grant. Preserve the task, enterprise, edition, language, authorized sets and applicable business units in the server context. Recheck child and reference scope at each traversal. Report unavailable or inaccessible targets without disclosing which check failed.

Keep query-group identifiers, source context, fixed predicates and internal bind slots out of customer filter input. Check declared versus consumed bind type and semantic identity before evaluating. For an authorized read apply typed field operators, the source view's base predicates and its finder behavior. A replacement criterion or FinderSkipWhere requires a separately established equivalent filter. Use committed rows from a fresh context; a current editor cache is insufficient. Keep nullable filters, stable tie-break order, pagination and collection expansion bound to the same authorized snapshot.

Use the captured recursive QUERY/GROUP parent and GROUP/ITEM child roles. Retain nesting, sibling order and conjunction. The native editor may initialize an ITEM with attribute/literal/EQUALS defaults, the left value-set flag N and conditional AND depending on child count. Native UI choices include typed literal, operand reference, case sensitivity and value-set specific branches. Inspecting a query must not create a criterion, reset the editor, initialize its dummy SELECT, or import a simplified replacement for an existing compound expression.

For translated labels retain source language, session language, fallback policy and stored code separately. A visible lookup meaning gives no write or traversal permission. Preserve value-set finder context, source predicates, active dates, language, current security and inherited restrictions. A zero-row scoped lookup can mean absent or inaccessible. A DFF metadata change invalidates a stale segment descriptor and any sort/filter assumptions attached to it.

Use the role-qualified field index to find the matched FSM column and native EO or VO. Check physical column evidence independently of the projected SQL alias. The default-false EntityUsage flags do not imply authorization or writeability. Inspect the named association direction and target key order before validating a reference. Use separate assertions for scalar projection, target existence, authorized expansion and editable list membership.

The noship workbook case index retains the worksheet coordinates and original expected result for historical test designs, validator predicates and reference branches. Only tests that execute against the skill count as adapter evidence. Native validator invocation, UI mode reachability, a live Oracle transaction and provider authorization each require independent evidence. For conditional predicates preserve whitespace, case and the distinction between Java null, an empty string and literal text. Treat the manual EBS example as outside this Fusion task.

## Qualification limits

Design Status marks the design incomplete. Thirteen QueryEO physical-column candidates remain unresolved. Treat default/override provider behavior, generated DFF datatypes, nested binds, authorization, date/language context and transaction visibility as unverified until qualified. The four reference key declarations have twelve conditional test designs and zero materialized Oracle fixtures in the workbook. No downstream ESS consumer or automatic refresh is qualified for this task. Preserve these limits in both releases.

## Detailed native contracts

### Query Builder Behavior

| Contract ID | Methods | Source finding | Read design |
| --- | --- | --- | --- |
| QB13-INIT | ["initializeContextForQueries", "setExpressionBuilderContext"] | initializeContextForQueries obtains context by natural name/application, selects its current row, searches QueryGroupName under that context and, when missing, creates/inserts a group, creates group attributes/results and commits. It may initialize default results. setExpressionBuilderContext calls this method; it selects or creates query rows, sets query names/user names/enabled flag, selects a criterion and updates/creates configured query results. | Forbidden as a read-only adapter path. Do not initialize missing query/group data or commit during a setup query. |
| QB13-CONTEXT | ["getContextRow"] | Reject QbUtils-empty application/context with FND_CMN_INVALID_ATTRB_API_SERV. Save current WHERE string, clear WHERE and params, apply CONTEXT_NAME=:1 AND APPLICATION_SHORT_NAME=:2, execute, getAllRowsInRange, restore old WHERE string and clear params, return first row or null. No local finally restores state on a thrown exception; prior parameter values are not restored. | Use this as evidence of name/application identity. Implement an independently scoped read source; do not blindly reuse this stateful helper or strip policy predicates. |
| QB13-CURRENT | ["setCurrentQueryCriteria"] | CurrentCriteriaVO is switched to QUERY_MODE_SCAN_ENTITY_ROWS and executed; selected criterion key is looked up with findByKey(limit1), then set current. The public List overload resolves selection through the query criterion tree and calls this private helper. | Treat CurrentCriteriaVO as an editor projection over the same criterion EO identity, not a reliable database search root. |
| QB13-TREE | ["createCriteriaGroup", "createCriteriaItem", "getCriteriaIterator", "getChildCriteriaIterator"] | Creation paths set ParentType QUERY and ParentId=current QueryId for top-level rows; nested rows use ParentType GROUP and ParentId=parent CriteriaId. CriteriaType is GROUP or ITEM. XML query-to-criteria link maps QueryId->ParentId; recursive criterion link maps CriteriaId->ParentId. The inspected row getters simply return getAttributeInternal accessors and add no explicit discriminator WHERE clause. | Represent typed recursive parentage and retain CriteriaType/ParentType. For a proposed explicit tree adapter, document QUERY versus GROUP guards separately from what the raw XML/getters enforce. Handle malformed/unattachable rows explicitly instead of inventing a flat QueryId column, truncating traversal or discarding them silently. |
| QB13-EVALUATION | ["executeRules"] | The active implementation requires RULE context, initializes the context with group name, binds test input values, calls contextRow.executeRules, clears the result VO cache and creates result-name/value rows. SQLException is wrapped in JboException. An older SOAP-proxy implementation remains commented out and is not treated as the active call path. | RuleEngineResultVO is nonpersistent evaluation output, not a stored setup entity. Exclude rule evaluation from a read-only setup query; return registered setup metadata and configured rules without executing them. |
| QB13-CREATE-DEFAULTS | ["createNewQuery", "createCriteriaItem", "createCriteriaGroup"] | Query creation sets EnabledFlag YES=Y and SelectStatement exact select * from dual, and creates result assignments from group-result definitions. Criteria-item creation sets CriteriaType ITEM, LeftHandExpType ATTRIBUTE, LhsleftOperandVsFlag N, RhsOperandType LITERAL, OperatorCode EQUALS and the selected typed parent. Group creation sets CriteriaType GROUP and its typed parent. Both set ConjunctionOperator AND only when the inspected childIterator.getAllRowsInRange().length>1 guard passes. | Document these as mutation defaults/guards; omitted read filters do not adopt these values and reads do not create or execute the default statement. |

### QB Getter Rules v55

| Rule | Title | Attributes | Source fact | Design requirement |
| --- | --- | --- | --- | --- |
| QB55-R01 | Context controls three group flags | ["UseDefaultResultFlag", "IsDefaultResultReqFlag", "MultiRuleResultFlag"] | QueryGroupVORowImpl compares UseContextMetadata with QbModelConstants.YES (Y), case-sensitively via String.equals. If equal, flags are read from ContextVORowImpl.UseDefaultFlag/IsDefaultRequiredFlag/MultiRuleResultFlag respectively. Otherwise the getter reads its own internal flag slot. | Output, filter and sort must follow the same branch. Null/lowercase/whitespace flag values do not take the Y branch. Do not add case folding or fallback to the own flag when the selected parent flag is null. |
| QB55-R02 | Missing selected parent has no explicit fallback | ["UseDefaultResultFlag", "IsDefaultResultReqFlag", "MultiRuleResultFlag"] | The Y branch casts getContext() and directly calls its getter. There is no explicit null guard or own-slot fallback in these methods. Context is a reversed ViewLinkAccessor to ContextVO. | Qualify association resolution and exception behavior in create/update and persisted states. Do not invent null-safe coalesce semantics; a null context can cause a dereference failure if the branch executes. |
| QB55-R03 | Data type comes through the result EO | ["DataTypeCode"] | QueryResultVORowImpl.getDataTypeCode delegates to QueryResultEOImpl. The EO returns ContextResult.DataTypeCode when that association is nonnull; otherwise it returns STRING. The VO declarative attribute maps to ContextResultEO.DataTypeCode and its persisted query uses an inner join on ResultId. | Distinguish current in-memory association state from persisted joined rows. Do not claim the STRING fallback creates additional persisted search results or replaces a null DataTypeCode on an existing context result. |
| QB55-R04 | Value-set ID fallback | ["FlexValuesetId"] | The UI getter first reads its FLEXVALUESETID internal slot. Only if null does it call QueryResultEO.getContextResult().getFlexValuesetId(). This fallback has no explicit null-context guard. | Preserve own-slot precedence, including any nonnull value. A null fallback result stays null; no default ID is supplied. Qualify row/EO association and failure behavior before substituting SQL COALESCE. |
| QB55-R05 | Result type is transformed | ["ResultType"] | QueryResultEO.getResultType returns a non-VALUESET context type unchanged, including null. For VALUESET, it calls QbUtils.getValueSetValidationType. Validation type INDEP or TABLE returns VALUESET; any other returned type, including null, returns LITERAL. If no context result is found it returns null. | Use the exposed logical type for output, predicates and sorting. Raw ContextResultEO.RESULT_TYPE alone cannot implement all branches. Do not report a metadata VALUESET as a getter VALUESET for every validation type. |
| QB55-R06 | Validation-type helper semantics | ["ResultType"] | getValueSetValidationType skips findByKey for null valuesetId and returns null. Otherwise it calls rowSet.findByKey(Key(valuesetId),1); first row ValidationType is returned, or null if no rows. No rowSet null guard or catch is present. | Record null/no-match as distinct from a helper exception. The caller maps returned null to LITERAL only on the VALUESET branch; an exception is not the same result. |
| QB55-R07 | Result-type recovery path requires qualification | ["ResultType"] | When ContextResult association is null, the EO queries ContextResultVVO.findByKey(Key(ResultId),1) and casts rows[0] to ContextResultEOImpl. Captured VVO declares OAViewRowImpl. Even after assigning a local contextResult, the VALUESET branch re-reads this.getContextResult() for the helper arguments. | Do not silently repair or normalize this source path in a business-rule contract. Validate actual returned row type, association state and failure reachability. The declarations raise a source question, not a confirmed runtime defect. |
| QB55-R08 | Setter slots do not define getter semantics | ["DataTypeCode", "FlexValuesetId", "ResultType", "UseDefaultResultFlag", "IsDefaultResultReqFlag", "MultiRuleResultFlag"] | The captured setters assign their attribute internal slots; computed getters can delegate to another EO or parent context. A setter assignment alone does not establish the next getter value. | Test create/update edit state and refresh behavior independently of committed-source projection. Preserve existing validation, authorization and mode restrictions; the read proposal is not a write contract. |

### Native Rule Test Design

| Test ID | Rule ID | Controlled fixture and expected method-level assertion |
| --- | --- | --- |
| NR-c1cec17a8a46-POS | NR-c1cec17a8a46 | Existing referenced value set with ValueDataType=VARCHAR2 and owner DataTypeCode=STRING: true. |
| NR-c1cec17a8a46-NEG | NR-c1cec17a8a46 | Existing value set NUMBER paired with owner DATE: false; missing key: false. |
| NR-e537464dc0f8-POS | NR-e537464dc0f8 | Controlled supported harness, SelectStatement=select 1 from dual and no binds: successful execution path returns true. |
| NR-e537464dc0f8-NEG | NR-e537464dc0f8 | Blank or whitespace-only statement: false. Controlled execute-stage SQLException: false. |

### Reference Validation Guide

| Topic | Reference and uniqueness validation design |
| --- | --- |
| Scope | VRM primary setups only. Shared reference-provider metadata supports existing rules; no new primary setup workbook. |
| Coverage | {"contracts": 4, "conditional_branches": 12, "concrete_database_fixtures": 0, "Oracle_execution": false} |
| How to read | Reference Contracts retains association ends or accessor/provider declarations, criteria and binds. Reference Branch Cases contains conditional stage outcomes, not instantiated database cases. Existing Predicate Cases and counts remain unchanged. |
| Key mapping boundary | Reference Key Mapping supersedes the earlier all-pending EO key-order boundary.38 of39 EO references in the master have a source-derived declared primary-key mapping through the default initializer. One direction/owner/key mismatch remains explicit.17 VO/accessor effective key selections remain pending. These are static design results, not runtime fixture execution. |
| Mandatory boundary | An all-null reference key can pass the contextual existence stage. Mandatory validation and final save acceptance remain separate. |
| Mode and activation | Design create and update separately after editability/invocation qualification. Source conditions, including literal false, may prevent dispatch. A forced stage test does not prove UI reachability. |
| Uniqueness assertion | Assert the exact key and error channel. A true Boolean does not prove uniqueness success; a generic save failure does not prove the intended key rejected. |
| Fixture ownership | Allocate test-owned row handles and resolve values after setup. Isolate other constraints. Cleanup must preserve pre-existing setup and restore changed state. Fixtures, effective mapping, security and pending/committed visibility remain design work. |
| Read query boundary | Write validation is not automatically a stored-value read filter. No query, ESS submission or commit authorization is added. |
| Remaining | ["Resolve effective association/provider alternate-key initialization and ordered mapping", "Materialize test-owned create/update fixtures with exact values, setup/cleanup, security/binds, pending/committed visibility and expected named errors", "Complete uniqueness moved-to-attribute/cache/DDL/concurrency path qualification", "Retain all prior completion audit gaps; 168 conditional reference branches do not close the 499 rules without concrete stage vectors"] |
| This workbook key coverage | {"EO_rules": 4, "declared_mappings": 4, "qualification_mismatches": 0, "VO_accessor_key_selections_pending": 0} |
| Key initialization evidence | {"design": "reference-key-mapping-design-v78.json", "label": "FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261127.1200.S", "framework_sources": [{"path": "test-framework-source-v77.json", "sha256": "3fa87b476daea8118e73528aec5af661433505e470c4871f7ab54c299edd4f8b"}, {"path": "test-framework-source-v78.json", "sha256": "6bf9af8a156b6cc593e503e826d3a6ae667dda3d30a5b20ff9f3b725cbc76414"}, {"path": "test-framework-source-v78-keys.json", "sha256": "e2520f33c6b3b43200993301a7aa87e2db5a07cbb20b20a8aa407ccdcfebdf68"}, {"path": "test-framework-source-v78-end.json", "sha256": "c0eda21cd1898edd6db40690320e8903bf80cf61c2b5c35eb946c41b186f5b05"}]} |

### Reference Key Mapping

| Rule ID | Direction branch | Target primary key order |
| --- | --- | --- |
| NR-3ac06d3bd148 | non-Reverse; target source end | ["QueryId"] |
| NR-11c2f025ed37 | non-Reverse; target source end | ["AttributeId"] |
| NR-1027ebf504bd | non-Reverse; target source end | ["ResultId"] |
| NR-7b8a2ac81dfd | non-Reverse; target source end | ["AttributeReferenceId"] |

### Reference Branch Cases

| Rule ID | Family | Specified stage input | Controlled lookup outcome | Raw Boolean | Outer result if invoked |
| --- | --- | --- | --- | --- | --- |
| NR-3ac06d3bd148 | all-null assembled key | Every assembled component is Java null | Must not be reached after successful initialization | True | ACCEPT |
| NR-3ac06d3bd148 | qualified matching target | A normalized nonnull key in the initialized runtime key order | One matching target returned; for VO_USAGE all current bind/cache criteria also qualify | True | ACCEPT |
| NR-3ac06d3bd148 | qualified target absent | A normalized nonnull key in the initialized runtime key order | No matching target returned under the same criteria/security/context | False | REJECT |
| NR-11c2f025ed37 | all-null assembled key | Every assembled component is Java null | Must not be reached after successful initialization | True | ACCEPT |
| NR-11c2f025ed37 | qualified matching target | A normalized nonnull key in the initialized runtime key order | One matching target returned; for VO_USAGE all current bind/cache criteria also qualify | True | ACCEPT |
| NR-11c2f025ed37 | qualified target absent | A normalized nonnull key in the initialized runtime key order | No matching target returned under the same criteria/security/context | False | REJECT |
| NR-1027ebf504bd | all-null assembled key | Every assembled component is Java null | Must not be reached after successful initialization | True | ACCEPT |
| NR-1027ebf504bd | qualified matching target | A normalized nonnull key in the initialized runtime key order | One matching target returned; for VO_USAGE all current bind/cache criteria also qualify | True | ACCEPT |
| NR-1027ebf504bd | qualified target absent | A normalized nonnull key in the initialized runtime key order | No matching target returned under the same criteria/security/context | False | REJECT |
| NR-7b8a2ac81dfd | all-null assembled key | Every assembled component is Java null | Must not be reached after successful initialization | True | ACCEPT |
| NR-7b8a2ac81dfd | qualified matching target | A normalized nonnull key in the initialized runtime key order | One matching target returned; for VO_USAGE all current bind/cache criteria also qualify | True | ACCEPT |
| NR-7b8a2ac81dfd | qualified target absent | A normalized nonnull key in the initialized runtime key order | No matching target returned under the same criteria/security/context | False | REJECT |

### Predicate Cases

| Case ID | Family | Specified stage value | Expected local validator result |
| --- | --- | --- | --- |
| RT75-d29819a8c1a8-01 | declared member | GROUP | ACCEPT |
| RT75-d29819a8c1a8-02 | declared member | ITEM | ACCEPT |
| RT75-d29819a8c1a8-03 | outside domain | __OUTSIDE_DECLARED_LIST__ | REJECT |
| RT75-d29819a8c1a8-04 | leading whitespace |  GROUP | REJECT |
| RT75-d29819a8c1a8-05 | trailing whitespace | GROUP  | REJECT |
| RT75-d29819a8c1a8-06 | case boundary | group | REJECT |
| RT75-931df7b5eccb-01 | declared member | QUERY | ACCEPT |
| RT75-931df7b5eccb-02 | declared member | GROUP | ACCEPT |
| RT75-931df7b5eccb-03 | outside domain | __OUTSIDE_DECLARED_LIST__ | REJECT |
| RT75-931df7b5eccb-04 | leading whitespace |  QUERY | REJECT |
| RT75-931df7b5eccb-05 | trailing whitespace | QUERY  | REJECT |
| RT75-931df7b5eccb-06 | case boundary | query | REJECT |
| RT75-f3c289fc4206-01 | declared member | NUMBER | ACCEPT |
| RT75-f3c289fc4206-02 | declared member | DATE | ACCEPT |
| RT75-f3c289fc4206-03 | declared member | STRING | ACCEPT |
| RT75-f3c289fc4206-04 | outside domain | __OUTSIDE_DECLARED_LIST__ | REJECT |
| RT75-f3c289fc4206-05 | leading whitespace |  NUMBER | REJECT |
| RT75-f3c289fc4206-06 | trailing whitespace | NUMBER  | REJECT |
| RT75-f3c289fc4206-07 | case boundary | number | REJECT |
| RT75-3a0e3982bb27-01 | declared member | NUMBER | ACCEPT |
| RT75-3a0e3982bb27-02 | declared member | DATE | ACCEPT |
| RT75-3a0e3982bb27-03 | declared member | STRING | ACCEPT |
| RT75-3a0e3982bb27-04 | outside domain | __OUTSIDE_DECLARED_LIST__ | REJECT |
| RT75-3a0e3982bb27-05 | leading whitespace |  NUMBER | REJECT |
| RT75-3a0e3982bb27-06 | trailing whitespace | NUMBER  | REJECT |
| RT75-3a0e3982bb27-07 | case boundary | number | REJECT |
| RT75-020af87f5bfd-01 | below threshold | -1 | REJECT |
| RT75-020af87f5bfd-02 | at threshold | 0 | REJECT |
| RT75-020af87f5bfd-03 | above threshold | 1 | ACCEPT |
| RT75-36ef4dc86ac7-01 | below threshold | -1 | REJECT |
| RT75-36ef4dc86ac7-02 | at threshold | 0 | REJECT |
| RT75-36ef4dc86ac7-03 | above threshold | 1 | ACCEPT |
| RT76-5f494db3ea03-01 | single letter | A | ACCEPT |
| RT76-5f494db3ea03-02 | ASCII identifier | ABC_1 | ACCEPT |
| RT76-5f494db3ea03-03 | mixed case | abc1 | ACCEPT |
| RT76-5f494db3ea03-04 | leading underscore | _A | ACCEPT |
| RT76-5f494db3ea03-05 | digit first | 1A | ACCEPT |
| RT76-5f494db3ea03-06 | embedded double underscore | A__B | ACCEPT |
| RT76-5f494db3ea03-07 | trailing underscore | A_ | ACCEPT |
| RT76-5f494db3ea03-08 | hyphen | A-B | REJECT |
| RT76-5f494db3ea03-09 | qualified name | oracle.apps.X | REJECT |
| RT76-5f494db3ea03-10 | dollar identifier | $X | REJECT |
| RT76-5f494db3ea03-11 | literal backslash | A\w | REJECT |
| RT76-5f494db3ea03-12 | leading whitespace |  A | REJECT |
| RT76-5f494db3ea03-13 | trailing whitespace | A  | REJECT |
| RT76-5f494db3ea03-14 | accented letter | éA | REJECT |
| RT76-5f494db3ea03-15 | supplementary character | 😀 | REJECT |
| RT76-5f494db3ea03-16 | newline | A B | REJECT |
| RT76-5f494db3ea03-17 | reserved prefix only | ORA_ | ACCEPT |
| RT76-5f494db3ea03-18 | reserved prefix letters | ORA_ABC | ACCEPT |
| RT76-5f494db3ea03-19 | reserved prefix lowercase | ora_abc | ACCEPT |
| RT76-5f494db3ea03-20 | reserved prefix s | ORA_s | ACCEPT |
| RT76-5f494db3ea03-21 | reserved prefix S | ORA_S | ACCEPT |
| RT76-5f494db3ea03-22 | empty string | <EMPTY STRING> | REJECT |
| RT76-5f494db3ea03-23 | null value | <NULL> | ACCEPT |
| RT76-fb48d5fe698e-01 | single letter | A | ACCEPT |
| RT76-fb48d5fe698e-02 | ASCII identifier | ABC_1 | ACCEPT |
| RT76-fb48d5fe698e-03 | mixed case | abc1 | ACCEPT |
| RT76-fb48d5fe698e-04 | leading underscore | _A | ACCEPT |
| RT76-fb48d5fe698e-05 | digit first | 1A | ACCEPT |
| RT76-fb48d5fe698e-06 | embedded double underscore | A__B | ACCEPT |
| RT76-fb48d5fe698e-07 | trailing underscore | A_ | ACCEPT |
| RT76-fb48d5fe698e-08 | hyphen | A-B | REJECT |
| RT76-fb48d5fe698e-09 | qualified name | oracle.apps.X | REJECT |
| RT76-fb48d5fe698e-10 | dollar identifier | $X | REJECT |
| RT76-fb48d5fe698e-11 | literal backslash | A\w | REJECT |
| RT76-fb48d5fe698e-12 | leading whitespace |  A | REJECT |
| RT76-fb48d5fe698e-13 | trailing whitespace | A  | REJECT |
| RT76-fb48d5fe698e-14 | accented letter | éA | REJECT |
| RT76-fb48d5fe698e-15 | supplementary character | 😀 | REJECT |
| RT76-fb48d5fe698e-16 | newline | A B | REJECT |
| RT76-fb48d5fe698e-17 | reserved prefix only | ORA_ | ACCEPT |
| RT76-fb48d5fe698e-18 | reserved prefix letters | ORA_ABC | ACCEPT |
| RT76-fb48d5fe698e-19 | reserved prefix lowercase | ora_abc | ACCEPT |
| RT76-fb48d5fe698e-20 | reserved prefix s | ORA_s | ACCEPT |
| RT76-fb48d5fe698e-21 | reserved prefix S | ORA_S | ACCEPT |
| RT76-fb48d5fe698e-22 | empty string | <EMPTY STRING> | REJECT |
| RT76-fb48d5fe698e-23 | null value | <NULL> | ACCEPT |
| RT76-92fc95b8cd2e-01 | single letter | A | ACCEPT |
| RT76-92fc95b8cd2e-02 | ASCII identifier | ABC_1 | ACCEPT |
| RT76-92fc95b8cd2e-03 | mixed case | abc1 | ACCEPT |
| RT76-92fc95b8cd2e-04 | leading underscore | _A | ACCEPT |
| RT76-92fc95b8cd2e-05 | digit first | 1A | ACCEPT |
| RT76-92fc95b8cd2e-06 | embedded double underscore | A__B | ACCEPT |
| RT76-92fc95b8cd2e-07 | trailing underscore | A_ | ACCEPT |
| RT76-92fc95b8cd2e-08 | hyphen | A-B | REJECT |
| RT76-92fc95b8cd2e-09 | qualified name | oracle.apps.X | REJECT |
| RT76-92fc95b8cd2e-10 | dollar identifier | $X | REJECT |
| RT76-92fc95b8cd2e-11 | literal backslash | A\w | REJECT |
| RT76-92fc95b8cd2e-12 | leading whitespace |  A | REJECT |
| RT76-92fc95b8cd2e-13 | trailing whitespace | A  | REJECT |
| RT76-92fc95b8cd2e-14 | accented letter | éA | REJECT |
| RT76-92fc95b8cd2e-15 | supplementary character | 😀 | REJECT |
| RT76-92fc95b8cd2e-16 | newline | A B | REJECT |
| RT76-92fc95b8cd2e-17 | reserved prefix only | ORA_ | ACCEPT |
| RT76-92fc95b8cd2e-18 | reserved prefix letters | ORA_ABC | ACCEPT |
| RT76-92fc95b8cd2e-19 | reserved prefix lowercase | ora_abc | ACCEPT |
| RT76-92fc95b8cd2e-20 | reserved prefix s | ORA_s | ACCEPT |
| RT76-92fc95b8cd2e-21 | reserved prefix S | ORA_S | ACCEPT |
| RT76-92fc95b8cd2e-22 | empty string | <EMPTY STRING> | REJECT |
| RT76-92fc95b8cd2e-23 | null value | <NULL> | ACCEPT |
