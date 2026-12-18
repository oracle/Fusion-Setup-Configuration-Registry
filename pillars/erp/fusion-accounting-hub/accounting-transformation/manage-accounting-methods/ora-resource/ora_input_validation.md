# Accounting Methods: Input validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Scope | Environment, operation and exact target identity or proposed name | Block preparation | Confirm scope and operation | Always |  |
| Method header | AccountingMethodName, AccountingMethodCode or approved code proposal, optional AccountingMethodDescription, AccountingCOAId and EnabledFlag | Block missing create name or unresolved identity | Resolve owner type from the authorized profile and validate the operation contract | Create or header change | verify_accounting_method_contract |
| New assignment | ApplicationId, EventClassCode, EventTypeCode, JournalRuleSetCode and JournalRuleSetTypeCode | Block unresolved assignment | Resolve the application, event and exact JERS | Assignment create | resolve_jers |
| Existing assignment | Returned JersAssignmentId under the exact existing accounting method | Block unidentified row | Read the matching child or resolve one exact business tuple and retain its returned ID and link | Assignment change or remove | find_accounting_method |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Writable fields | Check types, lengths, required fields and insert-only attributes against the verified operation. Exclude audit fields, generated IDs and server-owned status from authored values. | REST preparation | verify_accounting_method_contract |
| Method fields | AccountingMethodCode must match [A-Z0-9_]{1,30}. Require a nonblank AccountingMethodName of up to 80 on create. AccountingMethodDescription is optional, up to 240. AccountingMethodCode and AccountingMethodTypeCode are insert-only. Validate explicit type against the authorized profile and deployed field mapping. | Root create or change | verify_accounting_method_contract |
| Assignment fields | Bind the JersAssignedToSlam child to the exact method. ApplicationId, EventClassCode, EventTypeCode, JournalRuleSetCode and JournalRuleSetTypeCode are create identity. Apply maximum 30 characters for event and JERS codes/types, subject to target metadata. ApplicationId is an exact integral identifier, serialized as described. | Assignment creation or identity check | resolve_jers |
| Effective dates | StartDateActive and EndDateActive are independently nullable date-only values. If both are present, require EndDateActive on or after StartDateActive. Preserve omitted PATCH fields and require an explicit clear. | Assignment changes |  |
| Flags | EnabledFlag and ExcludeAccountingFlag use Boolean values in the reviewed REST model. Convert to the registration's accepted representation only after verifying metadata. Distinguish omitted, false and null and preserve omitted PATCH fields. | Root enablement or assignment exclusion | verify_accounting_method_contract |
| Keys and hidden fields | Keep each new JersAssignmentId blank and retain only returned IDs for existing rows. Omit hidden context and parent link attributes from product REST payloads. Populate registered loader linkage separately and only when proven. Omit audit, translation, compile and version values from business data. | REST preparation | verify_accounting_method_contract |
| Assignment change fields | Preserve omitted assignments. Dates and exclusion are ordinary change fields subject to ownership and target capability. Changing an insert-only assignment identity requires a separately reviewed replacement. | Assignment update | find_accounting_method |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| AM.VALIDATE_INPUT | step | 10 | validate_input | passed->AM.LOOKUP_REFERENCES;blocked->AM.HANDLE_ERROR | none | stop | Validate authored inputs |
