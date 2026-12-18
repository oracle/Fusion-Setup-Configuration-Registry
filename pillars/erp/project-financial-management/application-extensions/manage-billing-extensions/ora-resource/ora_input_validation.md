# Billing extension input validation

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MBE_VALIDATE | decision | 10 | validate_input | valid->MBE_DEPENDENCIES;invalid->MBE_STOP | none | stop | Every request |

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Task and operation | Exact task, selected target, operation and intended field changes | Return MISSING; do not assume insert or update | Collect the missing business intent | Every request | |
| Existing definition | BillingExtensionName and a complete current-state comparison baseline | Block preparation of an executable update | Resolve one existing definition and retain its original values | Update or restoration | resolve_billing_extension |
| Event description | Explicit final DefaultEventDescription when changing EventTypeName | Return MISSING | Ask for the final business description; do not assume UI copying on import | Event Type change | |
| New installed-procedure definition | Exact source_name, distinct name, ProcessingOrder and StartDateActive; source supplies installed ProcedureName only | Return MISSING for absent business values; hold unresolved source/uniqueness | Resolve source independently and retain explicit initialization/default provenance | create_from_installed | resolve_billing_extension |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Identity | Require a nonempty name of at most 30 characters; reject whitespace-only names and ambiguous identities. No renaming in supported preparation scope. | Every request | |
| Requested fields | Limit initial update preparation to ExtensionDesc, EventTypeName with DefaultEventDescription, and CostPlanTypeName. Report all other requested changes as held. | Update | |
| Descriptions | ExtensionDesc and DefaultEventDescription have a maximum length of 240 characters. A non-null Event Type requires a nonempty Event Description. Do not claim whitespace trimming is a product behavior. | Supplied descriptions or event changes | |
| Procedure | ProcedureName is required in the definition and has a maximum length of 80. Preserve the installed procedure during update. Accepting a name does not establish procedure deployment support. | Definition validation | |
| Processing order | ProcessingOrder is a required whole number greater than zero, precision 18, scale 0. Reject zero, negative and fractional values. Preserve the supplied value in the finding; do not round, truncate or substitute an integer. | Definition validation | |
| Dates | StartDateActive is required; when EndDateActive exists, start must be on or before end. Equal dates are valid. Do not invent date defaults. | Definition validation | |
| Call Process | CallingProcess must be I for Invoice or R for Revenue. Preserve it on initial updates. | Every definition | |
| Flags | Non-null flag values must be Y or N; AmtReqdFlag, PercentageReqdFlag and PredefinedFlag are non-null definition fields. Do not default existing flags on update. | Definition validation | |
| Revenue before deletion | Refuse the final combination CallingProcess R with BeforeDeletionFlag Y. Changing the process and flag in different orders must not bypass this condition. | Definition validation | |
| Missing, blank and null input | Distinguish omitted keys from explicit empty strings and JSON null. Null and non-string field values are invalid; empty strings are valid input syntax for optional fields. Apply preservation through ora_defaulting_rules.md and the existing-value clear boundary through ora_design_enforcement.md. Never interpret NULL as preservation. | Update preparation | |
| Duplicate request rows | Refuse multiple intended changes to the same exact definition in one request until their final state is reconciled. Do not use input order as overwrite policy. | Multi-record request | |

## New installed-procedure creation contract

create_from_installed accepts exactly operation, source_name, name and
initial_values. initial_values must be an object of string values with explicit
ProcessingOrder and StartDateActive. Allowed fields are CallingProcess,
ProcessingOrder, StartDateActive, EndDateActive, ExtensionDesc,
BeforePreProcessFlag, BeforeDeletionFlag, AfterDraftCreationFlag,
TrxIndependentFlag, AmtReqdFlag, PercentageReqdFlag, DefaultEventDescription,
EventTypeName and CostPlanTypeName. The new name becomes BillingExtensionName.
ProcedureName is resolved from the exact installed source; it cannot be overridden.
PredefinedFlag is forced N and flexfield fields cannot be supplied.

Apply the field checks above and new-definition defaults. Optional empty strings
initialize absence; JSON null and non-string values are invalid. This does not
enable clearing on existing records. References are resolved only when nonblank.
Require a new target identity, preserve every source/baseline record and refuse
source/target overlap within the same request. Missing source export coverage is
not evidence that a named definition does not exist. Native acceptance of new
initial values is established by actual terminal import and readback, not the
local row validator alone.

## Native CSV contract

The native task package contains PJB_BILLING_EXTENSIONS.csv and
ASM_SETUP_CSV_METADATA.xml. Preserve the original archive privately. Header
presence establishes a field mapping, not its writability, default or import
acceptance. No translation or child member is defined by this template.

```text
BillingExtensionName,CallingProcess,ProcedureName,ProcessingOrder,StartDateActive,EndDateActive,ExtensionDesc,BeforePreProcessFlag,BeforeDeletionFlag,AfterDraftCreationFlag,TrxIndependentFlag,AmtReqdFlag,PercentageReqdFlag,DefaultEventDescription,PredefinedFlag,AttributeCategory,Attribute1,Attribute2,Attribute3,Attribute4,Attribute5,Attribute6,Attribute7,Attribute8,Attribute9,Attribute10,Attribute11,Attribute12,Attribute13,Attribute14,Attribute15,EventTypeName,CostPlanTypeName
```

| Column group | Native type | Preparation rule |
|---|---|---|
| ProcessingOrder | long | Whole number, precision 18, scale 0, greater than zero |
| StartDateActive, EndDateActive | date | Retain the native package's date representation; do not infer it from an empty template |
| All remaining columns | string | Apply the field-specific constraints; do not add generated IDs or audit columns |
| BillingExtensionName | string | Declared business matching key; do not assume case folding, trimming or no-match insert semantics |
| EventTypeName, CostPlanTypeName | string | Resolve target names through their respective reference contracts; never reuse foreign-environment IDs |
| AttributeCategory and Attribute1 through Attribute15 | string | Preserve existing values; flexfield migration is held |

The full-row helper retains all 33 columns and the observed native YYYY/MM/DD
date format. It does not rely on omitted-column or clear semantics. A header-only
package cannot supply a baseline. Native acceptance/errors and saved-state parity
require owning loader status and independent fresh-export comparison.
