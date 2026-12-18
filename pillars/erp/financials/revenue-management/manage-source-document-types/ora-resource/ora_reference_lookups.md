# Manage Source Document Types Reference lookups

## Local Lookups

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- |
| resolve_source_document_type | Existing type or child requested | Name | Read scoped current export | One exact Name with consistent DocumentTypeCode | Target-local DocumentTypeId for child comparison | Stop and clarify the parent |

## Live Lookups

Default revenue rule edits require a qualified resolver. The 26.10 import service constructs ruleAltKey but looks up setCode and reads RuleId from the set row. Hold edits involving this reference.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SDT.LOOKUP | decision | 20 | reference_lookup | resolved->SDT.READY;missing->RETURN_ISSUES | SDT.INPUT | stop | After input validation |
