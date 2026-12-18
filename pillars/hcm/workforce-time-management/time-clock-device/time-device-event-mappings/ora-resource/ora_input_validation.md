# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Mapping Set usage identity | Exact existing mapping Name | Stop before the usage lookup | Request the exact mapping name; supplier and event selections are not required for this read-only request | A user asks whether an existing mapping is used in a Mapping Set | check_time_device_mapping_usage |
| Event mapping identity | Name | Stop before preview | Provide a mapping name | Create, or Update after one existing mapping is selected | |
| Required event selection | DeviceSupplierCode, SupplierDeviceEventCode, ApplicationEventCode | Stop before preview | Select all three values from their documented LOVs | Create, or Update after one existing mapping is selected | |
| Event attribute row | TimeAttributeFieldId | Block only the incomplete row | Select a time attribute or remove the optional row | One or more Event Attribute Details are supplied | |
| Parent-child local correlation | MappingId on the parent and every new Event Attribute Detail row | Block preview and upload | For a create, generate one unique numeric local MappingId and repeat it in every new Event Attribute Detail row. For an update, use only the persisted MappingId returned by Fusion on the parent and every child row. | Create or update with Event Attribute Details | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| DeviceSupplierCode changes | SupplierDeviceEventCode is cleared | Refresh the supplier-event provider and require a new selection | resolve_supplier_device_events |
| TimeAttributeFieldId changes | Invalidate the previous default selection and mark all incompatible stored defaults for explicit clearing; blank cells do not prove clearing | Resolve the new attribute data source before validating a replacement default or an explicit clear request | resolve_time_attribute_data_source |
| ApplicationEventCode is IN | Use the In event attribute map | Add or edit optional child rows for the IN event | |
| ApplicationEventCode is OUT | Use the Out event attribute map | Add or edit optional child rows for the OUT event | |
| ApplicationEventCode is OUT/IN | Use both event attribute maps | Add or edit optional child rows for both events | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Explicit field-clear intent | Interpret an explicit user request to remove or clear a field, or the exact #NULL marker, as clear intent for that field on the selected existing record; retain the exact uppercase #NULL marker in the task input handed to core.data-loader. Do not interpret a request to delete a record, remove a child row, or unselect a checkbox as a field-null request | A supported update or correction explicitly requests field clearing | |
| Omission is not clearing | An omitted field or blank input cell alone does not request clearing. Preserve the task's existing omission and unchanged-value rules; never generate #NULL from silence, zero, false, or an empty optional row | A field has no explicit clear intent | |
| Clear eligibility | Accept clear intent only for an editable, nullable field supported by the selected task operation and current provider metadata. Preserve required and conditional requirements, immutable fields, persisted keys, parent-child correlations and effective-date context. Block unsupported or unknown clearing before provider handoff; do not infer nullability from optional user intake | A field has explicit clear intent | |
| Clear validation precedence | Validate clear intent separately before applying value-only type, enum, date, numeric, Boolean or reference-selection checks. An eligible #NULL marker is not a literal business value or a lookup search term. Reject a required or non-nullable field clear rather than substituting a default or dropping the change | A field has explicit clear intent | |
| Clear input fidelity | Keep the target field present with the exact #NULL marker in prepared task input, including supported parent and child fields. A clear-only update is an explicit change; do not omit it under populated-field-only rules or replace it with a blank cell, the text null, a current value or a default. Provider-owned processing and approval remain authoritative | An eligible clear is prepared for core.data-loader | |
| Clear scope | A field-clear request does not authorize a new operation, collection replacement, child deletion, direct REST mutation, metadata lookup or alternate execution route. Keep all existing identity, capability, dependency, usage-review and provider approval gates | A field has explicit clear intent | |
| Requested-clear summary | Show each accepted explicit clear using its business field label and the business value Cleared in the existing change summary before provider-owned approval. This is an exception to omission of blank or null summary values; never display #NULL as a selected business value or applied default | An update or correction contains an eligible explicit clear | |
| Device supplier is a valid supplier LOV value and is not ORA_HWM_WEBCLOCK | Reject the selection when it is absent from the supplier LOV or is excluded | DeviceSupplierCode is supplied | resolve_device_suppliers |
| Supplier device event belongs to the selected supplier | Reject the selection when it does not match the selected supplier prefix | SupplierDeviceEventCode is supplied | resolve_supplier_device_events |
| Application event is a valid application-event LOV value | Reject the selection when it is absent from the application-event LOV | ApplicationEventCode is supplied | resolve_application_events |
| Mapping code is optional | Allow MappingCode to be omitted; derive no substitute value when it is blank | Create, or Update after one existing mapping is selected | |
| Description is optional | Allow the field to be omitted | Always | |
| Parent mapping REST action | Require POST only when creating a mapping and PATCH only when editing one verified existing mapping; reject UPDATE and any other parent action | Create or Update | |
| Event Attribute Detail REST action | Validate the child action against its own verified child lifecycle; never copy, derive, or infer it from the parent mapping REST action | An Event Attribute Detail row is supplied | |
| Time attribute is selected for every child row | Reject the incomplete row; Default Value remains optional | An Event Attribute Detail row is supplied | resolve_time_attributes |
| Default value is valid for the selected time attribute data source when that attribute is LOV-backed | Require one verified selected row and target values consistent with the lookup-owned mapping, including its explicit-null StringValue fallback; reject absent source properties, incompatible non-null values or label substitution outside that fallback | A selectable default is supplied through a display label, code, or typed source column | resolve_time_attribute_default_values |
| Resolved time-attribute contract | Require verified identity, effective type and supported ImplementationType; a null field type alone is not proof that the data source also lacks a type | A child row is retained | resolve_time_attribute_data_source |
| FORMAT_VALUE_SET literal default | Validate against effective AttributeType, ValueDataType, Precision, Scale and every applicable non-null MinimumValue, MinimumValueNumber, MinimumValueDate, MinimumValueTimestamp, MaximumValue, MaximumValueNumber, MaximumValueDate and MaximumValueTimestamp. Report the expected type and violated constraints; do not invent absent constraints | A literal default is supplied | resolve_time_attribute_data_source |
| Default intent | Distinguish retain, set and clear. For an existing unchanged attribute, omitted default intent retains its current default; set requires a verified replacement; an attribute change invalidates retain and requires a compatible replacement or explicit clear | A default is prepared for create or update | |
| Typed target shape | Require each supplied default target to match the lookup-owned mapping after resolving StringValue from non-null ValueChar, or from Value only when ValueChar is explicitly null. A missing ValueChar blocks mapping; a non-null empty string is preserved. The fallback is valid for companion StringValue fields on Number or Date defaults and does not change NumberValue or DateValue mappings. Allow multiple populated fields when returned by the selected row; do not enforce a single populated field. Preserve returned null intent, zero and exact integer identifiers. Check live target type, length and precision as well as data-source constraints; reject decimal values when the target accepts only integers | A default is set | |
| Date and timestamp serialization | Require an unambiguous valid date or datetime compatible with the declared loader transport. Preserve required time and timezone information; do not add, discard or convert timezone information without a verified contract | A Date or Timestamp default is set | |
| Child event code matches the active event attribute map | Set EventCode to IN for the IN map, OUT for the OUT map, and retain the applicable code for each row when both maps are active | An Event Attribute Detail row is supplied | |
| New Event Attribute Detail MappingId | Require a nonblank numeric value that exactly equals the parent MappingId; for create, treat the repeated values as DAT-local correlations rather than persisted Fusion IDs | Create with Event Attribute Details | |
| Update MappingId | Accept only the persisted MappingId returned by the verified Fusion parent read and require every new or existing Event Attribute Detail row to use that exact parent value; do not generate, replace, or infer an ID | Update with Event Attribute Details | |
| MappingDetailId is supplied | Retain it only for an existing Event Attribute Detail row; do not assign or copy a MappingDetailId to a new child row | Update of an existing Event Attribute Detail | |
| Search attribute is supported | Reject an unknown, technical-only, or unsupported parent or child-resource attribute; do not silently ignore it | A user supplies a search criterion | search_time_device_mappings_by_criteria |
| Complete Summary source values are verified structured business values | Generate the summary only after completed input validation, applicable lookup resolution, and defaulting. Include every verified business value explicitly supplied by the user and every default that was actually applied. | Before the provider-owned approval process | |
| Complete Summary display scope | Omit blank, null, unused, metadata-only, and internal execution values. Show populated child records using business labels only; do not render an empty child section. | A Complete Summary is generated | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TDEM.VALIDATE_MAPPING | step | 10 | validate_input | valid->TDEM.SEARCH_TIME_DEVICE_MAPPINGS;usage-request->TDEM.CHECK_MAPPING_SET_USAGE;invalid->TDEM.INPUT_ISSUES | TDEM.FEATURE_AVAILABILITY | stop | Search, Create, Update, or Mapping Set usage check; emit usage-request only for an explicit usage request with an exact existing mapping Name, and retain valid for the existing Search, Create, and Update workflow |
| TDEM.VALIDATE_CHILD_ROWS | step | 60 | validate_input | valid->TDEM.GENERATE_COMPLETE_SUMMARY;invalid->TDEM.INPUT_ISSUES | TDEM.LOOKUP_DEFAULT_VALUES | stop | One or more Event Attribute Details are supplied |
