# Reference Lookups

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_category_alias_system_controls | Before resolving the alias KFF instance | Exact target and confirmed enterprise identity, or one uniquely resolved enterprise from a complete current export | Current FA_MANAGE_SYSTEM_CONTROL populated export through shared.setup-export.task-level-export; apply System Controls Export Resolution | Enterprise identity and FA_SYSTEM_CONTROL.csv CatStructureInstanceCode | Apply System Controls Export Resolution for completed same-target data, exact enterprise identity and the required nonblank structure code | Verified enterprise, CatStructureInstanceCode and current export evidence | Missing or ambiguous enterprise, missing structure code or failed/incomplete export blocks. A template cannot establish current System Controls state |
| resolve_category_alias_structure | After System Controls resolution | Resolved System Controls structure reference, application 140, CAT#, supplied StructureInstanceCode if any | Delegate current FA_MANAGE_FIXED_ASSETS_KEY_FLEXFIELDS discovery to its owning skill through shared.setup-export.task-level-export | Matching KFF instance code/number, enabled state, ShorthandAliasEnabledFlag, delimiter, deployed alias segment ColumnName/order/prompt/value set/parent/requiredness | Resolve exactly one current CAT#/140 instance. Use the explicit resolved instance when supplied, otherwise the System Controls-selected reference. Match by its documented identity type, never substitute instance ID, number or code | Resolved instance, physical segment map and eligibility evidence | Stop if selection is absent, conflicting or ambiguous. Return missing prerequisite findings to ora_dependency_readiness.md |
| resolve_category_alias_existing | Before operation classification and again for parent verification | Exact environment, resolved CAT# instance and requested alias names | Current populated same-task export through shared.setup-export.task-level-export using the exact task code in SKILL.md; use only supported export criteria, or inspect the complete scope | StructureInstanceCode, Name, Description, EnabledFlag, dates, all 7 segments, translations and other existing fields exposed by current metadata | Require completed same-task same-target export and full coverage. Match exact instance code plus Name; inspect translations in their language. Index the batch by this key; never match by combination alone. | Verified existing rows, exact absence, requested-field differences and source coverage | A complete export with zero applicable rows proves absence; a template, failed/partial export or ambiguous matches does not. Stop on unverified state. |
| resolve_category_alias_values | After structure readiness; only for populated segments | Resolved physical columns and distinct supplied value-set/value pairs, dependent parent values where applicable | Delegate grouped read-only value-set retrieval to erp.financials.fixed-assets.manage-fixed-assets-flexfield-value-sets using its returned child links, pagination and REST-Framework-Version: 2 contract | Datatype, length, validation type, enabled/effective membership and alias-applicable dependent-parent relationships for supplied components | Validate only supplied alias components in their actual mapped sets. Reuse complete unchanged-batch evidence; omitted-component behavior belongs to ora_defaulting_rules.md. If a dependent value needs omitted parent context, request it instead of guessing. | Per-component validation and parent-context findings | Missing business context requests input; incomplete coverage remains unverified. Return component findings to the calling node. |
| resolve_category_alias_package | When the parent supplies the reviewed artifact for a requested delta | Exact environment, task code, requested change set and final artifact supplied by the routed parent workflow | Request a fresh same-task template/spec through shared.setup-export.task-level-export; artifact ownership remains with the parent workflow | ASM_SETUP_CSV_METADATA.xml, required members, exact ordered headers, BOM/encoding, relationships, supported fields and date formats | Treat current task metadata as the serialization contract. Compare artifact scope, headers and rows with metadata and approved delta. | Verified package-shape evidence and final immutable artifact fingerprint | Missing or incompatible metadata, unsafe ZIP paths, wrong task, unexpected data rows or encoding mismatch blocks; do not substitute another task export. |
| resolve_category_alias_languages | Explicit translation rows or SourceLang are supplied | Requested language labels/codes/tags and exact environment | Read-only GET /fscmRestApi/resources/11.13.18.05/languagesLOV through core.fusion-api.rest-api-client; page with limit/offset until complete | LanguageCode, LanguageTag, Description, InstalledFlag, ActivationStatus | Resolve each supplied code/tag/description to exactly one installed language; B and I are installed. Return LanguageCode for Language/SourceLang, not LanguageTag | Verified installed Language and SourceLang codes | Zero, many, incomplete or inaccessible results block the translation; do not guess a language code or activate a language |

## System Controls Export Resolution

1. Obtain one current same-target FA_MANAGE_SYSTEM_CONTROL populated export
   through shared.setup-export.task-level-export, with its declared approval,
   polling, download and project-persistence workflow.
2. Require successful completion, the expected FA_SYSTEM_CONTROL.csv member
   and complete scope. A template/spec proves format only, not current state.
3. Resolve one exact enterprise match. When no enterprise was supplied, require
   one uniquely identifiable enterprise from the complete export; request
   clarification for multiple or conflicting identities rather than choosing
   the first row.
4. Read CatStructureInstanceCode from that verified row. A missing code blocks
   this prerequisite; do not substitute a numeric identifier or infer a code.
   A complete verified empty data export establishes that System Controls is
   absent; a failed or incomplete export does not.
5. Reuse the same current System Controls export across the three alias types
   for the unchanged target/enterprise batch. The KFF resolver then discovers
   the selected instance's segments from its own current export.

## Operation Classification

| Situation | What Happens |
|---|---|
| Create and exact Name/instance is absent | Create candidate only after complete verified absence; continue design checks. |
| Create and requested material state already matches | Return verified no change; no package or import. |
| Create and Name/instance exists with a different mapping | Conflict; show differences and require an explicit update request. |
| Update and exact alias exists | Classify as update_existing; omitted-value behavior belongs to ora_defaulting_rules.md. |
| Update and alias is absent | Block; do not silently create. |
| Validate-only request | Return comparison findings without package creation or import; MATCHED terminal means comparison completed, not that a requested change was executed. |
| Rename, move, delete or ambiguous identity | Stop with unsupported or ambiguous scope. The importer resolves by current Name and instance, so a different Name can create another alias. |

## Observed FSM File Contract

The following header contract was verified from a same-task template export.
Refresh the template for each live package; these generic schema facts do not
prove target records or the selected KFF configuration.

| CSV member | Exact ordered header |
|---|---|
| ORA_FA_CATEGORY_ALIAS.csv | Name, Attribute1, Attribute10, Attribute11, Attribute12, Attribute13, Attribute14, Attribute15, Attribute2, Attribute3, Attribute4, Attribute5, Attribute6, Attribute7, Attribute8, Attribute9, AttributeCategory, AttributeDate1, AttributeDate2, AttributeDate3, AttributeDate4, AttributeDate5, AttributeNumber1, AttributeNumber2, AttributeNumber3, AttributeNumber4, AttributeNumber5, Description, EnabledFlag, EndDateActive, Segment1, Segment2, Segment3, Segment4, Segment5, Segment6, Segment7, StartDateActive, AttributeDate11, AttributeDate21, AttributeDate31, AttributeDate41, AttributeDate51, AttributeNumber11, AttributeNumber21, AttributeNumber31, AttributeNumber41, AttributeNumber51, StructureInstanceCode |
| ORA_FA_CATEGORY_ALIAS_TRANSLATION.csv | ORA_FA_CATEGORY_ALIAS.Name, Description, Language, Name, SourceLang |

Both CSV members were UTF-8 without a BOM. The parent header puts Name
first; the XML attribute list has its own order. Align types by attribute name,
not by assuming those two orders are identical. The translation parent key is
ORA_FA_CATEGORY_ALIAS.Name. Do not add StructureInstanceCode to that child header.

The parent also exposes AttributeDate11, AttributeDate21, AttributeDate31,
AttributeDate41, AttributeDate51 and the corresponding AttributeNumber11,
AttributeNumber21, AttributeNumber31, AttributeNumber41, AttributeNumber51.
Preserve these exact column spellings as package schema; do not author values
for them in this KFF-alias workflow or rename them to their similarly named
AttributeDate1 through AttributeDate5 or AttributeNumber1 through AttributeNumber5.

## Alias Flexfield Scope

The reviewed alias pages bind partial KFF controls. No DFF binding was found in
the reviewed alias metadata. AttributeCategory and Attribute* columns are
present in the CSV format, but their presence does not establish a registered
alias DFF. New input for unmapped columns is owned by ora_input_validation.md;
omitted-value handling is owned by ora_defaulting_rules.md. This resolver set
has no DFF discovery or export step.

## Import Identity

CategoryAliasAMImpl.updateCommonShadowAttributesForAliases resolves
StructureInstanceCode in application 140 and CAT#. It retrieves the existing
ShorthandAliasCode by Name and instance, or generates it for a new alias.
The source business object is FA_ASSET_CATEGORY_ALIAS; current same-task metadata owns
CSV filenames, headers and translation joins.

## Parent Read-Back Criteria

For the same-task re-export, compare the approved instance/Name, supplied
segments including intentional blanks, EnabledFlag, dates, Description and
requested translations. Return exact differences to the parent.
The parent owns status, verification execution and completion reporting.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CAA.RESOLVE_CONTEXT | decision | 20 | reference_lookup | resolved->CAA.CHECK_DEPENDENCIES;missing_input->CAA.REQUEST_CONTEXT;unverified->CAA.HANDLE_ISSUES | CAA.VALIDATE_INPUT | stop | Run the System Controls resolver first, then the structure, existing-alias and requested-language resolvers in Lookup Operations. |
| CAA.RESOLVE_VALUES | decision | 40 | reference_lookup | resolved->CAA.CLASSIFY_OPERATION;missing_input->CAA.REQUEST_VALUES;unverified->CAA.HANDLE_ISSUES | CAA.CHECK_DEPENDENCIES | stop | Run the applicable component resolver in Lookup Operations. |
| CAA.CHECK_ARTIFACT | decision | 80 | reference_lookup | verified->CAA.FINAL_READINESS;unavailable_or_invalid->CAA.HANDLE_ISSUES | CAA.ENFORCE_DESIGN | stop | Run the package resolver on the parent-prepared artifact under the parent approval workflow. |
| CAA.CLASSIFY_OPERATION | decision | 50 | evaluate_result | unchanged->CAA.MATCHED;comparison_complete->CAA.MATCHED;change->CAA.APPLY_DEFAULTS;conflict->CAA.HANDLE_ISSUES | CAA.RESOLVE_VALUES | stop | Apply Operation Classification using the completed alias-state and value resolver results. |
