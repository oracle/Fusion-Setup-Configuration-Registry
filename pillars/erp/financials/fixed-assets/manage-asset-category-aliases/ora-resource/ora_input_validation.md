# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Target and request | Exact target, project context and create/update/validate intent | Request missing target or intent | Reuse confirmed parent context; do not authenticate or call Fusion during initial intake | Every request |  |
| Alias identity | Name; StructureInstanceCode when explicitly supplied | Request Name; defer omitted instance selection to reference discovery | Request the business alias Name | Every alias row |  |
| Alias components | Labelled configured segments or a concatenated partial/full combination; Segment1 through Segment7 when explicitly mapped | Do not impose a static all-segments or at-least-one rule; discover the selected alias flexfield metadata before deciding missing component input | Defer positional interpretation to the configured mapping resolver | Create or explicit component change |  |
| Update identity | Existing Name and selected structure; changed business fields | Request missing update identity or changed fields | Return the supplied update identity for state classification | Update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name and description | Require nonblank Name; maximum Name length 60 and Description length 240. Preserve case and non-ASCII text; do not silently truncate. Validate serialized character/byte limits against current metadata. | Supplied fields |  |
| Segment shape | Accept only Segment1 through Segment7. Source entity storage limits each to 30; configured value-set limits may be stricter. Physical mapping belongs to ora_reference_lookups.md. | Supplied components |  |
| Status and dates | EnabledFlag accepts Y or N; normalize explicit business Yes/No. Validate real calendar dates and serialize using current metadata. No alias-specific date-order validator was found in the reviewed EO/service/UI definitions; do not describe a date-range policy as verified Oracle validation without further evidence. | Supplied values |  |
| Batch and conflicting alternatives | Validate every row, preserve row identifiers, and report all errors. Reject conflicting labelled and concatenated values, repeated alias business keys and unknown columns rather than discarding input. | Single and bulk input |  |
| Technical fields | Reject attempts to set numeric IDs, ShorthandAliasCode, audit/version/agent fields or arbitrary storage columns. Retain traceability but do not serialize caller-supplied technical keys. | Input includes internal fields |  |
| Unmapped Attribute* input | Do not accept new values for AttributeCategory or Attribute* columns without a verified alias-field contract. Exported headers alone do not define customer input fields. | Explicit additional-column input |  |
| Translation shape | Accept requested Language, SourceLang, Name and Description only with current metadata mapping. Model limits language codes to 4, translated Name to 60 and Description to 240; installed-language resolution belongs to ora_reference_lookups.md. | Explicit translation requests |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Configuration is not yet discovered | Deferred | Validate shape first; request only business values that can be identified without target configuration |  |
| A resolver reports missing business values | Input pending | Ask once for the missing prompts/parent context and preserve completed evidence; do not import |  |
| Operation is outside create, update or validate, or requests a rename/cross-structure move/clear-all | Unsupported | Return the precise unsupported scope; no package and no alternate execution route |  |

## VM Validation Basis

| Validation | Confirmed source scope | Runtime interpretation |
|---|---|---|
| Name and instance uniqueness | CategoryAliasEO.xml UniqueKeyValidationBean checks Name plus StructureInstanceNumber | Use the existing-alias resolver for that exact business identity before operation classification |
| Segment membership | The generated persdef for CategoryAliasEO contains instance-conditioned validateFlexfieldValue rules | Validation depends on the deployed instance and mapped value sets. Do not reuse a seeded VM instance number, value-set name or requiredness as target configuration |
| Segment requiredness | The reviewed base alias segment attributes do not declare IsNotNull=true | A full-combination required segment is not automatically required in a partial alias; use the deployed alias-specific definition |
| Dependent segment validation | The reviewed CategoryAliasEO persdef includes a Segment2/Segment1 dependent cross-validation expression | Resolve the actual target dependent-parent relationship; the sample segment positions are not a universal mapping |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAA.VALIDATE_INPUT | decision | 10 | validate_input | valid->CAA.RESOLVE_CONTEXT;missing->CAA.REQUEST_INPUT;invalid->CAA.HANDLE_ISSUES | none | stop | Apply Required Groups, Field Validation and Dependency-Aware Validation. |
| CAA.REQUEST_INPUT | step | 12 | evaluate_result | requested->CAA.INPUT_PENDING | CAA.VALIDATE_INPUT | stop | Return the missing initial business inputs identified by input validation. |
| CAA.REQUEST_CONTEXT | step | 25 | evaluate_result | requested->CAA.INPUT_PENDING | CAA.RESOLVE_CONTEXT | stop | Return missing business inputs identified by structure/language resolvers. |
| CAA.REQUEST_VALUES | step | 45 | evaluate_result | requested->CAA.INPUT_PENDING | CAA.RESOLVE_VALUES | stop | Return missing business context identified by the component resolver. |
