# Resolve profile references

Match the dimension assignment by name. Resolve a flexfield instance with the application, flexfield code and instance code together. For assignments, use the category to select the reference: item and organization, item group, memo line and set, or performance obligation template. For price assignments, verify the parent assignment and referenced effective periods. Record the exact input and match count. Request clarification on zero or multiple matches.

The reviewed FmvProfileServiceAMImpl.java resolves these references during import. Use approved baseline or reference evidence for planning. An executable lookup endpoint remains unqualified.

### Workbook behavior and evidence boundaries

Import Key Rules v43, row 9, gives the assignment entity key as TemplateId, ItemType, ItemTypeId and FromPeriodId. The price-assignment key uses TemplateId, ItemType, ItemTypeId, SegmentCode and PricingBandHdrId. SSP Import Rules v39, rows 15–17, describes an intermediate assignment map that omits FromPeriodId. Two periods can therefore resolve to the same map entry. Hold an ambiguous parent for review. Price-row processing has no observed bundle-resolution branch in that source. Verify each child type's resolver before proposing a change.

SSP LOV Rules v38, rows 4–11, describes organization-dependent item selection, set-dependent memo lines, effective lookup codes and structure-dependent segment choices. Keep the display label, code, parent and applicable context together when reviewing candidates.

Use the [ordered LOV bindings](../references/lov-bindings.json) and the import chapters of the [product rules](../references/product-rules.json). A UI selector can return several derived fields. FSM resolves natural keys by category. A partial start/end date pair skips its local period resolver. A nonempty TemplateName wins for price parent selection; repeated intermediate keys keep the last entry. The local one-match precondition is stricter than the importer's bounded first-row lookup.

Reference validation is contextual. An all-null key can pass the existence stage; a partial tuple differs and mandatory validation still applies. Assert the relevant exception and complete key for uniqueness. Reference Contracts and Reference Key Mapping contain no SSP-specific fixtures or mappings in the final supplement.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SSP.LOOKUP | decision | 20 | evaluate_result | resolved->SSP.READY;missing->RETURN_ISSUES | SSP.INPUT | stop | After identity validation |
