# Manage Intercompany Exceptions Defaulting Rules

Defaults describe task values for the caller's preparation and preview. They do not authorize editing an already approved native ZIP. Any change to captured native content must return through source capture and validation before approval.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| operation | ensure | User did not request an explicit update or create-only action | No | |
| AssociationTypeId | 10006 | A new RELATED_LEGAL_ENTITIES row; target baseline verifies the same seed/context mapping | No; reject a conflicting supplied value | select_association_baseline |
| Context | RELATED_LEGAL_ENTITIES | Every selected exception row | No; reject other contexts | |
| LeIdentifierSubject | Resolved subject LegalEntityIdentifier | Every selected row | No; resolve supplied identity rather than overwrite it | resolve_legal_entity |
| LeIdentifierObject | Resolved counterpart LegalEntityIdentifier | Every selected row | No; resolve supplied identity rather than overwrite it | resolve_legal_entity |
| EffectiveFrom | Explicit requested date; otherwise current project business date in recorded timezone, normalized YYYY/MM/DD | New pair only | No | |
| EffectiveFrom | Existing exported start date | Existing pair; omitted start input | No; requested different start is unsupported | select_association_baseline |
| EffectiveTo | Blank/open-ended | New pair with no end date | No | |
| EffectiveTo | Preserve exported value | Existing pair and omitted end-date input | No | select_association_baseline |
| EffectiveTo | Blank | Explicit update with end_date_action=clear | Only the explicitly requested clear | |
| EffectiveTo | Requested date normalized YYYY/MM/DD | end_date_action=set | No | |
| AssocInformation1 through AssocInformation20; AssocInformationContext | Blank on create; preserve selected baseline values on update | No custom DFF edits requested | No | select_association_baseline |
| LeIdentifierSubjectParent; BusinessEntityType; BusinessEntityOrgName; BusinessEntityLocation; BusinessEntityAddress; BsvValueSetCode; BsvFlexValue; EstablishmentName | Blank on create; preserve selected baseline values on update | RELATED_LEGAL_ENTITIES only | No; other-context inputs are unsupported | select_association_baseline |
| CreatedBy; CreationDate; LastUpdateDate; LastUpdateLogin; LastUpdatedBy | Blank in outgoing rows; target owns audit values | Creates and explicit updates | No; user audit input is rejected | |
| Inverse association | None | All operations | No inverse row unless separately requested and validated | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICEX.DEFAULTS | decision | 40 | apply_default | applied->ICEX.DESIGN;blocked->ICEX.ISSUES | ICEX.LOOKUPS | stop | Apply only applicable defaults and preserve explicit user intent |
