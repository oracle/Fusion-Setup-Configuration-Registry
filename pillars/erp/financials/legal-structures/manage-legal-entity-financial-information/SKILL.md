---
skill_id: "erp.financials.legal-structures.manage-legal-entity-financial-information"
name: "Manage Legal Entity Financial Information Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Legal Entity Financial Information under the Legal Structures functional area."
layer: "pillar"
pillar: "ERP"
offering: "Financials"
functional_area: "Legal Structures"
functional_area_code: "ORA_ASK_LEGAL_STRUCTURES"
task_code: "XLE_MANAGE_LEGAL_ENTITY_FINANCIAL_INFORMATION"
task_name: "Manage Legal Entity Financial Information"
parent_skill_id: "erp.financials.legal-structures"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "planning"
execution_mode: "assisted"
owner_team: "ERP financials pillar team"
version: "0.8.0"
inputs:
  - "implementation_objective"
  - "project_context"
  - "setup_task_scope"
  - "setup_data_artifacts"
outputs:
  - "setup_task_plan"
  - "setup_data_routing"
  - "validation_checkpoints"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.fusion-api.apps-common.descriptive-flexfields"
  - "core.fusion-api.apps-common.value-sets"
  - "core.fusion-api.apps-common.lookups"
  - "shared.setup-export.task-level-export"
  - "shared.validation.setup-data-validator"
  - "shared.validation.reference-data-validator"
  - "core.data-loader"
uses_core:
  - "core.project-mgmt.artifact-version-manager"
  - "core.project-mgmt.artifact-registry-manager"
  - "core.project-mgmt.project-state-manager"
persists_project_state: true
token_usage_tracking:
  enabled: true
  granularity: "per_skill_run"
  artifact_type: "token_usage_record"
  default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
  estimation_method: "chars/4 estimate unless exact tokenizer or API accounting is available"
  required_fields:
    - "activity_start_time"
    - "skill_id"
    - "task"
    - "trigger"
    - "artifacts_written"
    - "files_read"
    - "estimated_input_tokens"
    - "estimated_output_tokens"
    - "estimated_total_tokens"
    - "estimation_method"
    - "notes"
state_updates:
  - "setup_task_sequence"
  - "configuration_blueprints"
  - "validation_results"
  - "token_usage_records"
workspace_outputs:
  - artifact_type: "configuration_blueprint"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-legal-entity-financial-information/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/financials/legal-structures/manage-legal-entity-financial-information/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "skill_run"
    default_location: "project/{project_id}/state/runs/"
    versioning_policy: "append-only"
  - artifact_type: "token_usage_record"
    default_location: "project/{project_id}/artifacts/shared/token-usage/current/token-usage-log.md"
    versioning_policy: "append-only"
applicability:
  industries:
    - "All"
  countries:
    - "All"
  fusion_releases:
    - "Current Oracle Fusion Cloud release"
side_effects: []
required_privileges:
  - "Export Import Functional Setups User role for native CSV migration"
  - "Manage Legal Entity Financial Information task privilege and required data access"
---

# Manage Legal Entity Financial Information

## Purpose

Use this skill for country-specific financial reporting information on an existing legal entity. Treat the effective catalog, exact native package and applicable Oracle product/country contract as separate authorities. A display name alone establishes neither task identity nor supported operations.

## Template-only execution boundary

The financial task's export mode is template-only. Obtain an exact-task, same-target template through shared.setup-export.task-level-export, populate it from the current request and declared reference lookups, and import the resulting immutable package through core.data-loader. Never request or initiate a financial-task data export, baseline export or financial readback export. The separately declared owner dependency handoffs below retain their own routes and gates. Do not use historical run artifacts to supply missing input. A template establishes schema, not current financial values.

For a requested custom/context field whose mapping is not completely published, the declared DFF owner workflow can supply current configuration definitions under its normal export gates. This is a separate configuration read, not a populated financial-record template or a DFF change. Use the reference resource's exact resolver, honor any restriction on all non-template exports, and reuse the current request's compatible definition evidence. Do not send users to Fusion UI or require them to discover internal storage columns.

For missing parent dependencies, the reference resource also declares a narrowly scoped Manage Legal Entity data export through shared.setup-export.task-level-export. Use it only when the needed existing-country/context value is unavailable from the preferred supported read, under that owner export's own catalog, scope and approval gates. Extract only the required dependency context; never use the owner package as this task's template or copy a full parent row. An explicit prohibition on all data exports still blocks this fallback. The financial task's own export remains template-only.

Never open, use or instruct the user to use Fusion UI/browser pages for setup, reference discovery, data entry, import, verification, missing inputs or error recovery. Delegate authentication to core-managed authentication; it does not authorize a task-specific browser route. Resolve missing required values or unsupported semantics as precise input/contract issues.

## Exact task contract

| Item | Contract |
|---|---|
| Hierarchy | ERP → Financials (XLE_FINANCIALS_JUR) → Legal Structures (ORA_ASK_LEGAL_STRUCTURES) |
| Task | Manage Legal Entity Financial Information; XLE_MANAGE_LEGAL_ENTITY_FINANCIAL_INFORMATION |
| Effective flags | AvailableFlag=Y; ExportImportSupportedFlag=Y; CSVExportImportSupportedFlag=Y; scopeAvailable=Y. Revalidate before execution; scope support does not prove a particular export criterion. |
| Catalog composition | release minus pre_release.removals, plus pre_release.items and custom.items; match this task-and-offering occurrence, not another offering's occurrence |
| Native BO | XLE_ENTITY_PROFILE, shared Legal Entity migration object; primary CSV XLE_ENTITY_PROFILE.csv; batch LegalEntityData; parent node /LegalEntityDataVO/LegalEntityDataVORow |
| Native route | FSM CSV package through core.data-loader; no registered REST business object is asserted by the empty businessObject manifest field |
| Identity | LegalEntityIdentifier is the native parent CSV user key. LegalEntityId and PartyId are target-resolved internal identities, not replacement CSV keys. Name alone is insufficient. |
| Record meaning | Financial information extends the legal-entity row. A context is not another independent financial-information record with its own invented ID. Submit one parent row per legal-entity key. |

Catalog sources: [effective task catalog](../../../../../knowledge/setup-task-catalog/effective/setupTasksAll.json), [effective hierarchy](../../../../../knowledge/setup-task-catalog/effective/offering-functional-area-task-catalog.json), and [pillar mapping](../../../../../knowledge/setup-task-catalog/effective/pillars-offerings-mapping.json). Resolve relative repository paths from the repository root when consuming these authorities.

## Operations and ownership

| Requested operation | Supported treatment |
|---|---|
| Export schema | Exact-task template-only export through shared.setup-export.task-level-export; no Run Book prerequisite for this export route |
| Read parent reference | Documented public ADF legalEntitiesLOV GET, through the declared resolver |
| Financial-state comparison/readback | Not part of this template-only import workflow. Do not require a financial-state snapshot or initiate a full-data export. Report a separately requested unsupported readback as unavailable; do not substitute Fusion UI. |
| Populate financial information | Populate documented financial fields on an existing validated parent through the native FSM import route; do not create a missing legal entity as a side effect |
| Update financial information | Native key-based migration of supplied financial values on the validated existing parent. Submit only requested parent rows, mapped financial values and required identity/context. Leave unrequested optional template cells blank; they do not require a blanket preservation proof. Do not promise attribute readback from processing counts. No direct PATCH substitute. |
| Repeat/no-op | Reject repeated submitted keys before upload. Without a financial-state read, do not classify a same-value request as a proven no-op or assert a before/after difference; report actual native processing. |
| Delete, rename parent, clear, replace context | No generic supported route is established here. Stop until an exact compatible native contract and explicitly authorized scope exist. Never invent a delete flag or null sentinel. |
| Create/change legal entity, reporting unit, address, registration, tax profile or ledger assignment | Route to the owning workflow, even if the shared native export includes those columns or CSVs |

CSV migration supports bulk create/update generally; this skill conservatively restricts its financial scope to an existing parent. General migration capability does not establish that an arbitrary financial context/value or every broader BO operation is supported.

## Inputs and field mappings

Accept a table or structured financial change request, a native parent CSV, or a compatible FSM ZIP. Convert friendly intake only after exact field mapping is established. The final upload is an immutable native ZIP, not a standalone CSV submitted as another loader type.

| Input | Requiredness and mapping |
|---|---|
| Project and target | Required initialized project, explicit target identity, task context, source intent and provenance. Core owns authentication; private caches stay outside the checkout/project. |
| LegalEntityIdentifier | Required nonblank native key; preserve as text; resolve freshly and require one exact parent. Preserve matching Name from the target. |
| LeInformationContext | Conditional context discriminator, resolved with the requested field contract. Ask only for missing/ambiguous business context or obtain current evidence from its owning workflow. Do not make an optional context header mandatory for a global-only update, infer the current stored context from country, or silently replace context. |
| LeInformation1…LeInformation20 | Optional financial string storage segments. Meanings and valid values depend on the actual context/deployed definition. Their presence does not make all twenty required. |
| LeInformationDate1…LeInformationDate5 | Optional financial date storage segments, only when exposed by the exact native template and mapped for the requested use. Follow native package date representation. |
| LeInformationNumber1…LeInformationNumber5 | Optional financial decimal storage segments, only when exposed and mapped. No locale thousands separators, floating-point precision loss or nonfinite values. |
| ActivityCode, SubActivityCode, TypeOfCompany | Financial-context extension columns; business meaning, requiredness and reference mappings remain context-specific. |
| Lookup-backed classification input | Resolve the supplied display label or exact code through the current value set and eligible target lookup. Write the configured stored code, and show both supplied and stored values in the preview. For FORMAT segments, validate and preserve the supplied text. |
| Preferred Electronic Invoice Delivery Method | Use the source-backed label-to-native mapping in design enforcement when its applicability checks pass; do not send a display label as an unverified native code. |
| Receivables Transaction Completion | Accept Tax authority approval required or Tax authority approval not required; use the explicit native-code mapping and compatibility checks in design enforcement. This is an optional requested change, with no inferred default. |
| Calendar or other reference-valued segment | Require the exact business-to-storage mapping and fresh validated reference from its owning workflow; a calendar name is not automatically a period-set ID or a LeInformation column value. |
| Existing parent legal country and native encoding | Establish the existing legal country and fill TerritoryShortName with its exact validated territory short name for each submitted XLE_ENTITY_PROFILE row. GeographyCode and TerritoryCode are optional country carriers and do not substitute for TerritoryShortName in this supported encoding. Prefer the declared parent-owner read, then the qualified exact-parent owner export when needed and authorized; ask for explicit existing-country input only if those routes cannot supply it. Validate country references. Financial context, entity name and identifier are not country evidence. Retain parent country; no country change is authorized. |
| Other parent columns | Not financial change inputs. Retain native template shape; include only established required identity/context and explicitly authorized compatible values. Unrequested optional fields need no historical value or full-record reconstruction. A genuinely required missing value is an input issue. |

No universal financial field default or country-wide required-field list follows from this generic contract. Preserve absent versus explicit blank versus clearing intent. If the request requires an undocumented label-to-column mapping, enum, reference conversion or clearing rule, return a precise blocking source gap before upload. Do not claim that import acceptance validates all downstream business behavior.

## Resolving friendly financial inputs

The user supplies an existing legal-entity identifier and the financial labels/values to change. Internal LeInformation column numbers, value-set IDs and lookup codes are resolver outputs, not routine user inputs. Discover an unknown custom prompt in the current DFF definitions instead of permanently blocking it as an unmapped label. A missing reference or forbidden configuration read still produces a precise, evidence-based issue.

The native parent update also needs the existing legal country to resolve TerritoryShortName. Obtain it through the declared owner read or qualified scoped-owner export; the country-reference lookup validates it and supplies the exact CSV value. The owner export may also supply the explicitly stored LeInformationContext when a requested field needs that context; never infer context from country. If these reads are unavailable, forbidden or unresolved, ask for the missing business facts together. Do not ask users to discover CSV headers or inspect Fusion UI. Global-only changes do not acquire a financial-context requirement solely because the country input is needed.

The reference resolver selects XLE_LE_INFO_DEV, application 204, and builds the requested field matrix from enabled global and applicable context segments. It joins the current value-set definition and, where needed, its configured table validation. The following interpretation examples explain why context matters; they are configuration patterns to revalidate, not immutable tenant-wide bindings or universal allowed-value lists.

| Context / field | Storage correspondence | Validation interpretation |
|---|---|---|
| Global Preferred Electronic Invoice Delivery Method | LE_INFORMATION16 → LeInformation16 | Reserved delivery field; ORA_AR_PREFERRED_DELIV_METHOD. The explicit source-backed XML/PDF option remains in design enforcement. |
| Global Receivables Transaction Completion | LE_INFORMATION17 → LeInformation17 | ORA_AR_TRX_TAX_AUTH_CONTROL, backed by AR_LOOKUPS; use the two explicit native mappings in design enforcement when compatible. UI option positions are not codes. An empty result from another lookup view does not invalidate this mapping. |
| Custom global financial prompt | Exact configured ColumnName → verified native header | Resolve dynamically; do not assume a prompt, storage number or 10-character value set exists on every target. |
| IT Business Activity; Type of Company | ACTIVITY_CODE → ActivityCode; TYPE_OF_COMPANY → TypeOfCompany | Can be FORMAT text with respective 150/50 bounds, rather than country lookup lists. Require current definitions. |
| FR NAF; Type of Company | ActivityCode; TypeOfCompany | NAF can be FORMAT text while company type uses LEGAL_COMPANY_TYPE_FR and stores a lookup code. |
| FR Share Capital; Currency; Fiscal Year End | LeInformation1; LeInformation2; LeInformation3 | Share Capital/Fiscal Year End can be text up to 150; currency uses XLE_CURRENCIES and stores CurrencyCode, with no separate numeric ID. |
| US NAICS 1997; Type of Company | ActivityCode; TypeOfCompany | NAICS_1997 and LEGAL_COMPANY_TYPE_US are lookup-backed; their meanings differ from stored codes. Resolve each exact label or code to the eligible LOOKUP_CODE in the configured target lookup. |
| BR Primary Activity; Secondary Activity; Type of Company | ActivityCode; SubActivityCode; TypeOfCompany | Activity fields can be FORMAT text; company type uses LEGAL_COMPANY_TYPE_BR. |
| BR Share Capital; Currency; Fiscal Year End; IBGE City Code; Entity Responsible Primary Chart of Accounts | LeInformation1; LeInformation2; LeInformation3; LeInformation4; LeInformation5 | Resolve each configured type. A fiscal-year label need not be a Date column, and a chart-of-accounts label need not store a ledger ID. |
| IN Receivables Withholding Calendar | LE_INFORMATION_NUMBER5 → LeInformationNumber5 | ORA_JA_IN_AR_WTH_CALENDAR may reference GL_CALENDARS with ADJ_PERIODS_NUM=0 and NON_ADJ_PERIODS_NUM=1; configured ID is CALENDAR_ID, not PERIOD_SET_ID or PERIOD_SET_NAME. Resolve with the accounting-calendar owner. |
| PL Polish Tax Authority | LeInformation2 | ORA_JEPL_TAX_AUTHOR uses its configured lookup code. |
| PL Taxpayer Representative | LeInformation3 | ORA_JEPL_TAX_REPRESENTATIVE_LE can select attorney supplier sites and store to_char(vendor_site_id), not a legal-entity ID despite the value-set name. Resolve eligibility with the supplier-site owner. |
| PT Central Phone Number; Commercial Registration City Number; Transaction Number for SAFT | LeInformation3; LeInformation4; LeInformation5 | Configured text limits can be 20/60; JE_YES_NO can reference LOOKUP_TYPE ZX_YES_NO. Never equate every value-set code to its lookup type. |

These patterns identify what to inspect in configuration. Their static presence does not satisfy a runtime requiredness, target-country, reference or native-code check. Resolve enabled contexts through the current value-set definition and its owning reference routes. No supported endpoint is inferred from a SQL table name.

The task's native template can also contain XLE_ETB_PROFILE.csv, XLE_REGISTRATION.csv, ORA_XLE_LEGAL_ENTITY_REGISTRATION_FUNCTION.csv, ORA_XLE_LEGAL_REPORTING_UNIT_REGISTRATION.csv, ORA_XLE_LEGAL_REPORTING_UNIT_REGISTRATION_FUNCTION.csv and XLE_LE_LEGAL_ADDRESS.csv. Retain native members/headers while leaving unrelated objects header-only in a financial-only package. Verify the current template instead of treating this list as a permanent full schema.

## Read order and rule ownership

1. [Input validation](ora-resource/ora_input_validation.md): native shape, types, required groups, duplicate rows and zero-row input.
2. [Reference lookups](ora-resource/ora_reference_lookups.md): parent, DFF field-contract discovery, value-set/reference mechanics, owner handoffs and exact result handling.
3. [Dependency readiness](ora-resource/ora_dependency_readiness.md): existing parent and conditional external setup evidence.
4. [Defaulting rules](ora-resource/ora_defaulting_rules.md): supplied-value retention and template preparation; no invented application defaults.
5. [Design enforcement](ora-resource/ora_design_enforcement.md): task boundaries and reserved financial fields.
6. [Error handling](ora-resource/ora_error_handling.md): issue/no-op/success terminals, failures and result boundaries.
7. [Compiled registry](ora-resource/ora_rule_registry.json): task-local graph; compiler readiness is not import success.

## Workflow and gates

1. Enter through router.implementation-router. Resolve the project, exact target, effective catalog occurrence and three support flags. Select this task through the normal Run Book task context. Never edit task context to make a lookup or load pass.
2. For a new implementation project, use the required prevalidation run-or-skip checkpoint and normal Run Book creation. The FSM export exception removes only the Run Book prerequisite for exports; imports retain the core Run Book gates.
3. Perform fresh parent reference GETs through the resolver. A successful complete empty predicate proves absence within that scope. No replication watermark, Fusion UI or data export is required.
4. Resolve the requested global/context/custom fields and necessary parent-country/context dependency through their declared resolvers. If the preferred supported parent read cannot supply that dependency, use the qualified exact-parent Manage Legal Entity export under its normal gates before preparing the final financial package. Obtain current DFF configuration definitions through their owner when needed and authorized. Validate value-set definitions and native references. Resolve lookup labels to stored codes and preserve valid FORMAT text. Complete these owner handoffs before Task Hook's non-write rule evaluation; Task Hook validates the retained current receipts and returns any missing handoff instead of posting an export itself. Do not require an all-fields financial snapshot, omission experiment or deployed-value readback for an ordinary template-derived update. Block unresolved field mappings, required reference values and known native conflicts before upload. Never obtain a financial-task full-data export or historical values to fill them.
5. If the FSM route has no explicitly compatible template context, obtain a fresh exact-task, same-target template-only export through its normal gates. Keep the original ZIP and preserve ASM_SETUP_CSV_METADATA.xml bytes exactly. Do not modify process metadata, replace the task code, copy another task's XML or strip native metadata to manufacture compatibility.
6. Populate the exact native template with one row per requested validated parent, supplied mapped values and required identity/context. Resolve existing parent legal country and populate its validated TerritoryShortName before preview. A financial context, GeographyCode or TerritoryCode does not replace that value. The two country-code cells may remain blank; if supplied, they must agree with the same country receipt. Retain every native header and metadata byte; leave other unrequested optional cells blank and unrelated CSVs header-only. Do not block solely on those other blanks or synthesize defaults/current values for them. A deliberate clear/context replacement or a known incompatible native rule remains a separate gate. Review every submitted row and reference; reject duplicates before upload. Route missing dependencies to their owners without Fusion UI.
7. Use core.data-loader source/ZIP preflight and its immutable artifact preparation. For the selected task, invoke core.data-loader.task-hook data-load; read and execute all returned rule files following their registry graph. Record assisted node outcomes and evidence; ready means the plan can be evaluated, not that checks ran. Build, approve and verify the exact archive through Task Hook's normal lifecycle. Never construct its approval envelope manually.
8. Present the exact target, operation and immutable package through the owning approval contract. Honor explicit user authorization already covering this scope; changed scope or bytes requires fresh applicable validation and authorization. Use core.data-loader for upload/initiation; no direct setup REST/BOSS/SOAP write, UI mutation or alternate importer.
9. When completion monitoring is part of the authorized request, inspect Data Loader final status and available native import logs. Initiation is not completion. Terminal native success with all submitted rows processed and none failed is process acceptance. Finish with process status, processed/failed counts and available final logs. Do not initiate an export readback or instruct Fusion UI verification. Processing acceptance does not prove field readback or downstream business behavior.
10. Persist runtime identities, artifacts, processing identifiers, diagnostics, validation results and token accounting only under the ignored project through its owning services. Keep reusable sources free of target names, dates, run IDs, test records and outcomes.

## Generic validation scenarios

| Scenario | Expected evidence and boundary |
|---|---|
| Populate a documented financial field on an existing parent | Exact fresh parent reference, source-backed mapping, supplied required values, template-derived approved package and terminal native counts; do not assert the previous value was blank |
| Change an existing financial field | Supplied requested value, exact key, submitted-row required input checks and normal Task Hook/Data Loader processing; no before-state or export-readback prerequisite |
| Repeat identical intent | Validate input and report actual processing; no proven no-op/difference claim without state evidence |
| Single or multiple submitted parents | One row per exact validated parent; process only supplied records. Blank optional cells do not require a full-record export or preservation experiment. Native terminal success, all submitted rows processed and none failed establish process acceptance. |
| Duplicate submitted parent keys | Assisted/offline preflight rejects all duplicate/conflicting rows before upload; do not use a native collision as the safeguard |
| Missing parent | Complete exact-predicate GET returns zero; route parent creation separately |
| Ambiguous/conflicting parent evidence | Stop without guessing or creating another entity |
| Invalid date/decimal/length/header or unsupported field | Preflight blocks before upload; no coercion or foreign schema reuse |
| Invalid or unresolved context, reference or value-set code | Block the affected row before upload and report the field and lookup scope. |
| Classification label or exact code | Match the current eligible target lookup, write the exact stored code, and show input and stored values in preview. Ambiguous labels or code/label collisions require disambiguation. |
| Mixed classification and other reference inputs | Resolve each requested reference under its own contract. Validate country, currency, calendar, supplier-site and invoice/completion mappings where applicable. |
| Missing classification mapping, wrong context or excessive length | Block before upload. Validate the native code against stored-value bounds and free text against applicable FORMAT bounds. |
| Context-dependent text and lookup | Preserve valid FORMAT text and resolve TABLE-backed labels to their stored keys using the applicable context and value-set metadata. |
| Text boundaries and CSV characters | Check exact configured maximum and maximum-plus-one; preserve quotes, commas, Unicode and leading zeros using native CSV encoding and quoting; never truncate. |
| New custom prompt | Discover its exact current enabled writable mapping and value set; ambiguous prompts require business disambiguation, not a guessed LeInformation column. |
| Valid parent country name with both country-code cells blank | Validate the existing-country receipt and compatible TerritoryShortName mapping, then continue normal task checks; do not require GeographyCode or TerritoryCode. |
| Country-code cells supplied without TerritoryShortName | Block before upload with the exact missing country-name input, including when both codes or financial context are populated. |
| Country name and optional codes conflict | Reject the conflicting inputs before preview; never select a country by field order or silently change the parent. |
| Reference read returns complete empty scope | Accept absence within that scope; do not interpret TABLE child/values as the referenced table or user-preferred currencies as all currencies. |
| Missing specialized owner evidence | Return the exact reference key/predicates and owner handoff; unrelated global/FORMAT requests continue without that optional dependency. |
| Empty template and empty input | Schema-only evidence and zero-row no-op respectively; neither proves target financial-state absence |
| Failed/partial template export, lookup or import | Preserve failure class and available logs; no fabricated absence/completion, data-export fallback, Fusion UI fallback or automatic replay |
| Mixed unrelated setup rows or missing metadata | Reject/reroute before upload |

Scenarios are a reusable test matrix, not claims that tests ran. Keep live native results and offline/assisted results separately labelled in the project report.

## Sources and evidence boundaries

| Authority | Exact source and permitted conclusion |
|---|---|
| Current documentation selection | [Oracle Financials current landing page](https://docs.oracle.com/en/cloud/saas/financials/index.html) resolves to 26D; [26D API/BO/schema index](https://docs.oracle.com/en/cloud/saas/financials/26d/api.html). Recheck at execution; 27A readiness publication alone does not establish available task reference pages. |
| Published public REST | [26D financial endpoints](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html), [26D common endpoints](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/rest-endpoints.html), and [legalEntitiesLOV GET](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/op-legalentitieslov-get.html): public reference retrieval, queryable fields and identity lengths. No financial-write route is inferred. |
| Published product behavior | [26D UBL delivery](https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/xml-ubl-2-1-transaction-delivery-and-final-printing.html): legal-entity financial task and reserved LE_INFORMATION16 purpose. It does not define this CSV's native value conversion. |
| Published data model | [26D XLE_ENTITY_PROFILES](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/xleentityprofiles-9430.html) and [26D XLE_FIRSTPARTY_INFORMATION_V](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/xlefirstpartyinformationv-3533.html): unique identifier, financial storage families and context-sensitive activity interpretation. These are model evidence, not writable API contracts. |
| Published related registration/ledger view | [26D XLE_LE_FROM_REGISTRATIONS](https://docs.oracle.com/en/cloud/saas/financials/26d/oedmf/xlelefromregistrations-3539.html) joins legal entities, registrations, jurisdiction/geography and ledger/business-unit relationships. It is not the financial-information table, a one-row-per-parent state read, or permission to change those dependencies. |
| Published configuration semantics | [26D value-set attributes](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html), [validation types](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oaext/validation-type-options-for-value-sets.html) and [lookup-backed table validation](https://docs.oracle.com/en/cloud/saas/applications-common/26d/facia/create-and-edit-table-validated-value-sets-based-on-lookups.html) distinguish format limits, table predicates and displayed/stored values. Configuration reads are not proof that an identical implementation revision is deployed or that every importer executes every UI validator. |
| Published native-code evidence, older-topic gap | [25D AR_DOCUMENT_TRANSFERS_V](https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/ardocumenttransfersv-7687.html) compares LE_INFORMATION16 with ORA_XML_WITH_PDF. The current-release view topic was unavailable. This supports a literal, not a universal enum/default, writable route or deployed-source revision; apply the design resource compatibility gate. |
| Published business object/service | [26D Legal Entity SDO](https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/legalentity-d16455e37057.html) contains LeInfoDev. [26D Legal Entity service](https://docs.oracle.com/en/cloud/saas/financials/26d/oeswf/legalentity-d16455e3133.html) is deprecated and Oracle-internal-only: do not invoke its advertised create/update operations as a substitute. |
| Published record scope | [26D setup-data update rules](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/key-information-about-setup-data-export-and-import-processes.html): a target record absent from the package is not modified; submitted matching records are updated according to package values. This record-level rule does not prove blank-cell preservation within a submitted row. |
| Published migration and security, older-topic gap | [26D CSV package guide](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html) describes format preservation, retained CSV members and export/import roles. Its UI procedure is source context, not an execution route for this skill. [26B Financial Application Administrator](https://docs.oracle.com/en/cloud/saas/financials/26b/oafrm/Financial_Application_Administrator_job_roles.html) lists task privileges. The current-release role topic was unavailable; verify actual access. Never borrow the parent SOAP privilege code as this task's privilege code. |
| Native runtime contract | Effective catalog plus fresh exact-task setupTasks, task-to-BO metadata and native template XML/headers establish the selected route and package. Revalidate each target; keep byte provenance and runtime observations in the ignored project. They do not prove implementation revision or all accepted value combinations. |
| Implementation-source boundary | No implementation-source revision is established by this contract. Discover connected CodeSearch/source-search capabilities or repository source references when available; cite exact repository path and revision for any added source claim. Never invent a CodeSearch URL or equate a source revision to a deployed target. |
| Native country serialization boundary | For the supported XLE_ENTITY_PROFILE existing-parent financial update, TerritoryShortName supplies the country-name resolution input; GeographyCode and TerritoryCode are optional and are insufficient substitutes, individually or together. This is native processing evidence for a compatible package contract, not a published universal CSV minimum, a database required-column list, a new UI field or a claim about every other parent attribute. Revalidate template compatibility and retain detailed authoring evidence only in the ignored project. |
| Conservative FSCR policy | Existing-parent restriction, one row per key, existing-country reference preflight, template-only exports, no Fusion UI, no implicit clearing request, submitted-row validation without blanket optional-field proof, related-task routing and source-backed mapping rules are FSCR safeguards. |
| Inference boundary | Similar names, storage columns, context samples and template presence do not prove supported operations, business meanings, uniqueness, defaults or value sets. Mark missing facts as source gaps and block dependent requests. |
