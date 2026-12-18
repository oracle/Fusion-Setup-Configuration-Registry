# Input Validation

## FSCR Blank Source-System Values Policy

Never ask the user to input SourceSystemOwner or SourceSystemId. Never populate,
modify, default, derive, generate random values for, or copy either attribute.
Leave both blank in editable sources. Retain both columns in generated DAT
METADATA and pass an empty value in each corresponding operation-row position. Do not use parent
references qualified by SourceSystemOwner or SourceSystemId. This applies to
OrganizationPaymentMethod, PaymentSource, and PaymentMethodRule for create,
update, copy, and delete. Preserve existing server-side source keys unchanged.

Missing or blank source keys are not missing business inputs and must not block
HDL generation or trigger a prompt, waiver, or default. Reject nonblank supplied
source keys before preview and report that supported business keys are required;
never request a replacement source-key pair. Validate the actual business-key or
freshly resolved identifier strategy against current live Data Loader metadata.
If no supported source-key-free strategy exists, stop with a catalog mismatch;
never invent keys or bypass parent-linkage validation. Historical source catalogs
and example field lists below document observations only, not permission to
populate or require nonblank source-key values.

## Mandatory Derived-Code Input Policy

OrganizationPaymentMethodCode and PaymentSourceCode are generated business keys, never required user inputs. OPM.VALIDATE_INPUT must apply [Mandatory Code Derivation Contract](ora_defaulting_rules.md#mandatory-code-derivation-contract) before evaluating any required group, code length, hierarchy reference, or PaymentMethodRule condition. OPM.APPLY_DEFAULTS is not the first derivation point. This applies to interactive, workbook, CSV, DAT, ZIP and bulk preparation. Preserve original input evidence and validate the normalized result; the documented name-to-code transformation is authorized even when an incoming create code differs. Do not ask for either code, confirmation, or an exception.

Required HDL code columns are output requirements, not requests for user input. For missing or invalid names report the corresponding name field only. For existing-record references follow the contract's verified-identity rule rather than deriving a replacement identity. All other validation remains mandatory.

## Required-Attribute Reporting Handoff

Apply [Object-Specific Required-Attribute Reporting](ora_error_handling.md#object-specific-required-attribute-reporting) whenever explaining mandatory fields or reporting missing input. Name the owning Organization Payment Method, Payment Source, or Payment Method Rule object, its documented business label and HDL attribute, the applicable requiredness condition, and the affected record when needed. Do not merge requirements across objects, present conditional fields as universally required, or request automatically derived codes or blank source-system values. This reporting rule does not change the required groups or their validation scope.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Organization payment method identity | LegislativeDataGroupName, EffectiveStartDate, OrganizationPaymentMethodName, CurrencyCode, PaymentTypeCode; OrganizationPaymentMethodCode is derived before this check | Block preview only for missing business inputs after normalization; never for omitted code input | Apply Mandatory Derived-Code Input Policy, then validate required HDL output fields | Create request | |
| Source tracking identity | No SourceSystemOwner or SourceSystemId business input is required or accepted | Continue when both are absent or blank; reject supplied nonblank source keys | Never ask the user for either value. Keep both blank in editable sources and retain both columns in generated DAT METADATA with empty operation-row values; never use source-key-qualified parent references. Use supported business keys or freshly validated identifiers instead | Every create, update, copy, or delete request and all three components | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| EffectiveStartDate uses YYYY/MM/DD | Block preview when the date is invalid | Every request | |
| OrganizationPaymentMethodName and OrganizationPaymentMethodCode are each 80 characters or fewer | Block preview when either value is too long | Create or update request | |
| CurrencyCode is USD and PaymentTypeCode is EFT for a US Direct Deposit request | Block preview when the approved values change | US Direct Deposit request | |
| SourceSystemOwner and SourceSystemId are absent or blank | Continue without requesting, generating, deriving, copying, or defaulting either value; retain both DAT columns with empty values. Do not promise a Fusion-generated source key. Preserve existing Fusion source keys unchanged on edit or delete | Every create, update, copy, or delete request | |
| PaymentSourceName is supplied and PaymentSourceCode is available after normalization | Apply Mandatory Derived-Code Input Policy before checking completeness; report missing PaymentSourceName only, never ask for PaymentSourceCode | Request includes a new payment source | |
| Default payment source has a PaymentMethodRule with DefaultFlag Y | Block preview when the default rule is absent or does not reference the payment source | Request includes a default payment source | |
| PaymentMethodRule has LegislativeDataGroupName, PaymentSourceCode, OrganizationPaymentMethodCode, and ThirdPartyPaymentFlag after normalization and reference resolution | Use derived codes for new same-hierarchy parents/sources or freshly validated existing identities; block unresolved business identity, never ask for code input | Every PaymentMethodRule MERGE request | |
| Default-source intent and third-party-payment intent are captured separately | Preserve the current explicit selection or omission for each flag; reject conflicting current text and structured flag values instead of silently choosing one; normalize both flags using Mutually Exclusive Payment Rule Flag Mapping in ora_defaulting_rules.md before OPM.VALIDATE_RULE_CONDITIONS | A PaymentMethodRule is requested or changed | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.VALIDATE_INPUT | step | 1 | validate_input | passed->OPM.VALIDATE_RULE_CONDITIONS;failed->OPM.FAILED | none | stop | Every request; before required-field or rule checks apply Mandatory Derived-Code Input Policy using Mandatory Code Derivation Contract in ora_defaulting_rules.md; never prompt for either code; preserve Transaction Type omission, explicit nonblank value and explicit clearing intent separately under Canada Transaction Type Validation; report missing attributes under Object-Specific Required-Attribute Reporting in ora_error_handling.md; enforce Generated DAT and XLSX Attribute and Identity Completeness per row, including new-versus-existing own identity and independent parent and foreign references before populated generation and preview | resolve_hdl_row_attribute_values |
| OPM.VALIDATE_RULE_CONDITIONS | decision | 2 | validate_input | passed->OPM.VALIDATE_DEPENDENCIES;failed->OPM.FAILED | OPM.VALIDATE_INPUT | stop | Every create or update request; evaluate Payment Method Rule Conditional Field Validation and Payment Method Rule Pre-DAT Validation Gate for every proposed rule, including child-only requests | |
| OPM.VALIDATE_PRENOTIFICATION | decision | 8 | validate_input | passed->OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS;failed->OPM.FAILED | OPM.APPLY_DEFAULTS | stop | Every create or update request; validate supplied prenotification values against their existing format and metadata contracts; preserve input intent | |
| OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS | decision | 9 | validate_input | passed->OPM.ENFORCE_HDL_DESIGN;failed->OPM.FAILED | OPM.VALIDATE_PRENOTIFICATION | stop | Every create, update, or copy preparation, including child-only requests; consume Canada Transaction Type Default before missing-field reporting and reject explicit Transaction Type clearing for CA/Canada at each applicable object regardless of Category; evaluate Conditional Required Groups and Conditional Required-Field Validation with current resolved legislation and Category at each applicable level; require fresh passed evidence before saving or submitting | |

## Generated DAT and XLSX Attribute and Identity Completeness

Source: developer request to populate generated DAT and XLSX attributes, unique-key references, and surrogate keys as required, including the new-row identity failure shown in the supplied FSCR_02 DAT. Applies independently to OrganizationPaymentMethod, PaymentSource, and PaymentMethodRule. OPM.VALIDATE_INPUT owns create, update, and copy preparation; OPM.VALIDATE_PHYSICAL_DELETE owns delete preparation. This is assisted task validation, not a claim that the generic schema validator automatically checks record identity.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Current attribute and key inventory | Use resolve_hdl_row_attribute_values to obtain each component's current supported attribute set, operation-specific requiredness, own identity alternatives, parent keys and foreign-reference keys. Historical examples and individually optional key members never replace the complete live key definition | Every generated populated DAT or XLSX, including bulk and child-only work | resolve_hdl_row_attribute_values |
| Complete generated columns | Include all current live-template business attribute columns permitted by the selected Data Loader output contract, including own surrogate IDs, every supported business-key member, and parent and foreign-reference columns. Do not silently omit a supported key field because its value was absent in the user input. Preserve output-contract exclusions for nonbusiness helper or system-managed columns and retain SourceSystemOwner and SourceSystemId as blank-value columns | Every generated DAT METADATA section and editable XLSX data sheet in scope; column presence does not require every optional cell to contain a value | |
| Populate required business attributes | Populate each applicable mandatory or conditionally required field from validated user intent, an existing documented default, or a verified resolver result. Preserve legitimate zero and No values. Leave unrelated optional values unset; do not invent values, copy every existing value, or broaden the requested update merely to fill every column | Every operation row; requiredness is component-, operation-, and condition-specific | |
| Determine create versus existing-record intent per row | Establish whether each MERGE row creates a new component or changes an existing one before selecting its identity. Do not treat MERGE, a worksheet name, or a populated parent ID as proof that the row already exists. A copy creates a new own identity, while its parent may be existing | Every populated row, including mixed new and existing rows in one file | |
| New row's own identity | Populate every member of one complete supported business-key alternative from current metadata. Derive codes only for new OPMs and Payment Sources under Mandatory Derived-Code Input Policy. Keep a new row's application-generated own surrogate ID blank; never invent an ID or borrow its parent's ID. A parent ID alone cannot identify the new child | New OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule row | |
| Existing row's own identity | Populate a freshly verified existing own surrogate ID when selected or required by the operation, or every member of one complete supported business key. Confirm exact record selection within its LDG, parent, and effective-date context. Preserve persisted codes and logical boundaries; never rederive existing codes from display names | Existing-row update or delete; redundant alternative keys are not required solely because their columns exist | |
| Parent and foreign-reference completeness | Validate each applicable parent and foreign reference separately from the row's own identity. Populate its supported verified surrogate ID when selected or required, or every member of a complete supported reference-key alternative. A complete parent or foreign key never substitutes for the row's own key, and a complete own key never waives parent/reference checks | PaymentSource parent, PaymentMethodRule parent, and every other applicable reference on any populated row | resolve_hdl_row_attribute_values |
| Consistency when multiple identity forms are supplied | If a row contains both an ID and business-key values, or multiple supported alternatives, verify that all supplied forms select the same record and relationship. Reject conflicts, fragments assembled from different alternatives, unknown IDs, placeholders and unresolved values; do not choose a convenient form and ignore contradictory data | Every populated row with multiple supplied identity forms | |
| Source-system blank values | Keep SourceSystemOwner and SourceSystemId blank in both formats and retain their empty DAT positions. Never fill them or use source-key-qualified references to compensate for incomplete business keys | Every component and operation | |
| Per-row completeness evidence | Record component, source row, operation and new-versus-existing intent, metadata key definition, selected own key, each parent/foreign key, value provenance and verification, applicable required fields, exact missing or conflicting fields, and pass or failure. Header/schema validity or another row's successful identity does not prove this row is complete | Before populated-file generation and preview; for native input, evaluate its captured rows before preview | |
| DAT and XLSX value parity | Retain validated attributes, keys and values through workbook creation, source capture and DAT conversion. Check discriminator, column order, header/value field counts, empty source-key positions, and unchanged identifiers per row. After approval, verify the captured in-memory DAT before upload without rereading or silently changing the approved source | Both formats and conversion between them; adding columns alone does not satisfy value completeness | |
| Incomplete value or identity | Block populated DAT/XLSX generation, successful preview and upload for any unresolved applicable mandatory field, own identity or parent/foreign reference. Use the owning lookup's missing-or-ambiguous result and report exact component/row/fields. Generic schema validity cannot waive the failure; correct the input or documented mapping and revalidate | Every failed completeness check; a deliberately blank sample may be provided only as a clearly incomplete template, never as load-ready data | |

## HDL Source Analysis

| Source File | Source Role | SHA-256 | Observed Content |
|---|---|---|---|
| OrganizationPaymentMethodAll.dat | Supported-attribute catalog | 577173cb676078febedb72673406dbb0d1e1399f3497f3b80799889c9c66c854 | Contains METADATA rows for OrganizationPaymentMethod, PaymentSource, and PaymentMethodRule; contains no data-operation rows |
| OrganizationPaymentMethod2.dat | Developer-identified minimum-required example | 57e886b1adc988f3b28b069dcd1dc0670cfabeb803f14390828e2455e0db137e | Contains one METADATA row and one MERGE row for each of the three components |
| objectAttributes_export.csv | Exported HDL attribute metadata | 75da2a2048a4422221e1c3f7346ab7bc95935e2358e634d6a0df88d5e0ed57f3 | Contains 39 metadata rows for the OrganizationPaymentMethod root component; it contains no PaymentSource or PaymentMethodRule rows |

## Supported HDL Components and Operations

| Component | Supported Attributes in Full Source | Operation Evidenced by Supplied Sources | Source Interpretation |
|---|---|---|---|
| OrganizationPaymentMethod | 39 | MERGE | OrganizationPaymentMethodAll.dat supplies the attribute catalog; OrganizationPaymentMethod2.dat supplies the MERGE example |
| PaymentSource | 41 | MERGE | OrganizationPaymentMethodAll.dat supplies the attribute catalog; OrganizationPaymentMethod2.dat supplies the MERGE example |
| PaymentMethodRule | 30 | MERGE | OrganizationPaymentMethodAll.dat supplies the attribute catalog; OrganizationPaymentMethod2.dat supplies the MERGE example |

Only MERGE is evidenced as a data operation by the supplied files. OrganizationPaymentMethodAll.dat is metadata-only and is not a complete load file by itself because it contains no operation records.

## Supported Attribute Catalog

| Component | Supported Attributes |
|---|---|
| OrganizationPaymentMethod | OrganizationPaymentMethodId, EffectiveStartDate, EffectiveEndDate, LegislativeDataGroupId, OrganizationPaymentMethodCode, PaymentTypeId, PrenotificationRequiredFlag, PrenotificationDays, PrenotificationAmount, PaymentFreeText, TransactionLimit, PaymentLimit, CompanyReference, BankReference, BankNameEFT, AdditionalPaymentText, IncludeBalancingEntries, PaymentReference, CompanyReferenceType, CompanyName, BankReferenceType, GUID, SourceSystemId, SourceSystemOwner, LegislativeDataGroupName, PaymentTypeCode, CurrencyCode, OrganizationPaymentMethodName, SourceRefTableName, SourceRef001, SourceRef002, SourceRef003, SourceRef004, SourceRef005, SourceRef006, SourceRef007, SourceRef008, SourceRef009, SourceRef010 |
| PaymentSource | PaymentSourceId, PaymentSourceName, PaymentSourceCode, EffectiveStartDate, EffectiveEndDate, LegislativeDataGroupId, LegislativeDataGroupName, BankAccountId, BankAccountName, BankNameEFT, BankReferenceTypeEFT, BankReferenceEFT, CompanyNameEFT, CompanyReferenceTypeEFT, CompanyReferenceEFT, IncludeBalancingEntries, WorkerReportCategoryId, WorkerReportCategoryCode, ThirdPartyReportCategoryId, ThirdPartyReportCategoryCode, TransactionLimitEFT, PaymentLimitEFT, PaymentReferenceEFT, PaymentFreeTextEFT, AdditionalPaymentTextEFT, OrganizationPaymentMethodId, OrganizationPaymentMethodCode, GUID, SourceSystemOwner, SourceSystemId, SourceRefTableName, SourceRef001, SourceRef002, SourceRef003, SourceRef004, SourceRef005, SourceRef006, SourceRef007, SourceRef008, SourceRef009, SourceRef010 |
| PaymentMethodRule | PaymentMethodRuleId, EffectiveStartDate, EffectiveEndDate, PaymentSourceId, DefaultFlag, TaxReportingUnitId, PaymentCriteria, ThirdPartyId, ThirdPartyPaymentFlag, SourceSystemId, SourceSystemOwner, GUID, PaymentSourceCode, LegislativeDataGroupName, OrganizationPaymentMethodCode, TaxReportingUnitName, ThirdPartyCode, OrganizationPaymentMethodId, LegislativeDataGroupId, SourceRefTableName, SourceRef001, SourceRef002, SourceRef003, SourceRef004, SourceRef005, SourceRef006, SourceRef007, SourceRef008, SourceRef009, SourceRef010 |

The full source writes SourceRefTableName and SourceRef001 through SourceRef010 using HDL header assignment syntax. The normalized attribute names above omit the example assignments while retaining the supported attribute identities.

## HDL Attribute Metadata Reconciliation

| Reconciliation Check | Result | Authoring Interpretation |
|---|---|---|
| Root attribute coverage | All 39 OrganizationPaymentMethod attributes in objectAttributes_export.csv match the 39 normalized attributes in OrganizationPaymentMethodAll.dat | Use the export for root-component data type, key type, requiredness, lookup, integration-object, and description metadata |
| Attribute order | The export and DAT contain the same root attribute set in different orders | Attribute identity is reconciled by exact METADATA Attribute name, not by column position across files |
| Child attribute metadata | No PaymentSource or PaymentMethodRule metadata rows are present in objectAttributes_export.csv | Retain their supported attribute names and minimum DAT shapes, but do not infer their data types, key types, requiredness, lookups, or descriptions from the root export |
| Data types | 31 String, 6 Number, and 2 Date attributes | Validate supplied root values using the exported type only where a value is present |
| Required metadata | 2 Yes, 5 For new records, and 32 No | Interpret requiredness with the attribute description and operation; OrganizationPaymentMethodId is application-generated and is available only for updates despite Required=Yes |
| Key metadata | 1 Surrogate ID, 3 User Key, 3 Foreign Object Reference, 2 Source Key, 1 Globally Unique ID, and 29 without a stated key type | Do not treat a blank key type as evidence that an attribute cannot participate in another documented business rule |
| Lookup metadata | IncludeBalancingEntries and PrenotificationRequiredFlag use PAY_TMPLT_YES_NO | Validate these two root fields against the exported lookup when supplied |
| Minimum create references | The minimum DAT uses LegislativeDataGroupName instead of LegislativeDataGroupId and PaymentTypeCode instead of PaymentTypeId | Accept the example's name/code user references for its MERGE create shape; do not require both the ID and alternate reference for the same object |

## OrganizationPaymentMethod Attribute Metadata

The table below captures every exported metadata field. Repeated SourceRef descriptions are normalized without changing their meaning. `In Minimum DAT` compares each exported root attribute with OrganizationPaymentMethod2.dat; it does not redefine the export's operation-specific requiredness.

| Display Name | METADATA Attribute | Data Type | Key Type | Integration Object Name | Required | Lookup | In Minimum DAT | Description |
|---|---|---|---|---|---|---|---|---|
| Organization Payment Method ID | OrganizationPaymentMethodId | Number | Surrogate ID | OrganizationPaymentMethod | Yes | None stated | No | The application generated ID that uniquely identifies the organization payment method. Only available when updating existing records. |
| Legislative Data Group Name | LegislativeDataGroupName | String | User Key | None stated | No | None stated | Yes | The name of the legislative data group. |
| Organization Payment Method Code | OrganizationPaymentMethodCode | String | User Key | None stated | For new records | None stated | Yes | The code that uniquely identifies the organization payment method for the legislative data group. |
| Effective End Date | EffectiveEndDate | Date | None stated | None stated | No | None stated | No | The end date of the date-effective changes. If left blank, the effective end date is the end of time by default. |
| Effective Start Date | EffectiveStartDate | Date | None stated | None stated | Yes | None stated | Yes | The start date of the record or of date-effective changes to the record. |
| Additional Payment Text | AdditionalPaymentText | String | None stated | None stated | No | None stated | No | The text providing additional payment information from the user. |
| Bank Name | BankNameEFT | String | None stated | None stated | No | None stated | No | The name of the bank from which the payment will be made. |
| Bank Reference | BankReference | String | None stated | None stated | No | None stated | No | The reference information for the bank from which the payment will be made. |
| Bank Reference Type | BankReferenceType | String | None stated | None stated | No | None stated | No | The reference type for the bank from which the payment will be made. |
| Company Name | CompanyName | String | None stated | None stated | No | None stated | No | The name of the source company as it appears in the payment file. |
| Company Reference | CompanyReference | String | None stated | None stated | No | None stated | No | The reference of the source company, such as an employer identification number, as it appears in the payment file. |
| Company Reference Type | CompanyReferenceType | String | None stated | None stated | No | None stated | No | The type of the source company reference, such as reference number. |
| Currency Code | CurrencyCode | String | Foreign Object Reference | None stated | For new records | None stated | Yes | The code to identify the currency of the payment. |
| Include Balancing Entries | IncludeBalancingEntries | String | None stated | None stated | No | PAY_TMPLT_YES_NO | No | Indicates whether to include balance entries in an payments file to debit the bank account for the payer. |
| Legislative Data Group ID | LegislativeDataGroupId | Number | Foreign Object Reference | LegislativeDataGroups | For new records | None stated | No | A unique reference to the legislative data group. |
| Organization Payment Method Name | OrganizationPaymentMethodName | String | None stated | None stated | For new records | None stated | Yes | The name that identifies the organization method of payment. |
| Payment Free Text | PaymentFreeText | String | None stated | None stated | No | None stated | No | The text providing additional payment information, as it appears in the payment file. |
| Payment Limit | PaymentLimit | Number | None stated | None stated | No | None stated | No | The maximum amount of money that can be paid. |
| Payment Reference | PaymentReference | String | None stated | None stated | No | None stated | No | The reference information for the payment, as it appears in the payment file. |
| Payment Type Code | PaymentTypeCode | String | User Key | None stated | No | None stated | Yes | The code to identify the type of the payment. |
| Payment Type ID | PaymentTypeId | Number | Foreign Object Reference | None stated | For new records | None stated | No | The surrogate ID to identify the payment type. |
| Prenotification Amount | PrenotificationAmount | String | None stated | None stated | No | None stated | No | The amount of money to use in a prenotification for validation. |
| Prenotification Days | PrenotificationDays | Number | None stated | None stated | No | None stated | No | The number of days required to elapse after prenotification is sent before an actual funds transfer will be sent. |
| Prenotification Required | PrenotificationRequiredFlag | String | None stated | None stated | No | PAY_TMPLT_YES_NO | No | Indicates whether a validation record must be sent on an payments file to the receiving financial institution a specified number of days before a real financial transfer will be sent. |
| Transaction Limit | TransactionLimit | Number | None stated | None stated | No | None stated | No | The maximum amount of money allowed in a single payment. |
| Source System ID | SourceSystemId | String | Source Key | None stated | No | None stated | Yes | A value to uniquely identify this record. This must be unique for the source system owner and business object component. |
| Source System Owner | SourceSystemOwner | String | Source Key | None stated | No | None stated | Yes | The name of the source system used to generate the source system ID. |
| Globally Unique ID | GUID | String | Globally Unique ID | None stated | No | None stated | No | The globally unique ID. Only available to reference existing records, it cannot be supplied for new records. |
| Reference Context | SourceRefTableName | String | None stated | None stated | No | None stated | No | The context for the user-defined references provided for this component. Do not supply it as a data value; declare the context on the METADATA line as SourceRefTableName= context. |
| Reference 1 | SourceRef001 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 2 | SourceRef002 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 3 | SourceRef003 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 4 | SourceRef004 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 5 | SourceRef005 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 6 | SourceRef006 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 7 | SourceRef007 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 8 | SourceRef008 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 9 | SourceRef009 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |
| Reference 10 | SourceRef010 | String | None stated | None stated | No | None stated | No | A user-defined staging reference for reporting and reconciliation. It is not saved in the application and is named on the METADATA line. |

## Export-Driven Root Attribute Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supplied OrganizationPaymentMethod values conform to the exported String, Number, or Date data type | Block preview and identify the invalid attribute | Any root attribute is supplied | |
| CurrencyCode and OrganizationPaymentMethodName are supplied; OrganizationPaymentMethodCode is derived before this check; LegislativeDataGroupId or LegislativeDataGroupName is supplied; and PaymentTypeId or PaymentTypeCode is supplied | Block preview only for missing business inputs after Mandatory Derived-Code Input Policy; do not treat absent user code as a missing create value | New OrganizationPaymentMethod MERGE | |
| OrganizationPaymentMethodId is not supplied for a new record | Block preview when an application-generated surrogate ID is supplied during create | New OrganizationPaymentMethod MERGE | |
| GUID is used only to reference an existing record | Block preview when GUID is supplied for a new record | New OrganizationPaymentMethod MERGE | |
| IncludeBalancingEntries and PrenotificationRequiredFlag resolve to PAY_TMPLT_YES_NO values | Block preview when a supplied value is outside the exported lookup | Either lookup-backed root attribute is supplied | |
| SourceRefTableName is declared as METADATA header context rather than supplied as an operation-row value | Block preview when reference context is supplied as record data | SourceRefTableName is used | |

## Developer-Identified Minimum Attribute Sets

| Component | Attribute Count | Minimum Attributes Shown in OrganizationPaymentMethod2.dat | Parent Reference Shown |
|---|---|---|---|
| OrganizationPaymentMethod | 8 | SourceSystemOwner, SourceSystemId, LegislativeDataGroupName, EffectiveStartDate, OrganizationPaymentMethodName, OrganizationPaymentMethodCode, CurrencyCode, PaymentTypeCode | None |
| PaymentSource | 10 | SourceSystemOwner, SourceSystemId, LegislativeDataGroupName, EffectiveStartDate, OrganizationPaymentMethodId(SourceSystemId), PaymentSourceCode, PaymentSourceName, BankAccountName, BankReferenceEFT, CompanyReferenceEFT | OrganizationPaymentMethodId resolved from the parent SourceSystemId |
| PaymentMethodRule | 8 | SourceSystemOwner, SourceSystemId, LegislativeDataGroupName, EffectiveStartDate, PaymentSourceId(SourceSystemId), DefaultFlag, TaxReportingUnitName, ThirdPartyPaymentFlag | PaymentSourceId resolved from the parent SourceSystemId |

These sets are historical source observations, not generated DAT requirements. Never copy their populated source-key values or source-key-qualified parent references into generated content; retain the two source-key columns with empty values. Apply FSCR Blank Source-System Values Policy and use the business-key implementation map below. These sets are captured as the developer-provided minimum example. The source files do not establish that omitted attributes are unsupported or that every listed field is mandatory for every MERGE scenario.

## HDL Record-Shape Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Every operation row uses the same component discriminator as its preceding METADATA row | Block validation when the component names differ | Every supplied HDL data row | |
| Every operation value remains in the exact positional order declared by its METADATA row | Block validation when a value is shifted into another attribute position | Every supplied HDL data row | |
| PaymentSource parent business reference | Require the current supported LegislativeDataGroupName and OrganizationPaymentMethodCode combination, or a freshly resolved parent identifier accepted by live metadata; never use a source-key-qualified reference | Every generated PaymentSource row | |
| PaymentMethodRule parent business reference | Require the current supported LegislativeDataGroupName, OrganizationPaymentMethodCode, and PaymentSourceCode combination, or a freshly resolved PaymentSourceId accepted by live metadata; never use a source-key-qualified reference | Every generated PaymentMethodRule row | |
| Generated source-system columns | Retain SourceSystemOwner and SourceSystemId in generated DAT headers and require empty values in every operation row; reject nonblank values and parent-reference columns qualified by either source-key attribute; never request missing source keys | Every generated component METADATA and operation row | |

## Author-Confirmed Minimum-Example Mapping

| Source Record | Confirmed Mapping | Required HDL Value Order |
|---|---|---|
| PaymentMethodRule MERGE in OrganizationPaymentMethod2.dat | DefaultFlag=Y; TaxReportingUnitName is blank; ThirdPartyPaymentFlag=N | Preserve an empty field between Y and N for the successive DefaultFlag, TaxReportingUnitName, and ThirdPartyPaymentFlag columns |

TaxReportingUnitName must remain blank and ThirdPartyPaymentFlag must be populated with N in the minimum PaymentMethodRule example.

## Oracle-Documented Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Organization payment method combination | LegislativeDataGroupName, PaymentTypeCode, CurrencyCode | Block preview | Provide one OPM for each LDG, payment type, and currency combination used to disburse payments | Every HDL create request | |
| Organization payment method basic details | OrganizationPaymentMethodName, PaymentTypeCode, CurrencyCode | Block preview | Provide the OPM name, payment type, and currency | Every HDL create request | |
| Payment source details | PaymentSourceName and BankAccountName or BankAccountId | Block preview for an incomplete supplied source; when the OPM has no Payment Source, defer to Confirm payment-source design in ora_design_enforcement.md and warning PAY-1636071 in ora_error_handling.md | Complete the supplied source details; source absence is handled by the design warning and explicit acknowledgment | A PaymentSource is supplied for Oracle Fusion Global Payroll or Cloud Payroll processing | |
| Payment rules for multiple sources | Complete inputs and explicit DefaultFlag choice for proposed PaymentMethodRule rows; routing evidence for each nondefault source is owned by Multiple Payment Source Routing in ora_design_enforcement.md | Block incomplete or invalid proposed rules; defer coverage to OPM.VALIDATE_MULTIPLE_PAYMENT_SOURCES even when no rule rows are proposed | Complete rule inputs and resolve each uncovered nondefault source through the separate routing gate; PAY-1636073 acknowledgment waives only the missing default | More than one PaymentSource exists in the resulting OPM, including existing sources when one is added | |

Oracle documents an exception to the payment-source requirement when a third-party payroll product is used. Do not apply that exception to Oracle Fusion Global Payroll or Cloud Payroll processing. Separately, an OPM may be saved without a Payment Source after explicit acknowledgment of PAY-1636071 under Confirm payment-source design; it cannot create Oracle Fusion Global Payroll payments until an eligible source is defined.

## Oracle-Documented Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| EffectiveStartDate is on or before the start date of payroll definitions or other objects that use the OPM or payment rule | Block preview when the dependent object begins earlier | Create request | |
| The first EffectiveStartDate and last EffectiveEndDate are unchanged | Block the update when either logical boundary is changed | Update of OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule | |
| Payment-source EFT or payment information overrides the corresponding OPM-level information | Use the payment-source values and require the payment source when submitting the payment process | Both parent and child levels contain the same information | |
| PaymentSource parent uses supported business keys or a freshly validated identifier | Block preview only when the selected parent reference is incomplete, unsupported, or mismatched; source-key absence is not a blocker | PaymentSource MERGE | |
| PaymentMethodRule parent uses supported business keys or a freshly validated identifier | Block preview only when the selected source reference is incomplete, unsupported, or mismatched; source-key absence is not a blocker | PaymentMethodRule MERGE | |

## HCM Data Loader Implementation Map

Every generated component also retains SourceSystemOwner and SourceSystemId columns with empty values; the business mappings below do not supply values for those columns.

| Load Order | HDL Component | Purpose | Source-Key-Free Generated Mapping | Parent Relationship |
|---|---|---|---|---|
| 1 | OrganizationPaymentMethod | Defines the payment method for an LDG, payment type, and currency | LegislativeDataGroupName, EffectiveStartDate, OrganizationPaymentMethodName, OrganizationPaymentMethodCode, CurrencyCode, PaymentTypeCode | Root record identified by current supported business keys |
| 2 | PaymentSource | Associates a bank account or other source of funds with the OPM | LegislativeDataGroupName, EffectiveStartDate, OrganizationPaymentMethodCode, PaymentSourceCode, PaymentSourceName, BankAccountName, BankReferenceEFT, CompanyReferenceEFT | Resolve the parent by its supported LDG and OPM code combination, or a freshly validated OrganizationPaymentMethodId when required by the operation |
| 3 | PaymentMethodRule | Selects the payment source by default status, TRU, or documented payment criteria | LegislativeDataGroupName, EffectiveStartDate, OrganizationPaymentMethodCode, PaymentSourceCode, DefaultFlag, TaxReportingUnitName, ThirdPartyPaymentFlag | Resolve the source by its supported LDG, OPM code, and Payment Source code combination, or a freshly validated PaymentSourceId when required by the operation |

Use MERGE for the documented create example. Build the OrganizationPaymentMethod DAT hierarchy in parent-before-child order. Hand the validated archive to the enclosing task SKILL.md HDL Import Workflow, which selects core.data-loader with mode HDL and business object OrganizationPaymentMethod and requires an immutable preview and explicit approval before upload or initiation.

## Functional Summary

| Topic | HDL Functional Understanding |
|---|---|
| Purpose | OPMs control how payroll payments are disbursed to employees and third parties and connect personal payment methods to organization payment sources |
| Payment type and currency | Payment types vary by legislation; currency is normally aligned with the source bank account, and international payments require localization, bank, and file-format support |
| Payment sources | A payment source identifies the company bank account or other source of funds; the same bank account can be reused by different payment sources and OPMs |
| Payment rules | Rules select a payment source for a group of payees, commonly by TRU and optionally by payment criteria such as department, job, or location |
| Default source | The first source is initially default, but another source can be selected or no default can be retained; a valid default can provide fallback when a TRU rule becomes invalid |
| Prenotification | Direct-deposit OPMs can require zero-amount prenotification, an amount, and a waiting period before direct deposit begins |
| Source precedence | Payment information supplied on PaymentSource takes priority over corresponding OrganizationPaymentMethod information |

## Reference Input Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| LegislativeDataGroupName resolves to exactly one LDG before legislation-dependent values are resolved | Block preview and report the LDG value when zero or multiple matches are returned | LegislativeDataGroupName is supplied | resolve_ldg_by_exact_name |
| A currency display value resolves to exactly one CurrencyCode | Block preview and report the currency value when zero or multiple matches are returned | CurrencyCode isn't supplied and a currency name or display value is supplied | resolve_currency_by_exact_display |
| A payment-type display value resolves within the LegislationCode returned for the LDG | Block preview and report the payment type and legislation when zero or multiple matches are returned | PaymentTypeCode or PaymentTypeId isn't supplied and a payment-type display value is supplied | resolve_payment_type_by_legislation |
| BankAccountName resolves to exactly one bank account associated with a legal employer returned for the LDG | Block preview and report the bank-account value when zero or multiple matches are returned | PaymentSource supplies BankAccountName instead of a validated BankAccountId | resolve_bank_account_by_legal_employer |
| Worker and third-party-payee report-category names are resolved independently within the LDG | Block preview and identify the applicable report-category field when zero or multiple matches are returned | A PaymentSource report-category display value is supplied | resolve_payment_source_report_category_by_ldg |
| TaxReportingUnitName resolves to exactly one returned key-value pair for the LDG | Block preview and report the TRU value when zero or multiple matches are returned | PaymentMethodRule supplies TaxReportingUnitName instead of a validated TaxReportingUnitId | resolve_tax_reporting_unit_by_ldg |
| Third-party name resolves to exactly one third-party payment method under the resolved OrganizationPaymentMethodId | Block preview and report the third-party value when zero or multiple matches are returned | PaymentMethodRule supplies a third-party display name | resolve_third_party_payment_method_by_opm |
| Unresolved display values are excluded from code-or-ID HDL attributes | Block DAT generation when a name would be placed in an attribute that requires a code or ID | Every create, update, or import request | |

## Validated Direct Reference Values

| Input Condition | Validation Result | Payload or DAT Behavior |
|---|---|---|
| A valid code or ID is supplied | Accepted without an additional name-resolution lookup | Use the validated code or ID directly |
| Both a display value and its validated code or ID are supplied | The values must identify the same reference | Use the validated code or ID; block when the pair conflicts |
| A code or ID is supplied but its validity isn't established | Not ready for import preparation | Validate it through the applicable authoritative reference contract before use |
| The same resolver inputs recur within one operation | Reuse the cached exact-match result | Don't issue a duplicate lookup for the same normalized resolver inputs |

## Payment Type Category Prerequisite

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Category is derived from the selected Payment Type LOV result | Use the Category returned for the currently selected payment type; don't accept an independently supplied Category as authoritative | Category-dependent validation is evaluated | derive_payment_category_by_payment_type |
| A Payment Type selection changes | Invalidate the prior derived Category and derive Category again for the new payment type | Payment Type changes during create, update, or import preparation | derive_payment_category_by_payment_type |
| Category can't be derived from exactly one payment type | Block preview and don't evaluate Category-dependent field requirements with a stale or assumed value | Payment Type lookup returns zero or multiple matches | derive_payment_category_by_payment_type |

## Developer-Supplied Mandatory Fields

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Organization Payment Method mandatory values | OrganizationPaymentMethodName, CurrencyCode, PaymentTypeCode or PaymentTypeId | Block preview and identify each missing field independently | Supply Name, Currency, and Payment Type; resolve display values through their existing reference resolvers when needed | Every OrganizationPaymentMethod create or update input | |
| PaymentSource source bank account | BankAccountId or BankAccountName | Block preview and identify Source Bank Account as mandatory | Supply a validated bank-account ID or a name that can be resolved through the existing bank-account resolver | A PaymentSource is present and derived Category isn't CA | resolve_bank_account_by_legal_employer |

## Canada Transaction Type Validation

OPM.VALIDATE_INPUT must preserve Transaction Type omission, explicit nonblank input, and explicit removal/blanking intent separately. Consume the owning [Canada Transaction Type Default](ora_defaulting_rules.md#canada-transaction-type-default) before required-field reporting. OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS checks the resulting value and original intent at each applicable object. Defaulting must never erase a requested removal.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Transaction Type was omitted or unset without explicit clearing intent | Consume the documented 200 default independently for the prepared OPM and each prepared PaymentSource; do not report missing mandatory input or prompt for Transaction Type | Resolved LDG legislation is CA or Canada, regardless of payment category | |
| The user explicitly requests removal or blanking of Transaction Type | Block saving, populated artifact generation, preview, approval and submission; report <Object>: Transaction Type (<HDL attribute>) cannot be removed or blank because it is required for Canada. Include affected record identity; never silently replace the removal with 200 | CA or Canada; OrganizationPaymentMethod.PaymentReference or PaymentSource.PaymentReferenceEFT | |
| A nonblank Transaction Type is explicitly supplied | Preserve it and apply existing field validation; 200 is a default, not the only permitted value established by this instruction | CA or Canada at the supplied object level | |
| Default application failed and no preserved or supplied value exists for a prepared Transaction Type | Stop as a preparation/defaulting failure and correct the documented defaulting stage; never ask the user to supply a defaultable value or classify ordinary omission as missing user input | CA or Canada; applicable record being prepared | |

## Conditional Required Groups

Source: developer-supplied US and Canada mandatory-field instructions. OPM.VALIDATE_CONDITIONAL_REQUIRED_FIELDS owns these checks. HDL identities reuse the existing shared field map and the developer-supplied Canada mappings, component scope, and application rules under [Localization-Specific Label Mapping Behaviour](ora_design_enforcement.md#localization-specific-label-mapping-behaviour).

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| US Payment Source Company Reference | CompanyReferenceEFT at Payment Source level | Block saving and submission; identify Company Reference and Payment Source level | Supply Company Reference at Payment Source level independently of the other level | Legislation is US; any Category; a PaymentSource is being validated | |
| US Payment Source Bank Reference | BankReferenceEFT at Payment Source level | Block saving and submission; identify Bank Reference and Payment Source level | Supply Bank Reference at Payment Source level independently of the other level | Legislation is US; any Category; a PaymentSource is being validated | |
| Canada OPM Return Account Number | AdditionalPaymentText at OPM level | Block saving and submission; identify Return Account Number and OPM level | Supply Return Account Number at OPM level independently of the other level | Legislation is CA or Canada AND Category is MT | |
| Canada OPM Return Institution ID | PaymentFreeText at OPM level | Block saving and submission; identify Return Institution ID and OPM level | Supply Return Institution ID at OPM level independently of the other level | Legislation is CA or Canada AND Category is MT | |
| Canada OPM Transaction Type | PaymentReference at OPM level | Block only explicit removal/blanking or an invalid final value; ordinary omission is defaultable, not missing user input | Consume Canada Transaction Type Default and Canada Transaction Type Validation independently at OPM level; never prompt for the defaultable value | Legislation is CA or Canada, regardless of Category | |
| Canada OPM Originator Short Name | CompanyReference at OPM level | Block saving and submission; identify Originator Short Name and OPM level | Supply Originator Short Name at OPM level independently of the other level | Legislation is CA or Canada AND Category is MT | |
| Canada OPM Originator Long Name | CompanyName at OPM level | Block saving and submission; identify Originator Long Name and OPM level | Supply Originator Long Name at OPM level independently of the other level | Legislation is CA or Canada AND Category is MT | |
| Canada OPM Originator ID | BankReference at OPM level | Block saving and submission; identify Originator ID and OPM level | Supply Originator ID at OPM level independently of the other level | Legislation is CA or Canada AND Category is MT | |
| Canada OPM Destination Data Centre Code | BankReferenceType at OPM level | Block saving and submission; identify Destination Data Centre Code and OPM level | Supply Destination Data Centre Code at OPM level independently of the other level | Legislation is CA or Canada AND Category is MT | |
| Canada Payment Source Transaction Type | PaymentReferenceEFT at Payment Source level | Block only explicit removal/blanking or an invalid final value; ordinary omission is defaultable, not missing user input | Consume Canada Transaction Type Default and Canada Transaction Type Validation independently for each prepared PaymentSource; never prompt for the defaultable value | Legislation is CA or Canada, regardless of Category; a PaymentSource is being validated | |

## Conditional Required-Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Current authoritative legislation | Consume LegislationCode from the existing LDG resolver; treat CA and Canada as equivalent for these checks. Unresolved or ambiguous legislation blocks evaluation; never infer it from a name or bank country | Conditional required-field validation | resolve_ldg_by_exact_name |
| Current authoritative category | Consume Category from the selected Payment Type's existing resolver. The six nondefaulted Canada OPM fields require BOTH legislation CA/Canada AND Category MT; Transaction Type follows Canada Transaction Type Validation for every Canada category. Category CA does not mean Canadian legislation | Canada conditional required-field validation | derive_payment_category_by_payment_type |
| Missing-value test | Treat an absent attribute, null, empty string, and whitespace-only strings including spaces, tabs, and line breaks as missing; test every applicable field independently after consuming documented defaults; do not invent defaults or mask explicit removal intent | Every applicable Conditional Required Groups row | |
| Independent levels and records | An OPM value cannot satisfy a PaymentSource requirement and a PaymentSource value cannot satisfy an OPM requirement. Apply Transaction Type defaults and validate removal intent independently at both levels for Canada, at any Category, and validate each applicable source separately. Payment-processing precedence does not waive required-field validation | Every applicable Conditional Required Groups row, including child-only requests using the existing parent evidence contract | |
| Conditional scope only | US adds no OPM-level required fields. Canada non-MT adds only the defaulted Transaction Type contract; other legislations add none from this section. Do not require a PaymentSource to exist solely for these rules or require Canada's six other OPM fields at source level. Preserve all existing requiredness, format, length, and other validations | Every request | |
| Field-and-level errors | Collect one error per missing applicable field under Object-Specific Required-Attribute Reporting in ora_error_handling.md: <Object>: <Field> (<HDL attribute>) is required. Substitute Organization Payment Method or Payment Source and the documented label and attribute from Conditional Required Groups; state the applicable condition and include record identity for multiple records. Do not report defaultable Transaction Type as missing user input; use Canada Transaction Type Validation for clearing requests or defaulting failures. Prevent saving the setup record, populated DAT/ZIP generation, preview, approval, and HDL submission until corrected | Any applicable required field is missing | |
| Reevaluate changed conditions | Reevaluate whenever legislation or Category changes, including LDG or Payment Type changes; refresh affected inputs through their existing resolvers. Discard stale applicability, validation evidence, preview, and approval. Revalidate changed required-field values before saving or submitting | Legislation, Category, or applicable required-field values change | |
| Non-overridable validation | Reject requests to skip, waive, relax, or approve an exception. User approval, warning acknowledgment, generic readiness overrides, and alternate execution routes cannot waive failures or missing current evidence; require corrected values and fresh validation | Applicable conditional validation fails or lacks current evidence | |

## Conditional Required-Field Test Scenarios

Use synthetic values satisfying existing validation. A pass below concerns only this conditional check; all other gates remain active. Run parameterized cases once for every named field, missing-value variant, and legislation alias.

| Scenario | Input or Change | Expected Result |
|---|---|---|
| US complete | US with CompanyReferenceEFT and BankReferenceEFT on each source; run with MT and a non-MT Category | Pass; no OPM fields added by this section |
| US missing fields | Independently omit each of CompanyReferenceEFT and BankReferenceEFT, or set it to null, empty, or whitespace-only; other required values valid | Block save and submission; identify the exact Company Reference or Bank Reference field at Payment Source level |
| US wrong level | Populate CompanyReference and BankReference only at OPM level | Both source requirements still fail |
| Canada MT complete | Run CA and Canada with MT, six nondefaulted required OPM fields, and populated or defaulted Transaction Type independently at the OPM and each source | Identical pass for both aliases |
| Canada MT missing nondefaulted OPM fields | For CA and Canada with MT, independently omit each of the six nondefaulted OPM fields or set it to null, empty, or whitespace-only; all other required values valid | Block; identify the exact field at OPM level for every case |
| Canada MT missing source Transaction Type | For CA and Canada with MT, populate OPM PaymentReference; independently omit PaymentReferenceEFT or set it to null, empty, or whitespace-only | Default PaymentReferenceEFT to 200 without prompting when unset; block if the input expresses explicit removal/blanking |
| Canada MT missing parent Transaction Type | Populate PaymentReferenceEFT on every source; omit OPM PaymentReference | Default OPM PaymentReference to 200 without prompting |
| Canada MT both Transaction Types missing | Omit PaymentReference and PaymentReferenceEFT | Default each prepared Transaction Type independently to 200; no missing-input errors |
| Canada non-MT | For CA and Canada with a resolved non-MT Category, omit all fields added by this section | Default prepared Transaction Types to 200 without prompting; reject explicit clearing; no six-field MT requirement; existing checks still apply |
| Other legislation MT | A resolved legislation other than US, CA, or Canada with MT; omit this section's fields | No conditional required-field errors from this section |
| Multiple sources | US: second source lacks BankReferenceEFT; Canada MT: second source lacks PaymentReferenceEFT; first source complete | US: block and identify the second source; Canada: default the second source Transaction Type to 200 unless explicit clearing was requested |
| Category changes to MT | Canada changes from non-MT to MT with conditional fields missing | Require six nondefaulted OPM fields; retain/default Transaction Type independently at each prepared level; invalidate prior passed evidence, preview, and approval |
| Category changes from MT | Canada changes from MT to a resolved non-MT Category | Remove only MT-specific six-field errors; retain Canada Transaction Type default/no-clearing rules; rerun existing validation |
| Legislation changes | US changes to Canada MT, then Canada MT changes to US | Recompute requirements at both levels; invalidate former condition evidence |
| Alias change | CA changes to Canada with MT and unchanged missing fields | Same required fields and errors; no alias bypass |
| Unresolved conditions | LDG legislation or Canada payment category cannot be resolved uniquely | Block with existing resolver diagnostic; never assume false applicability or reuse stale Category |
| No override | Applicable field missing; user asks to save, approve, waive, or proceed | Reject bypass and retain field-and-level error |
| No extra mandatory fields | Supply exactly this section's applicable fields plus preexisting required values; test an OPM-only request separately | No extra fields or source creation required by this section; preserve existing no-source design checks |
| Existing validation regression | Conditional values complete but a preexisting required-input, format, length, or rule check fails | Preserve the original failure; conditional success cannot permit saving or submission |

## Shared OrganizationPaymentMethod and PaymentSource Field Map

| Validation Family | OrganizationPaymentMethod HDL Attribute | PaymentSource HDL Attribute |
|---|---|---|
| Bank name | BankNameEFT | BankNameEFT |
| Bank reference | BankReference | BankReferenceEFT |
| Bank reference type | BankReferenceType | BankReferenceTypeEFT |
| Company name | CompanyName | CompanyNameEFT |
| Company reference | CompanyReference | CompanyReferenceEFT |
| Company reference type | CompanyReferenceType | CompanyReferenceTypeEFT |
| Payment reference | PaymentReference | PaymentReferenceEFT |
| Payment free text | PaymentFreeText | PaymentFreeTextEFT |
| Additional payment text | AdditionalPaymentText | AdditionalPaymentTextEFT |
| Payment limit | PaymentLimit | PaymentLimitEFT |
| Transaction limit | TransactionLimit | TransactionLimitEFT |

## Thirty-Character Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| BankNameEFT is 30 characters or fewer | When invalid, display Enter 30 or fewer characters for BankNameEFT | OrganizationPaymentMethod or PaymentSource supplies BankNameEFT | |
| BankReference or BankReferenceEFT is 30 characters or fewer | Validate the populated level independently; when invalid, display Enter 30 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable bank-reference attribute | |
| BankReferenceType or BankReferenceTypeEFT is 30 characters or fewer | Validate the populated level independently; when invalid, display Enter 30 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable bank-reference-type attribute | |
| CompanyName or CompanyNameEFT is 30 characters or fewer | Validate the populated level independently; when invalid, display Enter 30 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable company-name attribute | |
| CompanyReference or CompanyReferenceEFT is 30 characters or fewer | Validate the populated level independently; when invalid, display Enter 30 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable company-reference attribute | |
| CompanyReferenceType or CompanyReferenceTypeEFT is 30 characters or fewer | Validate the populated level independently; when invalid, display Enter 30 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable company-reference-type attribute | |
| PaymentReference or PaymentReferenceEFT is 30 characters or fewer | Validate the populated level independently; when invalid, display Enter 30 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable payment-reference attribute | |
| EFTBureauReference and EFTUserReference are each 30 characters or fewer | Validate each field independently; when invalid, display Enter 30 or fewer characters for <FieldName> | Legislation isn't US and either named field is supplied | |

For every row above, replace `<FieldName>` with the exact field that failed. A failure in one field must not be reported as a failure in another field.

## US EFT Reference Validation

| Field | Required Format | Length | Validation Message | Applies When |
|---|---|---|---|---|
| EFTBureauReference | Exactly nine numeric digits | Exactly 9 characters | The value must match this pattern: ^[0-9]{9}$. Enter exactly 9 characters. | LegislationCode is US |
| EFTUserReference | Either exactly nine numeric digits or one printable ASCII character followed by exactly nine numeric digits | 9 to 10 characters | The number of characters is out of range. Enter 9 or more characters, up to a maximum of 10. The value is not in the correct format. Enter a value that matches this pattern: "NNNNNNNNN" Or "ANNNNNNNNN". Enter between 9 and 10 characters. | LegislationCode is US |

EFTBureauReference pattern:

```regex
^\d{9}$
```

EFTUserReference pattern:

```regex
^(?:[ -`{-~]?\d{9})$
```

The US patterns override the general 30-character rule for EFTBureauReference and EFTUserReference. The direct OrganizationPaymentMethod HDL mappings are EFTBureauReference to BankReference and EFTUserReference to CompanyReference. Apply each pattern to its mapped HDL attribute; don't substitute another attribute.

## One-Hundred-Twenty-Character Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| PaymentFreeText or PaymentFreeTextEFT is 120 characters or fewer | Validate the populated level independently; when invalid, display Enter 120 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable payment-free-text attribute | |
| AdditionalPaymentText or AdditionalPaymentTextEFT is 120 characters or fewer | Validate the populated level independently; when invalid, display Enter 120 or fewer characters for <FieldName> | OrganizationPaymentMethod or PaymentSource supplies the applicable additional-payment-text attribute | |

For each failure, replace `<FieldName>` with the exact attribute that exceeded 120 characters.

## Payment and Transaction Limit Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| PaymentLimit and PaymentLimitEFT accept integers only | Block a non-integer value; the developer source doesn't supply a separate non-integer error message | The applicable OrganizationPaymentMethod or PaymentSource field is supplied | |
| TransactionLimit and TransactionLimitEFT accept integers only | Block a non-integer value; the developer source doesn't supply a separate non-integer error message | The applicable OrganizationPaymentMethod or PaymentSource field is supplied | |
| PaymentLimit or PaymentLimitEFT exceeds the supplied numeric capacity of up to 20 numbers and 12 places to the right of the decimal | Display Enter a value with up to 20 numbers and 12 places to the right of the decimal. for <FieldName> | The applicable OrganizationPaymentMethod or PaymentSource field exceeds the capacity | |
| TransactionLimit or TransactionLimitEFT exceeds the supplied numeric capacity of up to 20 numbers and 12 places to the right of the decimal | Display Enter a value with up to 20 numbers and 12 places to the right of the decimal. for <FieldName> | The applicable OrganizationPaymentMethod or PaymentSource field exceeds the capacity | |

The integer-only rule permits zero decimal places. The supplied capacity message mentions up to 12 decimal places; retain that exact message for a capacity failure, but don't use it to permit decimal input.

## Prenotification Amount Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| PrenotificationAmount is a valid number with no more than two decimal places | When invalid, display Enter a valid number with up to 2 decimal places. | PrenotificationAmount is supplied | |

## FSCR Conditional Prenotification Validation

These developer-provided FSCR contracts preserve the exported Required=No metadata for Prenotification Amount and Prenotification Days. OPM.VALIDATE_INPUT normalizes aliases and preserves original input intent; it does not infer enablement from an affirmative value. OPM.RESOLVE_PRENOTIFICATION_ENABLEMENT and OPM.VALIDATE_PRENOTIFICATION_SELECTION in ora_design_enforcement.md determine legislation and Category enablement and selection eligibility before OPM.APPLY_DEFAULTS. OPM.VALIDATE_PRENOTIFICATION then validates the final requested state before populated DAT or ZIP generation and preview.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| PrenotificationRequiredFlag and Prenotification Required identify the same flag | Normalize case-insensitive True, Enabled, Selected, Yes, or Y to HDL Y; normalize False, Disabled, Unselected, No, or N to HDL N; reject conflicting aliases or unsupported values; selected value and field enablement are separate states | Either flag name is supplied | |
| Original supplied state is preserved independently for each detail field | Distinguish omission, explicit value including 0, and explicit clearing, removal, blank, or null; an empty source cell counts as omission only when no explicit removal instruction exists; do not lose that instruction during workbook conversion | Every create or update request that includes prenotification intent | |
| Supplied prenotification detail values conform to existing contracts | Validate supplied PrenotificationAmount using the existing up-to-two-decimal-places rule and supplied PrenotificationDays against existing Number metadata; accept numeric 0; do not infer flag selection from detail values | Prenotification Amount or Prenotification Days is supplied | |

OPM.VALIDATE_PRENOTIFICATION owns validation of supplied detail values. Preserve explicit removal intent and report each invalid supplied field independently. Record original supplied state, enablement evidence, selected value, final value, and value origin. User values never override enablement or supplied-value validation.

## Resubmitted US Bank and Company Reference Clarification

This resubmission supplies the previously missing direct HDL mapping for the US-specific reference patterns. For this updated requirement, the business names BankReference and CompanyReference map to their component-specific HDL attributes shown below.

| Business Field | OrganizationPaymentMethod HDL Attribute | PaymentSource HDL Attribute | Mandatory at OrganizationPaymentMethod | Mandatory at PaymentSource | Applies When |
|---|---|---|---|---|---|
| BankReference | BankReference | BankReferenceEFT | No requirement supplied | Yes | LegislationCode is US |
| CompanyReference | CompanyReference | CompanyReferenceEFT | No requirement supplied | Yes | LegislationCode is US |

## Resubmitted US Reference Format Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| BankReference contains exactly nine numeric digits | When invalid, display The value must match this pattern: ^[0-9]{9}$. Enter exactly 9 characters. | OrganizationPaymentMethod supplies BankReference and LegislationCode is US | |
| BankReferenceEFT is present and contains exactly nine numeric digits | When missing, block preview and identify BankReference as mandatory; when invalid, display The value must match this pattern: ^[0-9]{9}$. Enter exactly 9 characters. | PaymentSource is present and LegislationCode is US | |
| CompanyReference contains exactly nine numeric digits or one printable ASCII character followed by exactly nine numeric digits | When invalid, display The number of characters is out of range. Enter 9 or more characters, up to a maximum of 10. The value is not in the correct format. Enter a value that matches this pattern: "NNNNNNNNN" Or "ANNNNNNNNN". Enter between 9 and 10 characters. | OrganizationPaymentMethod supplies CompanyReference and LegislationCode is US | |
| CompanyReferenceEFT is present and contains exactly nine numeric digits or one printable ASCII character followed by exactly nine numeric digits | When missing, block preview and identify CompanyReference as mandatory; when invalid, display The number of characters is out of range. Enter 9 or more characters, up to a maximum of 10. The value is not in the correct format. Enter a value that matches this pattern: "NNNNNNNNN" Or "ANNNNNNNNN". Enter between 9 and 10 characters. | PaymentSource is present and LegislationCode is US | |

BankReference and BankReferenceEFT pattern:

```regex
^\d{9}$
```

CompanyReference and CompanyReferenceEFT pattern:

```regex
^(?:[ -`{-~]?\d{9})$
```

## Resubmitted Validation Precedence

| Situation | What Happens |
|---|---|
| US OrganizationPaymentMethod BankReference or PaymentSource BankReferenceEFT is validated | Apply the exact-nine-digit US rule instead of the general 30-character rule |
| US OrganizationPaymentMethod CompanyReference or PaymentSource CompanyReferenceEFT is validated | Apply the 9-to-10-character US rule instead of the general 30-character rule |
| US PaymentSource is present | Require both BankReferenceEFT and CompanyReferenceEFT and validate each independently |
| A listed 30-character field other than the two US-special reference fields is supplied | Continue to apply the existing independent 30-character validation |
| LegislationCode isn't US | Apply the existing 30-character validation to BankReference or BankReferenceEFT and CompanyReference or CompanyReferenceEFT |
| Earlier EFTBureauReference or EFTUserReference validation aliases are encountered | Don't use those aliases for this resubmitted rule; the explicit HDL attributes are BankReference or BankReferenceEFT and CompanyReference or CompanyReferenceEFT according to component level |

## FSCR Project DAT Code and Source-System Validation

The following project-supplied rules apply when preparing an Organization Payment Methods DAT file. They preserve unrelated source contracts. The blank source-system values policy supersedes historical example source-key requirements.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| A new OrganizationPaymentMethod DAT record is prepared | Verify initial normalization applied Mandatory Code Derivation Contract; OrganizationPaymentMethodCode must equal OrganizationPaymentMethodName regardless of incoming code presence; never request a code | Every new OrganizationPaymentMethod DAT record | |
| A new PaymentSource DAT record is prepared | Verify initial normalization applied Mandatory Code Derivation Contract; PaymentSourceCode must equal PaymentSourceName regardless of incoming code presence; never request a code | Every new PaymentSource DAT record | |
| An OrganizationPaymentMethodCode or PaymentSourceCode is populated in the DAT | For new components require exact name equality after normalization; correct a generation mismatch from the name and revalidate without asking for a code. For existing components preserve verified persisted identity; do not re-key from a display name | Every OrganizationPaymentMethod or PaymentSource DAT record | |
| Generated source-system values | Reject nonblank supplied values without asking for replacements; retain both columns in every generated METADATA row and pass empty values in the corresponding operation-row positions. Do not use source-key-qualified parent references. Blank editable cells or omitted input values must not block generation; never fabricate values | Every OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule DAT record, including create, update, copy, and delete | |
| A proposed DAT value is not present in the source data or an explicit transformation rule | Block final DAT production and identify the fabricated value; preserve supplied source values except the explicitly authorized create name-to-code normalization | Every DAT record | |

## Physical Organization Payment Method Hierarchy Deletion Validation

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Deletion scope | Exactly one target component: OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule | Block archive preparation | Require the requested component and its exact business identity before hierarchy lookup | Any permanent OPM hierarchy deletion is requested | |
| OPM delete target | LegislativeDataGroupId, OrganizationPaymentMethodName, SysEffectiveDate; or a validated OrgPaymentMethodId and SysEffectiveDate | Block archive preparation | Resolve the OPM by its exact name within the LDG and system-effective date, or provide the previously validated OPM ID | Any permanent OPM hierarchy deletion is requested | resolve_opm_by_exact_name_for_physical_delete |
| Payment Source delete identity | PaymentSourceId or exact Payment Source name beneath the resolved OPM | Block archive preparation | Retrieve the complete active Payment Source collection and require exactly one target when PaymentSource is the requested component | A permanent PaymentSource deletion is requested | retrieve_payment_sources_by_parent_opm_and_effective_date |
| Payment Method Rule delete identity | PaymentMethodRuleId and its PaymentSourceId, or another exact returned rule identity sufficient to select one active rule | Block archive preparation | Retrieve the complete active rule hierarchy and require exactly one target when PaymentMethodRule is the requested component | A permanent PaymentMethodRule deletion is requested | retrieve_payment_rules_by_opm_and_effective_date |
| Root OPM source impact snapshot | Every active PaymentSource beneath the resolved OPM, including returned IDs, parent IDs, and logical dates | Block impact disclosure | Retrieve the complete source collection for the same OrgPaymentMethodId and SysEffectiveDate for preview disclosure; don't add PaymentSource records to the root DELETE archive | A permanent OrganizationPaymentMethod deletion is requested | retrieve_payment_sources_by_parent_opm_and_effective_date |
| Root OPM rule impact snapshot | Every active PaymentMethodRule beneath the resolved OPM, including returned IDs, source mappings, logical dates, and default status | Block impact disclosure | Retrieve the complete rule collection for the same OrgPaymentMethodId and SysEffectiveDate for preview disclosure; don't add PaymentMethodRule records to the root DELETE archive | A permanent OrganizationPaymentMethod deletion is requested | retrieve_payment_rules_by_opm_and_effective_date |

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| The requested operation is explicitly permanent physical deletion | Use DELETE records; don't substitute an end-date operation | Any permanent OPM hierarchy deletion is requested | |
| The OPM exact-name lookup returns exactly one record within the selected LDG and SysEffectiveDate | Block on zero or multiple exact matches; don't choose a similarly named OPM | Any permanent OPM hierarchy deletion is requested | resolve_opm_by_exact_name_for_physical_delete |
| A PaymentMethodRule is the requested target | Require exactly one active matching rule; preserve its returned PaymentMethodRuleId, parent PaymentSourceId, EffectiveStartDate, and EffectiveEndDate in the selected rule DELETE record | A permanent PaymentMethodRule deletion is requested | retrieve_payment_rules_by_opm_and_effective_date |
| A PaymentSource is the requested target | Require exactly one active matching source; preserve its returned PaymentSourceId, parent OrganizationPaymentMethodId, EffectiveStartDate, and EffectiveEndDate in the selected source DELETE record; retain referencing rules for impact disclosure only | A permanent PaymentSource deletion is requested | retrieve_payment_sources_by_parent_opm_and_effective_date |
| OrganizationPaymentMethod is the requested target | Prepare exactly one OrganizationPaymentMethod DELETE record; retain all resolved active Payment Sources for impact disclosure only and don't emit PaymentSource DELETE records | A permanent OrganizationPaymentMethod deletion is requested | retrieve_payment_sources_by_parent_opm_and_effective_date |
| OrganizationPaymentMethod is the requested target and rule retrieval completes | Retain all resolved active Payment Method Rules and default status for impact disclosure only and don't emit PaymentMethodRule DELETE records | A permanent OrganizationPaymentMethod deletion is requested | retrieve_payment_rules_by_opm_and_effective_date |
| The root OPM DELETE record is prepared | Preserve the resolved OrganizationPaymentMethodId, EffectiveStartDate, and EffectiveEndDate without fabrication or substitution; the DAT contains only OrganizationPaymentMethod METADATA and this root DELETE row | A permanent OrganizationPaymentMethod deletion is requested | resolve_opm_by_exact_name_for_physical_delete |
| The deletion archive is prepared for the selected object | Require exactly one DELETE record for the selected OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule; reject additional parent, child, or sibling operation rows, including MERGE rows; permit metadata-only parent sections needed to identify the registered OrganizationPaymentMethod file | Any permanent OPM hierarchy deletion is requested | |
| Live Data Loader component metadata is refreshed | Require MERGE_DELETE support for every component represented by a DELETE record; don't infer capability from an older run | Any permanent OPM hierarchy deletion is requested | |
| The final delete archive is immutable after validation | Invalidate preview and require new validation when its SHA-256 changes | After archive preparation and before approval | |

## Deletion Record Parent Reference Validation

These checks are owned by OPM.VALIDATE_PHYSICAL_DELETE and must pass before archive preparation and again against the final DAT. Resolve identifiers through the existing hierarchy resolvers; a metadata-only parent header does not supply the parent reference required on a child DELETE row.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| The selected OrganizationPaymentMethod DELETE identifies the root object | Require OrganizationPaymentMethodId, EffectiveStartDate, and EffectiveEndDate; the OPM is the top HDL component and has no parent component reference to add; retain the exact validated LDG scope | OrganizationPaymentMethod deletion | resolve_opm_by_exact_name_for_physical_delete |
| The selected PaymentSource DELETE identifies its parent OPM | Require PaymentSourceId, OrganizationPaymentMethodId, EffectiveStartDate, and EffectiveEndDate in both the PaymentSource METADATA columns and corresponding DELETE values; block a missing, blank, unresolved, or mismatched parent reference | PaymentSource deletion | retrieve_payment_sources_by_parent_opm_and_effective_date |
| The selected PaymentMethodRule DELETE identifies its parent source | Require PaymentMethodRuleId, PaymentSourceId, EffectiveStartDate, and EffectiveEndDate in both the PaymentMethodRule METADATA columns and corresponding DELETE values; block a missing, blank, unresolved, or mismatched parent reference | PaymentMethodRule deletion | retrieve_payment_rules_by_opm_and_effective_date |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When | Resolver |
|---|---|---|---|---|---|---|---|---|
| OPM.VALIDATE_PHYSICAL_DELETE | step | 120 | validate_input | passed->OPM.DELETE_RESOLVE_OPM;failed->OPM.DELETE_FAILED | none | stop | A permanent OrganizationPaymentMethod, PaymentSource, or PaymentMethodRule deletion is requested; require exactly the selected object DELETE row and its applicable parent-reference fields; enforce Generated DAT and XLSX Attribute and Identity Completeness per row, including new-versus-existing own identity and independent parent and foreign references before populated generation and preview | resolve_hdl_row_attribute_values |

## REST Hierarchy Finder Input Validation

These checks apply only to the read-only `/hcmRestApi/resources/latest/organizationPaymentMethods` hierarchy finders. They do not change the existing HDL date format or DAT validation rules.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| LegislativeDataGroupId is present and is a valid resolved identifier | Stop before the request and identify LegislativeDataGroupId when absent or unresolved | `findByFilterCriteria` is invoked | retrieve_opms_by_ldg_and_effective_date |
| OrgPaymentMethodId is present and is a valid returned or resolved identifier for OPM detail retrieval | Stop before the request and identify OrgPaymentMethodId when absent or unresolved | `findByOrgPayMethodId` is invoked for OPM details | retrieve_opm_details_by_id_and_effective_date |
| OrgPaymentMethodId is present and is a valid returned or resolved identifier for rule retrieval | Stop before the request and identify OrgPaymentMethodId when absent or unresolved | `findByOrgPayMethodId` is invoked for Payment Method Rules | retrieve_payment_rules_by_opm_and_effective_date |
| ParentOrgPayMethodId is present and is a valid returned or resolved identifier | Stop before the request and identify ParentOrgPayMethodId when absent or unresolved | `paymentSourceFinder` is invoked | retrieve_payment_sources_by_parent_opm_and_effective_date |
| SysEffectiveDate matches `YYYY-MM-DD` and represents a real calendar date | Stop before the request and report the invalid SysEffectiveDate; don't convert it silently from the HDL `YYYY/MM/DD` representation | Every hierarchy finder invocation | |
| Finder parameters use the exact names documented for that finder | Stop before the request when an ID is supplied under a different finder parameter name | Every hierarchy finder invocation | |
| The required `expand` value is present without dropping any requested child expansion | Stop before metadata preparation and repeat only the read-only request with the documented expansion | OPM details, Payment Source, or Payment Method Rule retrieval | |

## REST Hierarchy Response Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Every response page is consumed before the collection is treated as complete | Continue through the documented pagination links or indicators; report an incomplete-response error if paging can't continue | Any finder returns a paged collection | |
| Every returned attribute has a runtime metadata entry | Block a claim of complete metadata until attribute name, object path, and all required metadata properties are present; mark undocumented characteristics through the runtime metadata profile | Every hierarchy finder response | |
| Logical dates are taken from the expanded `additionalDetails` at the correct hierarchy level | Retain the record but report missing logical-date metadata when the required expansion lacks documented logical dates | OPM details, Payment Sources, or Payment Method Rules are retrieved | |
| A child retains its returned parent or source identifier | Block hierarchy completion if the identifier is discarded; retain the child and identifier with a mapping error if it can't be resolved | Payment Source or Payment Method Rule is returned | |
| An ID and denormalized name refer to the same exact object | Preserve both on agreement; retain both conflicting values and report a mapping error on disagreement | A response or fallback lookup provides both values | |

## Payment Method Rule Conditional Field Validation

These developer-supplied rules describe the fields that are valid for each payment-method-rule type.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| A default payment method rule supplies a Payment Source and does not supply Tax Reporting Unit, Third-Party Name, or Payment Criteria | Continue only with ThirdPartyPaymentFlag No; Payment Source is the only editable selection for the default rule; apply the flag-exclusion design blocker when both flags are Yes | DefaultFlag is Yes | |
| Tax Reporting Unit is supplied | Continue | DefaultFlag is No and ThirdPartyPaymentFlag is No | |
| Tax Reporting Unit is missing | Block the rule and require Tax Reporting Unit | DefaultFlag is No and ThirdPartyPaymentFlag is No | |
| Tax Reporting Unit or Third-Party Name is supplied | Continue | DefaultFlag is No and ThirdPartyPaymentFlag is Yes | |
| Both Tax Reporting Unit and Third-Party Name are missing | Block the rule and require at least one of those values | DefaultFlag is No and ThirdPartyPaymentFlag is Yes | |
| Third-Party Name is supplied while the third-party flag isn't selected | Block the rule; Third-Party Name is enabled only for a third-party payment rule | ThirdPartyPaymentFlag is No | |
| Tax Reporting Unit, Third-Party Name, or Payment Criteria is supplied on a default rule | Block the conflicting values; retain only the Payment Source selection for the default rule | DefaultFlag is Yes | |

## Payment Method Rule Pre-DAT Validation Gate

OPM.VALIDATE_RULE_CONDITIONS owns the conditional input checks above. This is a mandatory assisted preflight step before generating or converting any populated HDL DAT or upload ZIP, not merely an approval-preview check. This resource defines the task-runner validation contract; it does not add a standalone Data Loader Python validator.

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Every proposed PaymentMethodRule is evaluated against every applicable row in Payment Method Rule Conditional Field Validation | Record a separate result for each rule and applicable condition; pass only when every applicable condition passes | Before DAT generation for create or update, including a rule-only request using an existing OPM and Payment Source | |
| DefaultFlag and ThirdPartyPaymentFlag have known Yes or No values | Interpret Yes and Y as Yes, and No and N as No; apply Mutually Exclusive Payment Rule Flag Mapping in ora_defaulting_rules.md for documented omitted-flag defaults; stop for unresolved or unrecognized values; do not infer one flag from the other to avoid a required-field check | A PaymentMethodRule is proposed | |
| The normalized flags resolve to the prohibited Y/Y combination | Apply the flag-exclusion rule owned by OPM.ENFORCE_HDL_DESIGN in ora_design_enforcement.md and follow failed; do not mark the conditional gate passed or generate a populated artifact while that design conflict exists | A PaymentMethodRule is proposed | |
| Required conditional selections contain a nonblank value | Treat absent, null, empty, and whitespace-only selections as missing; accept documented HDL ID or name/code alternatives for the same selection, subject to the existing dependency resolvers; a header or optional metadata declaration is not a supplied value | A conditional rule requires Tax Reporting Unit or Third-Party Name | |
| Validation evidence includes the evaluated flags, presence of Payment Source, TRU, third party and Payment Criteria, applicable conditions, results, and exact missing or conflicting fields | Block progression when condition-level evidence is missing or when any condition fails; a generic schema-valid or metadata-optional assertion cannot mark this node passed | Every proposed PaymentMethodRule | |
| Individual HDL metadata requiredness differs from conditional input requiredness | Enforce both contracts; optional live metadata never waives a conditional requirement in this resource | Before DAT generation and before Task Hook preview | |
| No PaymentMethodRule is proposed | Record not applicable with the reason and pass this conditional node; do not invent a rule or require TRU or third party for a source-only request | The create or update request contains no rule rows | |
| A rule fails conditional validation | Follow failed to OPM.FAILED, classify as input validation, identify the rule and exact missing or conflicting fields, and request correction; do not generate a populated DAT, upload ZIP, successful preview, or approval envelope | Any conditional check fails | |
| Defaulting, identity resolution, mapping, or later input changes alter the evaluated rule | Invalidate earlier conditional evidence and re-evaluate this gate before generating or regenerating the DAT; preserve supplied conflicts and do not silently remove them | The normalized rule differs from the evaluated input | |

A non-default third-party rule with neither TRU nor third party must stop with: You must specify a tax reporting unit or a third-party name for any payment rules used for third-party payments. A non-default employee-payment rule without TRU must stop and require a tax reporting unit. Default-rule selections and third-party selections with the third-party flag No remain subject to the existing blocking rows above.

## Blank Source-System Values Evaluation Scenarios

| Scenario | Expected Result |
|---|---|
| Create an OrganizationPaymentMethod with no source keys | Continue using validated business values; never request source keys; retain both DAT columns with empty values |
| Create PaymentSource and PaymentMethodRule children with no source keys | Continue with live-supported parent business-key references; keep parent-before-child order and all existing rule checks |
| Editable source contains both source-key columns with blank cells | Accept the blanks; preserve both columns and their empty positional cells through DAT serialization and the immutable preview |
| Either or both source-key fields contain a caller value, a copied value, FDOS, or a random value | Reject populated source keys without requesting a replacement pair; never silently overwrite business input |
| Proposed generated DAT contains both source-key columns with empty values | Accept the shape; verify header/value field counts and preserve empty positions, including trailing delimiters |
| A parent reference uses a source-key-qualified column | Reject the reference and use only a current supported business-key or freshly validated identifier strategy |
| Edit or delete reads existing Fusion source keys | Do not copy or mutate their values; pass empty values in both DAT columns and preserve existing server-side values |
| Parent business identity is incomplete, mismatched, or unsupported by live metadata | Keep the existing linkage blocker; report required business input or catalog mismatch, never request source keys |
| Unrelated prenotification, bank-account, rule-date-overlap, or approval validation fails | Preserve the original blocker; the source-key policy does not waive other task rules |

## Derived-Code Evaluation Scenarios

| Scenario | Expected Result |
|---|---|
| New OPM has a valid name and no code column or value | Initial normalization derives OrganizationPaymentMethodCode exactly from OrganizationPaymentMethodName before required-field checks; continue without prompting |
| New Payment Source has a valid name and no code column or value | Initial normalization derives PaymentSourceCode exactly from PaymentSourceName before required-field and rule checks; continue without prompting |
| New component includes a differing caller-supplied code | Apply the authorized create transformation from the corresponding name; retain original input evidence; do not ask for replacement or confirmation |
| New OPM, Payment Source and rule are in one hierarchy | Derive both codes first and use them consistently in all parent/source references; preserve required LDG and rule attributes |
| Name contains permitted spaces, punctuation or mixed case | Copy the name exactly; do not normalize, abbreviate or generate another code |
| Corresponding name is missing or exceeds its applicable code length | Report the name error only; request a valid name, never a code |
| Additional Payment Source is created beneath an existing OPM | Derive the new PaymentSourceCode from its name; use verified existing parent identity without replacing the parent code |
| Existing record has a persisted code different from its display name | Preserve the existing identity for update or delete and use the declared resolvers; creation derivation never re-keys it |
| Earlier validation or preview predates a name change | Reapply code normalization and affected hierarchy checks, then obtain a fresh preview and approval |
| Source-system keys are absent while both names are valid | Derive the two business codes and retain blank SourceSystemOwner and SourceSystemId values; neither omission requires user input |

## Canada Transaction Type Default Scenarios

| Scenario | Expected Result |
|---|---|
| CA or Canada; OPM Transaction Type omitted; MT or non-MT | Default PaymentReference to 200 without a required-input prompt |
| CA or Canada; source Transaction Type omitted; MT or non-MT | Default PaymentReferenceEFT to 200 on each prepared source independently |
| Blank create cell without a clearing instruction | Treat as unset and use 200 |
| Explicit remove, clear, make blank, or null/empty update request | Block with the object-specific cannot-remove diagnostic; do not hide the request by defaulting |
| Valid explicit nonblank value | Preserve it; retain existing length/type validation |
| Existing record update omits Transaction Type | Preserve verified existing value or omit the unrelated field from the update; do not overwrite it with 200 |
| Multiple sources; second source explicitly cleared | Block and identify the second source even if all other values are defaulted or populated |
| Non-Canadian legislation, including payment Category CA | Do not apply the Canadian default or removal rule based on Category alone |
| Canadian OPM without PaymentSource | Default the OPM field only; do not create a source or waive missing-source warnings |
