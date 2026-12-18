# Standalone sales pool exclusion rules — reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- |
| match_export_context | Inspecting a rule hierarchy | ApplicationId and ContextName from the root and parent-qualified child columns | Read the same-task current export. Follow QueryGroupName from the query to the group within the matched context. | Require one matching parent at each populated level. Package links establish topology only. | Report matched context and group for review. | Return the missing or ambiguous level. Leave the candidate unbuilt. |

No live resolver is qualified for Setid, value-set codes, operators, or customer-specific attribute values.

## Workbook guidance

Use the **Query Owner Correlation** row in [the design contracts](../references/design-contracts.json). Resolve application short name `VRM`, context `VRM_AUTO_EXCLUSION_RULES`, and group `Auto Exclusion Rules`. Verify any numeric application identifier against the target export. The proposed read root is the authorized QueryId inside that group. Other contexts, similarly named queries and editor projections are outside that identity.

Follow the ordered mappings in **Reference Key Mapping** for QueryId, AttributeId, ResultId, AttributeReferenceId and EntityReferenceId. Apply the guard and provider branch in **Reference Contracts** before interpreting existence. An all-null assembled key has a raw true result on the documented contextual paths. Keep provider lookup, outer validator result and transaction outcome separate. For NR-73f9d151a941 the effective VO_USAGE key and trigger order remain open.
