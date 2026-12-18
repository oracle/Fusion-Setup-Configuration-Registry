# Descriptive flexfields

Only the slots already exposed in the workflow object dictionaries can be used in rule conditions. Numbered slots do not have universal business meanings. A customer label such as Region or Risk Level must be resolved to the deployed product flexfield, context and storage column before selecting the corresponding SRC attribute.

## Product registrations

| Flexfield code | Product display name | Purpose | Owning table | Context column | Segment storage columns |
| --- | --- | --- | --- | --- | --- |
| EXM_EXPENSES | Expenses | Fields for expense details. | EXM_EXPENSES | ATTRIBUTE_CATEGORY | ATTRIBUTE_CHAR1, ATTRIBUTE_CHAR10, ATTRIBUTE_CHAR11, ATTRIBUTE_CHAR12, ATTRIBUTE_CHAR13, ATTRIBUTE_CHAR14, ATTRIBUTE_CHAR15, ATTRIBUTE_CHAR2, ATTRIBUTE_CHAR3, ATTRIBUTE_CHAR4, ATTRIBUTE_CHAR5, ATTRIBUTE_CHAR6, ATTRIBUTE_CHAR7, ATTRIBUTE_CHAR8, ATTRIBUTE_CHAR9, ATTRIBUTE_DATE1, ATTRIBUTE_DATE2, ATTRIBUTE_DATE3, ATTRIBUTE_DATE4, ATTRIBUTE_DATE5, ATTRIBUTE_DATETIME1, ATTRIBUTE_DATETIME2, ATTRIBUTE_NUMBER1, ATTRIBUTE_NUMBER2, ATTRIBUTE_NUMBER3, ATTRIBUTE_NUMBER4, ATTRIBUTE_NUMBER5 |
| EXM_EXPENSE_ATTENDEES | Expense Attendees | Fields for expense attendees. | EXM_EXPENSE_ATTENDEES | ATTRIBUTE_CATEGORY | ATTRIBUTE_CHAR1, ATTRIBUTE_CHAR10, ATTRIBUTE_CHAR11, ATTRIBUTE_CHAR12, ATTRIBUTE_CHAR13, ATTRIBUTE_CHAR14, ATTRIBUTE_CHAR15, ATTRIBUTE_CHAR2, ATTRIBUTE_CHAR3, ATTRIBUTE_CHAR4, ATTRIBUTE_CHAR5, ATTRIBUTE_CHAR6, ATTRIBUTE_CHAR7, ATTRIBUTE_CHAR8, ATTRIBUTE_CHAR9, ATTRIBUTE_DATE1, ATTRIBUTE_DATE2, ATTRIBUTE_DATE3, ATTRIBUTE_DATE4, ATTRIBUTE_DATE5, ATTRIBUTE_DATETIME1, ATTRIBUTE_DATETIME2, ATTRIBUTE_NUMBER1, ATTRIBUTE_NUMBER2, ATTRIBUTE_NUMBER3, ATTRIBUTE_NUMBER4, ATTRIBUTE_NUMBER5 |

## Global segments and contexts

A global segment is available independently of a context choice. A context-sensitive segment has meaning only in its selected context. The context selector itself is not a business segment. GLOBAL_ATTRIBUTE columns used by localization are a different concept from global segments of a descriptive flexfield; resolve the installed localization/context before using them. The numbered storage slots above do not assign seeded business labels to customer segments.

For every customer customization:

1. Read the deployed definition in Manage Descriptive Flexfields or the approved metadata retrieval facility for the target environment. Select the exact application and flexfield code.
2. Retrieve enabled global and context-sensitive segments, context codes, segment codes, display labels, storage columns, types, value sets and deployment status.
3. Map the storage column through the product runtime attribute to the exact SRC object/attribute binding and spreadsheet display label. Match object, context and type together; matching the slot number alone is insufficient.
4. Resolve value-set display values to stored values where required. Add a context predicate for a context-sensitive condition.
5. Validate against a transaction carrying a known segment value in that context. Re-resolve the mapping after a customization or migration.

Keep an unresolved segment out of the generated workbook and identify the missing context or mapping. Do not invent custom segment meanings or extend the template by adding hidden columns.
