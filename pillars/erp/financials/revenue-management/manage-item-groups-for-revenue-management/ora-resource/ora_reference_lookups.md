# Item Groups Reference lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Contract | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- |
| resolve_item_group_inventory_reference | A membership references an inventory item | OrganizationCode and ItemNumber | The FSM importer resolves the organization first and then looks up the item within that organization. A routed pre-import resolver is required for a new reference. | Exactly one organization and one item in that organization | Retain the portable codes. Fusion derives the internal identifiers. | Stop. Ask for the exact organization and item or evidence of a supported resolver. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| IG.LOOKUP | decision | 20 | reference_lookup | resolved->IG.READINESS;not_required->IG.READINESS;missing->RETURN_ISSUES | IG.INPUT | stop | A request has passed input validation |
