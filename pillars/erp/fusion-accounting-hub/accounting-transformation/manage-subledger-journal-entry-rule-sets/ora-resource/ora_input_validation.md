# Subledger Journal Entry Rule Sets: Input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Scope | Environment, operation and exact target identity or proposed name | Block preparation | Confirm scope and operation | Always |  |
| Rule set | Name and short code, owning application and event scope; optional accounting COA and description | Block unresolved scope | Resolve context and apply code proposal only when applicable | Create | resolve_event_model |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Writable fields | Check types, lengths, required fields and insert-only attributes against the verified operation. Exclude audit fields, generated IDs and server-owned status from authored values. | REST preparation | verify_jers_contract |
| Child structure | Check journalLineRuleAssignments, nested lineAccountRuleAssignments and lineSupportingReferenceAssignments against current metadata. Resolve existing children by returned identity. | Line assignments | find_journal_rule_set |
| Header accounting attribute | Follow the returned headerAccountingAttributeAssignments link and bind the row by its accounting attribute and returned item key. Prepare an existing source change only when the target supports it. | Header source change | find_journal_rule_set |
| Root fields | On create require Name (1–80), JournalRuleSetCode (1–30 after any approved proposal), ApplicationId, EventClassCode and EventTypeCode. Application, code and event codes are insert-only. On update validate only changed fields against the existing aggregate. Description is optional up to 240. AccountingCOAId is optional. | Root create or change | verify_jers_contract |
| Header and line description | DescriptionRuleCode and DescriptionRuleTypeCode form a pair, each up to 30 characters. On PATCH preserve omitted fields. Clear both only on explicit clear intent. | Explicit header or line description change | resolve_description_rule |
| Header attribute fields | PATCH the exact generated row by AccountingAttributeCode and returned item key. Only the source tuple is writable: SourceApplicationId, SourceCode and SourceTypeCode, plus SourceOriginCode when supported. Source code/type limit 30 and origin limit 1. EventClassDefaultFlag and attribute identity are readback only. | Header attribute PATCH | resolve_header_source |
| Journal line fields | Require JournalLineRuleCode, JournalLineRuleTypeCode and SideCode on create, each up to 30. These form the assignment identity and are insert-only. Validate InheritDescriptionFlag as Boolean at REST and translate only through the registered loader mapping. JersJltLinesId is generated. | Line create or update | resolve_journal_line_rule |
| Line account fields | Require insert-only FlexfieldSegmentCode, up to 30, and InheritAccountRuleFlag. Validate the explicit AccountRuleApplId, AccountRuleCode and AccountRuleTypeCode tuple when selected. Code/type limit 30. Normalize the Boolean flag only through loader metadata. | Line account assignment | resolve_account_rule |
| Line supporting reference fields | Require exact SupportingReferenceCode and SupportingReferenceTypeCode, each up to 30. LnSrAssgnId is generated. | Supporting reference assignment | resolve_supporting_reference |
| IDs and generated fields | Validate integral identifier values up to 18 digits and serialize as described. Leave each new row's generated ID blank. Use JeRuleSetsId and JersJltLinesId only as verified existing item/parent keys or with proven in-file correlation. Verify loader-only HdrAttrAssignmentId and JersLineRuleId through the registered key mappings. Exclude JournalRuleSetTypeCode, StatusCode, CompileStatusCode, LockingStatusFlag and audit/version fields from writable business values. | All operations | verify_jers_contract |
| Unsupported model fields | Block requests for header supporting references, inherited rule-set mutation, multiperiod fields, transaction COA writes or lifecycle actions unless the active workflow defines and verifies a deployed route for that feature. Keep hidden context, version and derived accounting class as evidence only. | Requested field or action outside the verified contract | verify_jers_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JERS.VALIDATE_INPUT | step | 10 | validate_input | passed->JERS.LOOKUP_REFERENCES;blocked->JERS.HANDLE_ERROR | none | stop | Validate authored inputs |
