# Descriptive flexfields

Only the slots already exposed in the workflow object dictionaries can be used in rule conditions. Numbered slots do not have universal business meanings. A customer label such as Region or Risk Level must be resolved to the deployed product flexfield, context and storage column before selecting the corresponding SRC attribute.

## Product registrations

| Flexfield code | Product display name | Purpose | Owning table | Context column | Segment storage columns |
| --- | --- | --- | --- | --- | --- |
| PJC_LD_SCH_TARGET_LINES_DFF | Labor Distribution Rules Descriptive Flexfield | Fields for additional information about Labor Schedule Distribution Rules | PJC_LD_SCH_TARGET_LINES | ATTRIBUTE_CATEGORY | ATTRIBUTE1, ATTRIBUTE10, ATTRIBUTE11, ATTRIBUTE12, ATTRIBUTE13, ATTRIBUTE14, ATTRIBUTE15, ATTRIBUTE16, ATTRIBUTE17, ATTRIBUTE18, ATTRIBUTE19, ATTRIBUTE2, ATTRIBUTE20, ATTRIBUTE3, ATTRIBUTE4, ATTRIBUTE5, ATTRIBUTE6, ATTRIBUTE7, ATTRIBUTE8, ATTRIBUTE9, ATTRIBUTE_DATE1, ATTRIBUTE_DATE10, ATTRIBUTE_DATE2, ATTRIBUTE_DATE3, ATTRIBUTE_DATE4, ATTRIBUTE_DATE5, ATTRIBUTE_DATE6, ATTRIBUTE_DATE7, ATTRIBUTE_DATE8, ATTRIBUTE_DATE9, ATTRIBUTE_NUMBER1, ATTRIBUTE_NUMBER10, ATTRIBUTE_NUMBER2, ATTRIBUTE_NUMBER3, ATTRIBUTE_NUMBER4, ATTRIBUTE_NUMBER5, ATTRIBUTE_NUMBER6, ATTRIBUTE_NUMBER7, ATTRIBUTE_NUMBER8, ATTRIBUTE_NUMBER9, ATTRIBUTE_TIMESTAMP1, ATTRIBUTE_TIMESTAMP10, ATTRIBUTE_TIMESTAMP2, ATTRIBUTE_TIMESTAMP3, ATTRIBUTE_TIMESTAMP4, ATTRIBUTE_TIMESTAMP5, ATTRIBUTE_TIMESTAMP6, ATTRIBUTE_TIMESTAMP7, ATTRIBUTE_TIMESTAMP8, ATTRIBUTE_TIMESTAMP9 |
| PER_ASG_DF | Assignment Attributes | The Assignment Attributes | PER_ALL_ASSIGNMENTS_M | ASS_ATTRIBUTE_CATEGORY | ASS_ATTRIBUTE1–ASS_ATTRIBUTE50; ASS_ATTRIBUTE_DATE1–ASS_ATTRIBUTE_DATE15; ASS_ATTRIBUTE_NUMBER1–ASS_ATTRIBUTE_NUMBER20 |
| PER_ASG_LEG_DDF | Legislative Assignment Attributes | The Legislative Assignment Attributes | PER_ALL_ASSIGNMENTS_M | ASG_INFORMATION_CATEGORY | ASG_INFORMATION1–ASG_INFORMATION50; ASG_INFORMATION_DATE1–ASG_INFORMATION_DATE15; ASG_INFORMATION_NUMBER1–ASG_INFORMATION_NUMBER20 |

## Global segments and contexts

A global segment is available independently of a context choice. A context-sensitive segment has meaning only in its selected context. The context selector itself is not a business segment. GLOBAL_ATTRIBUTE columns used by localization are a different concept from global segments of a descriptive flexfield; resolve the installed localization/context before using them. The numbered storage slots above do not assign seeded business labels to customer segments.

For every customer customization:

1. Read the deployed definition in Manage Descriptive Flexfields or the approved metadata retrieval facility for the target environment. Select the exact application and flexfield code.
2. Retrieve enabled global and context-sensitive segments, context codes, segment codes, display labels, storage columns, types, value sets and deployment status.
3. Map the storage column through the product runtime attribute to the exact SRC object/attribute binding and spreadsheet display label. Match object, context and type together; matching the slot number alone is insufficient.
4. Resolve value-set display values to stored values where required. Add a context predicate for a context-sensitive condition.
5. Validate against a transaction carrying a known segment value in that context. Re-resolve the mapping after a customization or migration.

Keep an unresolved segment out of the generated workbook and identify the missing context or mapping. Do not invent custom segment meanings or extend the template by adding hidden columns.

Rule Attribute and assignment-information fields can be populated by product/customer derivation mappings. Their names alone do not establish that they are DFF segments. Resolve that population mapping separately from PJC_LD_SCH_TARGET_LINES_DFF.
## Person Assignment information attribute mapping

The PersonAssignment SRC attributes below belong to the Legislative Assignment Attributes flexfield, `PER_ASG_LEG_DDF`, on `PER_ALL_ASSIGNMENTS_M`. Its context column is `ASG_INFORMATION_CATEGORY`.

PersonAssignmentSrcVO exposes `AssInformation*` names matching the SRC registration and runtime configuration. The backing database columns use the `ASG_INFORMATION*` names.

| SRC attribute / VO attribute | Database column on PER_ALL_ASSIGNMENTS_M | Number range |
| --- | --- | --- |
| `AssInformationN` | `ASG_INFORMATIONN` | N = 1–50 |
| `AssInformationDateN` | `ASG_INFORMATION_DATEN` | N = 1–15 |
| `AssInformationNumberN` | `ASG_INFORMATION_NUMBERN` | N = 1–20 |

Each numbered attribute maps to the column with the same number. For example, `AssInformation1` maps to `ASG_INFORMATION1`, `AssInformationDate1` maps to `ASG_INFORMATION_DATE1`, and `AssInformationNumber1` maps to `ASG_INFORMATION_NUMBER1`. These ranges cover all 85 assignment-information attributes.
