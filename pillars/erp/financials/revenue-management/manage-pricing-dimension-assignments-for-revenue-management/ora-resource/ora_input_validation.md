# Pricing dimension assignments - Input validation

## Request and Identity Rules

| Condition | Result | Applies When | Resolver |
| --- | --- | --- | --- |
| Missing or ambiguous assignment name | Ask for the exact Name and scope in the fresh export | Every update | |
| Detail row without its parent | Reject the batch and request the matching assignment | Detail updates | |
| Only one of AttrNameN and ObjectLevelN supplied | Resolve both from the same source mapping or ask for the complete pair before candidate preparation | Changing a mapping | |
| Header Description update | Require an existing unique header and 1 to 240 characters containing non-whitespace text. Retain all details and translations for its parent. | Existing assignment | |
| Requested write lacks a release-qualified field contract | Hold the operation before building a candidate | Any field change | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| PDA.INPUT | decision | 10 | validate_input | valid->PDA.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every request |

## Pricing assignment rules on 26.10

| Condition | Required behavior | Release evidence |
| --- | --- | --- |
| Select an existing assignment or document mapping | Resolve one header by Name. Within a header, each document type identifies one detail. Resolve document names to IDs before judging uniqueness across aliases. | Header NameAltKey, detail AltKey and PriceSegmentAssignmentServiceAMImpl.java, lines 327–357 and 435–451 |
| Change an existing header with detail rows | Name and StructureInstanceNumber are locked once a detail exists. Ask for an existing assignment by its current name. | PriceSegmentAssignHeadersEOImpl.java, lines 39–47 |
| Save or remove detail rows | Every nondeleted active header requires a detail. Removing the last detail on an active header triggers the header check. An inactive header may have zero details. | PriceSegmentAssignHeadersEOImpl.java, lines 94–103 and PriceSegmentAssignsEOImpl.java, lines 30–44 |
| Validate the configured segments | On every visited detail, DocumentTypeId must be positive. Each segment configured for the selected structure must have a resolved SegmentAttribute value. Empty unused slots are permitted. The row validator succeeds on an empty child set, subject to the active-header check. | PriceSegmentAssignHeadersEOImpl.java, lines 1170–1195 |
| Validate mapping uniqueness | Each non-null source-column ID can appear only once in SegmentAttribute1 through SegmentAttribute30 within a detail. The offline adapter rejects an identical nonempty attribute and object-level pair repeated on that document row. Fusion resolves the IDs and checks aliases and configured slots. | PriceSegmentAssignsEOImpl.java, lines 2514–2526 and PriceSegmentAssignmentServiceAMImpl.java, lines 394–430 |

These rules describe application validation. The skill supports the write operations declared in its adapter. Translation identity uses the parent and language. Preserve SourceLang for each translation.

### Translation create

Check Language and SourceLang independently before packaging. Each must be nonblank and at most four characters. SourceLang must identify a supplied language row for the same new header. A code that fits the width still needs target-environment language evidence. The 26.10 PriceSegmentAssignHeadersTranslationEO.xml declares SourceLang precision 4 at lines 59–62 and Language precision 4 at lines 72–75. The workbook confirms both widths in Schema Columns, rows 48–49.

### Setup page behavior on 26.10

- A new detail inherits its selected header ID. Selecting a header refreshes the segment labels from its structure. Amount and quantity bands use numeric source attributes, set bands use alphanumeric source attributes, and other bands use the standard source list. See PriceSegmentAssignsUIVORowImpl.java, lines 23–44, and PriceManagementAMImpl.java, lines 147–182.
- Selecting any segment makes the detail document type read-only. The setup page also makes document and segment selectors read-only when InUse is Y. See PriceSegmentAssignsUIVORowImpl.java, lines 47–59, and PriceSegmentAssignment.jsff, lines 173 onward.
- The new-header UI takes ActiveFlag from the last lookup row when its code exists. Changing the checkbox writes Y or N. Supply an explicit ActiveFlag for package creation. See PriceSegmentAssignHeadersUIVORowImpl.java, lines 21–30, and PriceSegmentAssignmentBean.java, lines 138–142.
- Cancel invokes rollback, Save and Close invokes commit, and successful header deletion refreshes the selected header. See PriceSegmentAssignmentBean.java, lines 45–77 and 118–126.

### Agent-team history attributes

The workbook declares AgentTeamCode and AgentTeamVersion with precision 255 on both the header and detail entities. Rules rows 59–60 and 419–420 identify these as entity history columns. The workbook release identifies the source snapshot and does not establish a first supported release. These columns are absent from the qualified FSM member layouts. Do not accept them as request fields or synthesize them in a ZIP. If a fresh template changes layout, stop for schema qualification before building. The four workbook Rules IDs are R9f55c049a74, R0ac419beb35, Re747ab0bdc5 and R03376525d25.
