# Manage Source Document Types Input validation

Require exact task scope, template header order and logical record widths. Match a source document type by Name. Check DocumentTypeCode independently for uniqueness across existing and proposed rows. Reject conflicting name/code pairs, duplicates, ambiguous matches and partially valid batches before preview. For translations require a verified parent DocumentTypeId and Language. For mappings require the complete alternate key before comparing records. Treat unresolved ownership and requested clearing as blockers.

For a customer-defined create, require an unused nonblank Name (up to 60 characters), an unused nonblank DocumentTypeCode (up to 30 characters), an explicit ActiveFlag (Y or N), and DefaultSatisMeasureModel. The quantity model has live create evidence. For another model, the adapter accepts a code already present in the scoped baseline; hold an unverified code for destination lookup. The export is a record of existing use, not a complete list of enabled lookup values. A missing active flag requires clarification at intake. Local length checks count characters; multibyte database boundaries require destination qualification.

For an update, select the existing Name from the fresh export and establish ownership. The default write contract covers only ActiveFlag for a customer-defined type. Block changes to seeded rows and hold ambiguous ownership. A source-system label or a name prefix does not establish ownership. Read every exported column for preservation; keep translation and mapping rows in reconciliation. Reject direct child writes, deletion and an attempt to create an Oracle-owned type by supplying audit or ownership attributes. Report local validation errors as local, and report a Fusion error only from the corresponding execution evidence.

## Field access in the normal FSM workflow

Read all columns listed below from a completed export. An empty CSV supplies schema only. Hard delete is unavailable for all entities. The update column describes changes; a request already satisfied is a no-op.

| Entity | Export column | Package type | Customer create | Customer update | Seeded update |
|---|---|---|---|---|---|
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Name | string | Required input | Match key only | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | ActiveFlag | string | Required input | Y or N | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | ApplicationId | long | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute1 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute2 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute3 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute4 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute5 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute6 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute7 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute8 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute9 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute10 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute11 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute12 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute13 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute14 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute15 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute16 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute17 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute18 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute19 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Attribute20 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeCategory | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeDate1 | date | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeDate2 | date | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeDate3 | date | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeDate4 | date | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeDate5 | date | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeNumber1 | decimal | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeNumber2 | decimal | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeNumber3 | decimal | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeNumber4 | decimal | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AttributeNumber5 | decimal | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | CreatedBy | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Description | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | DocumentTypeCode | string | Required input | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | ExtractTimeFrame | decimal | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | ModuleId | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | ValidationStatus | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | SourceSystem | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | DefaultSatisMeasureModel | string | Required input | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | Name1 | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | SetCode | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | DefaultRevisionIntentCode | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | DefaultImmaterialChangeCode | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE | AllowRevenueLineUpdateFlag | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE_TRANSLATION | ORA_VRM_SOURCE_DOCUMENT_TYPE.Name | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE_TRANSLATION | Description | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE_TRANSLATION | Language | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE_TRANSLATION | Name | string | Hold | Hold | Hold |
| ORA_VRM_SOURCE_DOCUMENT_TYPE_TRANSLATION | SourceLang | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Name | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | DataObjectId | long | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | EffectiveStartDate | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | EffectiveEndDate | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | DestinationColumnName | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | ObjectColumnName | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | ObjectName | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | ExtensibleAttrMapFlag | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | CreatedBy | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | LookupType | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | ModuleId | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | UsedInMeaRule | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | UsedInSegmentAssignment | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | ValueSetId | long | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | ViewApplicationId | long | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeNumber1 | decimal | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeNumber2 | decimal | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeNumber3 | decimal | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeNumber4 | decimal | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeNumber5 | decimal | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeDate1 | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeDate2 | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeDate3 | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeDate4 | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeDate5 | date | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute3 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute4 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute5 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute6 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute7 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute8 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute9 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | AttributeCategory | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute17 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute18 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute19 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute2 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute20 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute1 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute10 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute11 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute12 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute13 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute14 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute15 | string | Hold | Hold | Hold |
| ORA_REVENUE_MANAGEMENT_SOURCE_DOCUMENT_TYPE_EXTENSIBLE_ATTRIBUTE_MAP | Attribute16 | string | Hold | Hold | Hold |

## Live page observations on 27A (11.13.27.01.0)

The table marks Name, Satisfaction Measurement Model and Document Type Code as required. On a new Customer row with Quantity and a selected document type code, Save with an empty Name focused Name and displayed **Error: A value is required.** followed by **You must enter a value.** No message code appeared. Reject an empty Name before Save. With a unique Name and Quantity selected, leaving Document Type Code empty produced the same two lines on Save and focused Document Type Code. The exact-name query after discarding the draft and reopening returned **No data to display.** Require a resolved Document Type Code for Customer creation. With both Name and Document Type Code populated, leaving Satisfaction Measurement Model unselected focused the model on Save. Fusion displayed **Error: A selection is required.** followed by **You must make at least one selection.** After discarding and reopening, a Name query returned **No data to display.** Require a model selection on Customer creation. On existing rows Name, Document Type Code and Created By displayed as text. Created By showed Oracle or Customer. The page displayed both ownership categories in one table.

On customer quantity rows Description was a textbox, the model offered Quantity, Period and Percentage, and Active was a checkbox. Default Revision Intent offered Unassigned, Estimate correction and Contract modification. Immaterial Change Type offered Material change and Immaterial change. Performance Satisfaction Plan was blank without an input on the observed quantity rows and exposed a lookup on the observed period row. Allow Updates from REST Service displayed a status image on these rows.

On the Oracle DOO Sales Order row Description, Default Revision Intent, Performance Satisfaction Plan, Immaterial Change Type and the REST-update flag exposed controls. Model and Active displayed as fixed values. On the Oracle CPQ Cloud row Description and the REST-update flag also displayed as fixed values. Determine access per row and model before offering a UI edit. These observations establish control presentation only. Save acceptance, deletion, and applicability to a 26.10 deployment still require qualification.

### Create-row prevalidation on the 27A page

Add Row opened a Customer row. Created By was fixed. The single table offered no ownership selector for creating an Oracle-owned row. Name and Description accepted text with displayed HTML input limits of 60 and 240 characters. The model initially had a blank selection. The available models were Quantity, Period and Percentage. Selecting Period exposed Performance Satisfaction Plan. Switching to Percentage or Quantity removed that control. Default Revision Intent was Unassigned, Immaterial Change Type was Material change, Active was initially unchecked and editable, and Allow Updates from REST Service was a fixed unchecked indicator.

Resolve Document Type Code against the page's context-code lookup for UI creation. An unknown code followed by Tab opened **Search and Select: Document Type Code** and the results table displayed **No rows to display**. An unrestricted search subsequently listed choices, including codes already used by existing rows. Check availability and uniqueness separately. With ZZ_SDTPROBE_NO_CODE still in the code field, clicking Save displayed **Error: Invalid value: ZZ_SDTPROBE_NO_CODE.** and **Invalid value: ZZ_SDTPROBE_NO_CODE.** The proposed row was absent on reopening.

On 27A a new Customer type saved with a unique Name, a selected Document Type Code, Quantity, Active unchecked, Description blank and no Performance Satisfaction Plan. Revision intent and change type retained their defaults. Fusion displayed **Your changes were saved.** After exiting and reopening the task, the name and code displayed as fixed text, Active was still unchecked, and the other values matched the submitted row. Description is optional for this create case. No Delete or Remove action appeared on the selected saved row toolbar or in its View menu.

On 27A, updating only Description from blank to a nonblank value on an inactive Customer type using Quantity produced **Your changes were saved.** A fresh visit to the task showed the new Description and all other visible fields matched the original row. This qualifies setting Description through the page for this case. On the active Customer Percentage type, clearing an existing Description produced **Your changes were saved.** Reopening showed a blank Description and preserved every other displayed value. A subsequent text edit followed by Cancel and a fresh visit also left Description blank. These tests qualify setting, clearing and cancelling a Description edit on the observed Customer UI rows. Seeded updates and FSM Description writes require separate evidence.

On 27A an inactive Customer type changed from Quantity to Period with a blank Performance Satisfaction Plan. Save displayed **Your changes were saved.** Reopening showed Period and an empty Performance Satisfaction Plan lookup. For this UI update, allow the plan to remain blank. On the same Customer type after activation, clearing Daily Rate All Periods also produced **Your changes were saved.** On reopening, Performance Satisfaction Plan was blank, Period remained selected and Active remained checked. Allow a blank plan for these active and inactive Customer updates. Creating an active Customer Period type with a resolved, unused code, a unique Name and blank Description and Plan also produced **Your changes were saved.** A fresh task visit showed a single matching row with Period selected, Active checked and the plan lookup empty. Allow omission of the plan on this UI create path.

For an existing inactive Customer Period type, resolve a supplied plan through the Performance Satisfaction Plan lookup before Save. Saving ZZ_SDTPROBE_NO_PLAN produced two lines in English: **Error: Invalid value: ZZ_SDTPROBE_NO_PLAN.** and **Invalid value: ZZ_SDTPROBE_NO_PLAN.** No message code appeared. On the same inactive Period type, setting the blank plan to Daily Rate All Periods produced **Your changes were saved.** Reopening the task confirmed the selected plan and all other displayed values. Validate other plan names against the target lookup.

On 27A, an inactive Customer Period type accepted a Default Revision Intent update from Unassigned to Estimate correction with Daily Rate All Periods selected. Save displayed **Your changes were saved.** A fresh task visit showed Estimate correction and all other displayed fields matched the pre-save values.

On 27A, the same inactive Customer Period type with Estimate correction accepted a change of Immaterial Change Type from Material change to Immaterial change. Fusion displayed **Your changes were saved.** Reopening the task confirmed Immaterial change and preserved every other visible field.

On 27A, enabling Active on the Customer Period type with Daily Rate All Periods, Estimate correction and Immaterial change produced **Your changes were saved.** Reopening showed Active checked and preserved all other visible fields. On the same Customer row after switching to Percentage and clearing Description, unchecking Active also produced **Your changes were saved.** A fresh visit confirmed Active unchecked and preserved every other displayed value.

On 27A, Save rejected a new Customer type whose Name was unique but whose Document Type Code belonged to another Customer type. The Error dialog read **A record with the value VRM_SOURCE_DOCUMENTS_Con2 already exists. Enter a unique value.** After reopening, a query for the proposed Name returned **No data to display.** A separate query found exactly one original row with all displayed values preserved. Resolve the lookup and check code uniqueness independently before creating a type.

On 27A, an active Customer type with a blank plan accepted a change from Period to Percentage. Fusion displayed **Your changes were saved.** On reopening, Percentage was selected and the plan cell exposed no lookup. Description, revision intent, change type, ownership, code and both flags retained their prior values. Treat the plan as unavailable on the reopened Percentage row.

For Description on an existing Customer row, apply the 240-character UI input limit before Save. In the 27A ASCII test, all 241 characters were visible after Tab. Save displayed **Error** and the message **Value {entered value} for field Description exceeds the maximum length allowed.** Fusion echoed the complete value. A fresh visit showed the prior blank Description and preserved all sibling fields. A separate Save of exactly 240 uppercase D characters produced **Your changes were saved.** All 240 persisted on reopen. For the three-byte UTF-8 character 界, 239 and 240 repetitions each persisted exactly after Save and reopening. At 241, the same Description length error echoed the complete value, and the prior 240-character value survived. Count characters for these tested inputs. Supplementary code points and combining sequences remain unqualified.

On 27A Customer creation, a three-space Name triggered **Error: A value is required.** and **You must enter a value.** A 61-character ASCII Name triggered **Value {entered value} for field Name exceeds the maximum length allowed.** At 60 characters the same draft reached the separate duplicate-code error. This does not qualify persistence of a 60-character Name. For a Name and Document Type Code already used by two different test rows, Save displayed two errors, each reading **A record with the value {conflicting value} already exists. Enter a unique value.** Check Name and code separately and report both conflicts. An unrestricted context-code search showed 15 choices, all already used at this point in qualification.

The inactive Customer Percentage type accepted Default Revision Intent = Contract modification. Save displayed **Your changes were saved.** A fresh visit confirmed Contract modification, Percentage, Immaterial change, Active unchecked and the complete 240-character Description.

For a Customer create draft, 61 repetitions of 界 triggered **Value {entered value} for field Name exceeds the maximum length allowed.** On this pod all 15 visible context codes were already in use. With a known duplicate code, 59 and 60 repetitions reached the code collision. A lowercase variant of an existing Name and a space-padded variant also produced only the code collision. Independent acceptance, case folding and whitespace normalization remain unverified. On the expanded Customer fixture the Context Value list exposed only the blank choice.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| SDT.INPUT | decision | 10 | validate_input | valid->SDT.LOOKUP;invalid->RETURN_ISSUES | none | stop | Every request |

<!-- fscr-supported-operations: create, update -->
<!-- fscr-create-fields: ORA_VRM_SOURCE_DOCUMENT_TYPE::Name, ORA_VRM_SOURCE_DOCUMENT_TYPE::DocumentTypeCode, ORA_VRM_SOURCE_DOCUMENT_TYPE::ActiveFlag, ORA_VRM_SOURCE_DOCUMENT_TYPE::DefaultSatisMeasureModel -->
<!-- fscr-update-fields: ORA_VRM_SOURCE_DOCUMENT_TYPE::ActiveFlag -->
