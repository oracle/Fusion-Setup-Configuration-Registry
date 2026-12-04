# Manage Conversion Rate Types defaults

Authoring source: manage-conversion-rate-types-fscr-resource-analysis.xlsx,
Import Fields!A6:D46, Defaults!A6:E20, User Inputs!A6:D15 and
Parent Child!A6:C10. The 32 parent and 9 child fields below are individually
qualified by CSV filename and ordered by the exported headers in
../references/fsm-contract.md. The workbook groups fields by purpose; its
presentation order does not replace CSV header order.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.DEFAULTS | step | 30 | apply_default | applied->CRT.DEPENDENCIES;invalid->CRT.ISSUES | CRT.LOOKUPS | stop | After identity and currency resolution |

## Defaulting Rules

These rules cover direct values, verified derivations, defaults and intentional
blanks. The current successful baseline supplies preserved fields; only the
named currency resolver supplies canonical currency codes. Keep the original
request so unsupported advanced changes reach the design gate intact. Defaults
never rewrite bytes already captured by Data Loader.

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Operation | create for an ordinary setup request; preserve an explicit ensure or update | Normalize request intent before packaging | No |  |
| ContraCurrencies | Empty list on new creation when omitted; preserve the complete baseline membership set when omitted for an existing parent | Request-level input; it is not a CSV column | No | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:UserConversionType | Exact validated requested name; on update retain the exact baseline identity. Do not rename or substitute an internal ID | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved |  |
| GL_DAILY_CONVERSION_TYPE.csv:LastUpdateDate | Empty on a new parent; preserve the exported audit value for a retained parent. Fusion owns final audit history; never invent users, dates or login IDs | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:LastUpdatedBy | Empty on a new parent; preserve the exported audit value for a retained parent. Fusion owns final audit history; never invent users, dates or login IDs | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:CreationDate | Empty on a new parent; preserve the exported audit value for a retained parent. Fusion owns final audit history; never invent users, dates or login IDs | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:CreatedBy | Empty on a new parent; preserve the exported audit value for a retained parent. Fusion owns final audit history; never invent users, dates or login IDs | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:LastUpdateLogin | Empty on a new parent; preserve the exported audit value for a retained parent. Fusion owns final audit history; never invent users, dates or login IDs | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Description | Direct supplied text, including explicit empty text; empty on new creation when omitted; preserve baseline when omitted on update | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute1 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute2 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute3 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute4 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute5 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute6 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute7 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute8 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute9 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute10 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute11 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute12 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute13 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute14 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:Attribute15 | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:FemEnabledFlag | Empty on ordinary new creation; preserve exact baseline on update. No FEM configuration is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:FemScenario | Empty on ordinary new creation; preserve exact baseline on update. No FEM configuration is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:FemRateTypeCode | Empty on ordinary new creation; preserve exact baseline on update. No FEM configuration is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:FemTimeframe | Empty on ordinary new creation; preserve exact baseline on update. No FEM configuration is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:SecurityFlag | N on ordinary new creation; preserve exact baseline on update. Do not invent definition access security | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:PivotCurrencyCode | Canonical code from the exact eligible currency lookup when supplied; empty for a new cross-disabled parent with no pivot; preserve existing pivot when omitted | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | resolve_conversion_currencies |
| GL_DAILY_CONVERSION_TYPE.csv:EnforceInverseRateFlag | Normalized explicit Y/N input; N only for a new parent when omitted; preserve baseline when omitted on update | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:UserOverrideCrossRateFlag | Normalized explicit Y/N input; N only for a new parent when omitted; preserve baseline when omitted on update | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:EnableCrossRateFlag | Normalized explicit Y/N input; N only for a new parent when omitted; preserve baseline when omitted on update; explicit cross-rate intent is normalized to Y before defaults | Every selected parent; use create values only for a new name | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| GL_DAILY_CONVERSION_TYPE.csv:AttributeCategory | Empty on ordinary new creation; preserve exact baseline on update. No configured DFF context or value is inferred | Ordinary creation or retained existing value; explicit advanced changes require the design gate | No; supplied supported input wins and omission is preserved | find_conversion_type_baseline |
| ORA_GL_CONVERSION_RATE_RULE.csv:GL_DAILY_CONVERSION_TYPE.UserConversionType | Exact validated included parent UserConversionType. A new parent need not already exist in the baseline | Every authored or retained contra membership | No |  |
| ORA_GL_CONVERSION_RATE_RULE.csv:FromCurrency | Canonical eligible CurrencyCode for the contra; retain all existing memberships on additive update | Every authored or retained contra membership | No | resolve_conversion_currencies |
| ORA_GL_CONVERSION_RATE_RULE.csv:ToCurrency | Exactly the same resolved code as FromCurrency; populate explicitly because FSM does not apply the UI self-currency setter | Every authored or retained contra membership | No |  |
| ORA_GL_CONVERSION_RATE_RULE.csv:EnabledFlag | N for each self-membership. Never serialize the generated directional Y pairs | Every authored or retained contra membership | No |  |
| ORA_GL_CONVERSION_RATE_RULE.csv:LastUpdateDate | Empty on a newly added membership; preserve its exact exported value on a retained membership. Fusion owns final audit history | Every authored or retained contra membership | No | find_conversion_type_baseline |
| ORA_GL_CONVERSION_RATE_RULE.csv:LastUpdatedBy | Empty on a newly added membership; preserve its exact exported value on a retained membership. Fusion owns final audit history | Every authored or retained contra membership | No | find_conversion_type_baseline |
| ORA_GL_CONVERSION_RATE_RULE.csv:CreationDate | Empty on a newly added membership; preserve its exact exported value on a retained membership. Fusion owns final audit history | Every authored or retained contra membership | No | find_conversion_type_baseline |
| ORA_GL_CONVERSION_RATE_RULE.csv:CreatedBy | Empty on a newly added membership; preserve its exact exported value on a retained membership. Fusion owns final audit history | Every authored or retained contra membership | No | find_conversion_type_baseline |
| ORA_GL_CONVERSION_RATE_RULE.csv:LastUpdateLogin | Empty on a newly added membership; preserve its exact exported value on a retained membership. Fusion owns final audit history | Every authored or retained contra membership | No | find_conversion_type_baseline |

## Membership and omission contract

ContraCurrencies and Operation are request controls, not added CSV columns.
For new types, emit one self N membership per resolved contra and keep the child
file header-only when none are requested. For an explicit additive update,
carry all existing memberships and append only requested new members. An omitted
list preserves existing membership; an explicitly empty list cannot delete it.
CRT.DESIGN owns the removal prohibition and the fewer-than-two warning.

The parent-name link is copied from the included parent. FromCurrency comes
from the resolved contra; ToCurrency copies it, and EnabledFlag is fixed N.
Generated cross-pair rows and exchange-rate amounts are not authored here.

Do not copy an unrelated type to obtain create defaults. Inverse, cross and
override N are the observed new-row defaults; they are not database defaults.
Never add ConversionType, ObjectVersionNumber, EnterpriseId or seed columns.
Audit columns remain empty only for new rows; both retained parents and retained
children preserve their exported audit values until Fusion updates its history.
