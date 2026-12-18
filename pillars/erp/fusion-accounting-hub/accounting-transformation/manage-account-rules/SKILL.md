---
skill_id: "erp.fusion-accounting-hub.accounting-transformation.manage-account-rules"
name: "Manage Account Rules Setup Task Guidance"
description: "Provides task-specific setup guidance for Manage Account Rules under the Accounting Transformation functional area."
layer: "pillar"
pillar: "ERP"
offering: "Fusion Accounting Hub"
functional_area: "Accounting Transformation"
functional_area_code: "ORA_FIN_ACCOUNT_TRANSFORM"
task_code: "XLA_MANAGE_ACCOUNT_RULE"
task_name: "Manage Account Rules"
parent_skill_id: "erp.fusion-accounting-hub.accounting-transformation"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "REST"
businessObject: "accountingSetupAccountRules"
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
type: "import"
execution_mode: "hybrid"
owner_team: "ERP fusion accounting hub pillar team"
version: "0.1.54"
inputs:
  - "implementation_objective"
  - "project_context"
  - "requested_operation"
  - "account_rule_search_criteria"
  - "account_rule_definition"
  - "account_rule_detail_definitions"
  - "setup_data_source_or_artifact"
  - "target_fusion_environment"
  - "data_loader_request_id_or_ucm_content_id"
  - "execution_approval"
outputs:
  - "validated_account_rule_definition"
  - "account_rule_search_results"
  - "data_loader_artifact_or_preview"
  - "operation_result"
  - "verification_result"
  - "skill_run_record"
  - "token_usage_record"
depends_on:
  - "core.data-loader"
  - "erp.financials.financial-reporting-structures.manage-account-combinations"
uses_core:
  - "core.data-loader"
  - "core.fusion-api.rest-api-client"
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
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-account-rules/current/"
    versioning_policy: "major-new-version-minor-confirm-update"
  - artifact_type: "validation_result"
    default_location: "project/{project_id}/artifacts/pillars/erp/fusion-accounting-hub/accounting-transformation/manage-account-rules/current/"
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
side_effects:
  - "Reads registered Data Loader and Fusion REST metadata for accountingSetupAccountRules."
  - "May create, update, or delete Account Rules and Account Rule Details only through core.data-loader after its immutable-preview and explicit-approval gates."
required_privileges:
  - "Access to the registered accountingSetupAccountRules Data Loader business object when preparing or executing a mutation."
  - "Privileges for the requested GET, POST, PATCH, or DELETE operation."
---

# Manage Account Rules Setup Task Guidance

## Purpose

Searches, retrieves, creates, and maintains Subledger Accounting Account Rules. Use the supported Account Rules REST resources directly for read-only operations and the registered REST-mode Data Loader business object `accountingSetupAccountRules` for mutations.

## Setup Task Skill Contract

- task_code: `XLA_MANAGE_ACCOUNT_RULE`
- task_name: `Manage Account Rules`
- parent_skill_id: `erp.fusion-accounting-hub.accounting-transformation`
- pillar: `ERP`
- offering: `Fusion Accounting Hub`
- functional_area: `Accounting Transformation`
- functional_area_code: `ORA_FIN_ACCOUNT_TRANSFORM`
- available_flag: `Y`
- export_import_supported_flag: `Y`
- csv_export_import_supported_flag: `Y`
- dataloader_import_mode: `REST`
- businessObject: `accountingSetupAccountRules`
- source_catalog: `knowledge/setup-task-catalog/effective/setupTasksAll.json`

## Usage and Execution Boundary

Use this skill to prepare, validate, preview, create, update, delete, retrieve, or verify Account Rules and their complete Account Rule Details child set, including conditional and unconditional details.

Use the supported Account Rules REST parent and details-child resources directly for read-only search, browse, existence checks, exact-parent retrieval, complete-rule retrieval, and semantic verification. These GET operations do not require routing through `core.data-loader` or generating Data Loader samples. Route every source file, sample request, conversion, mutation preview, upload, initiation, mutation-status check, and diagnostic through `core.data-loader`. A request to change Fusion authorizes validation and preview only unless the current core approval contract's exact same-request exception is explicitly invoked. Task rules return validation readiness before core obtains execution approval.

## Setup Task Metadata

- Task name: `Manage Account Rules`
- Task code: `XLA_MANAGE_ACCOUNT_RULE`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: catalog-supported but not selected by this skill
- Data Loader import mode: `REST`
- Business Object: `accountingSetupAccountRules`

## Core Data Loader artifact contract for 26D

Use the installed `core.data-loader` file-based preflight and approval workflow.
Read `core/data-loader/SKILL.md`, `core/data-loader/task-hook/SKILL.md`, and
`core/data-loader/references/task-rule-registry-execution.md` before loading.

Core must first finish source conversion, mapping and validation, persist the
final immutable upload archive and its preflight envelope, and verify
`taskRouted: true`, `mappingComplete: true` and the matching archive SHA-256.
Then invoke Task Hook's `data-load` with the selected task context, exact task
name and positive sequence. Evaluate its returned graph against records read
from that exact prepared archive, using verified live field and key mappings.
Compare every action, identity, value, omission and parent/child relationship
with the validated request; proposed rows alone are not artifact evidence.

Return ordered `ruleResults` through `build-data-load-preview`, with
`finalData.archiveSha256` identifying the inspected archive. Display core's
official preview and follow its contextual approval policy, including only its
explicit same-request exceptions. After approval, use Task Hook's
`approve-data-load-preview` and `verify-approved-data-load-archive`; persist the
returned `taskValidationEnvelope` unchanged. Submit using the retained preflight
and verified task envelope through core's `--approved-preflight-envelope`,
`--task-validation-envelope` and `--approve-upload` interface.

Keep archives and internal preflight/preview/approval artifacts in the selected
project's permitted directories under core's storage and redaction rules.
Never handcraft or modify an envelope or perform task-local submission.
A changed source, mapping, target, task context or archive invalidates the
pending validation/approval and requires fresh preflight and Task Hook checks.
After approval, submit the retained exact archive without reopening original
sources, regenerating payloads or repeating live validation. Retain confirmed
request receipts and follow core's recovery and transient-artifact cleanup rules.

## REST Data Loader Mutation Workflow

`CSVExportImportSupportedFlag` is catalog capability metadata only. Because this skill has `dataloader_import_mode: REST` and the registered business object `accountingSetupAccountRules`, do not run an FSM setup-task export, setup-data export validation, reference-data export validation, or FSM import as a mutation prerequisite. Use the registered REST Data Loader contract directly:

1. Generate and retain the current editable sample, attribute-details workbook, and key-fields workbook through `core.data-loader`, then prepare and validate the XLSX or DAT with `accountingSetupAccountRules` as the exact business object. Treat these three current server-produced files as one preflight evidence set; do not reuse an older key workbook after the target registration changes.
2. After core preflight retains the final immutable ZIP, invoke Task Hook data-load and evaluate the task graph against that archive and its verified mappings. Return ordered ruleResults and finalData.archiveSha256 through build-data-load-preview.
3. Display core's official preview and use its current artifact-bound approval contract. Task validation does not authorize a write or require prior approval.
4. After approval, obtain Task Hook approval and archive verification, then submit the exact retained ZIP once through the approved preflight and unchanged taskValidationEnvelope. When initiation is accepted, return its complete Data Load In Progress result and Request ID immediately; do not poll, inspect status, retrieve errors, perform an Account Rules GET, or claim semantic mutation success in that request.
5. When creating a new parent with details, prefer one validated and approved artifact when live child metadata exposes `ApplicationId` and `SegmentRuleCode` as an alternative parent user key: leave `SegmentRuleId` blank on the new parent and children, and repeat the parent's exact `ApplicationId` and `SegmentRuleCode` on every child. Use the staged parent-first route only when the target registration lacks that alternative user key or when reconciling a partial result.
6. Only on a later explicit status, progress, results, errors, or verification request, pass the retained or caller-supplied Request ID or UCM Content ID to `core.data-loader`. If the load remains nonterminal, return that status and stop. If it fails or partially succeeds, return the complete Data Loader diagnostics and do not retry or perform Account Rules semantic verification. Only a terminal successful load permits the operation-specific Account Rules verification below.

Use this task metadata when invoking `core.data-loader`:

- Offering: `Fusion Accounting Hub`
- Functional area / Setup Object: `Accounting Transformation`
- Setup task name: `Manage Account Rules`
- Setup task code: `XLA_MANAGE_ACCOUNT_RULE`

Do not route this skill through FSM export or import. Obtain the exact parent and child file discriminators from the current editable sample and key metadata generated by `core.data-loader`; do not carry design-time discriminator names into runtime execution.

## Runtime Evidence Boundary

Use Fusion REST services as the runtime reference and `core.data-loader` as the only mutation route. Runtime-authoritative evidence is limited to: live Data Loader metadata and generated templates for the registered REST business object; supported read-only target REST/LOV responses, including existing-object GET state; deterministic defaults explicitly defined by this skill; and caller-supplied values only where the REST contract requires an input rather than exposing a resolver. Validate caller-supplied values through the applicable REST lookup whenever one exists.

Non-runtime design materials cannot satisfy a runtime identity, eligibility, required-field, defaulting, or mutation-readiness gate. When a technical value required by the live Data Loader contract cannot be resolved from the allowed runtime evidence, classify a `Technical lookup gap` or `Unsupported target contract` and stop before preview. When REST omits only optional UI applicability metadata, disclose that limitation, continue only under the documented REST contract, and do not claim exact UI-choice equivalence.

## Missing Value Set identity

Execute `resolve_value_set` in
[ora_reference_lookups.md](ora-resource/ora_reference_lookups.md) through the
existing core REST client. The user supplies the business code and member;
resolve omitted technical IDs from REST evidence without requesting them from
the user. The reference contains the complete discovery procedure, numeric
bounds, time limits, identity verification and unchanged context-key navigation.
Reuse current receipts and resolve only fields still missing. An existing rule
or application context is not required for the exact-code numeric-predicate path.
For INDEP/SUBSET, use the exact validated member Value as canonical ValueConstant
under the current loader contract. Other validation types keep their existing
controller, format or guarded table-member rules. Input resolution never bypasses
normal task validation or core Data Loader approval.

## REST Candidate Eligibility Contract

Keep REST identity resolution, REST-proven eligibility, and exact UI LOV equivalence separate. A candidate is usable only after the applicable supported REST resource resolves its exact identity and every eligibility field exposed by this contract passes. Follow every page before deciding that an exact candidate is absent or unique; retain the normalized lookup keys, returned count, selected technical identity, fields used for eligibility, pagination evidence, and any cross-application disclosure in the sanitized receipt.

Interpret Boolean-typed flags at the REST boundary by meaning, not by their transport spelling. Account Rules GET returns `EnabledFlag` as Boolean, so `true` is enabled and `false` is disabled; never compare that GET value with the literal string `Y`. A supported REST write may accept Boolean `true`/`false` or string `Y`/`N`, but this skill's Account Rules mutation route is `core.data-loader`, so normalize an explicitly supplied Boolean or Y/N enabled state to uppercase loader `Y` or `N` only when serializing the artifact. Do not copy a REST Boolean directly into a loader cell.

- Use `/subledgerApplicationsLOV` as the canonical application resolver for every Account Rule flow. `/accountingHubApplications` is only a conditional supporting lookup when the caller supplies Accounting Hub process-category, event-class, or event-type context. Validate that hierarchy through `ProcessCategories -> EventClasses -> EventTypes`. Absence from `/accountingHubApplications` does not invalidate an application already resolved through `/subledgerApplicationsLOV`; it blocks only a requested event-context validation because that hierarchy cannot be proven. The Accounting Hub resource is not a COA resolver and cannot derive or validate `AccountingCOAId` or `TransactionCOAId`.
- A Source detail uses `resolve_accounting_value_source`: use the primary accountingSetupSources and conditional accountingSourcesLOV fallback contract below; honor supplied source application; otherwise use the containing Account Rule's `ApplicationId` as implicit context and select exactly one exact same-application candidate. Ask for source application only when no exact candidate exists there but candidates exist elsewhere, even if globally unique. Multiple exact rows in the selected application remain ambiguous. Cross-application selection requires explicit application context. Require REST `VisibleFlag=true` and `DatatypeCode` equal to `C` or `N`; a hidden source or a date source is not eligible as a Rule Detail Source. This date exclusion is detail-specific and does not apply to Conditions. If the current source response omits either required field, classify a `Technical lookup gap`; if it omits enabled-state or other optional UI applicability metadata, disclose that limitation. Then apply the assignment-aware source contract under `ValueTypeCode=S`; do not treat base source eligibility as proof that the source can produce the containing rule's output. Record the result as a `REST-eligible Rule Detail Source`, not an exact UI LOV match.
- A referenced Account Rule must resolve through `/accountingSetupAccountRules`. When the caller supplies referenced-rule application context, resolve it through `/subledgerApplicationsLOV` and search only that application. Otherwise use the containing Account Rule's `ApplicationId` as the implicit search context: select one exact same-application candidate, but if none exists there and exact candidates exist elsewhere, stop and ask for referenced-rule application context. Never infer or auto-select a cross-application reference from global uniqueness. The selected candidate must be enabled (`EnabledFlag=true` on GET), match the containing `FlexfieldAssignModeCode`, and satisfy COA compatibility: when the containing `AccountingCOAId` is non-null, the candidate `AccountingCOAId` must be the same value or null; when the containing `AccountingCOAId` is null, the candidate must also have null `AccountingCOAId`. It must also differ from the containing identity and pass complete paginated reference-graph validation for self-reference, repeated identities, cycles, and the two-level limit. Record the result as a `REST-eligible referenced rule` and disclose an explicitly selected cross-application context.
- A Mapping Set must resolve through `/accountingSetupMappingSets`, belong to the containing `ApplicationId`, and have `OutputType` equal to the containing `FlexfieldAssignModeCode`. When the current response exposes Boolean `EnabledFlag`, require `true`. Do not impose any additional eligibility gate unless the supported REST contract exposes and proves it. Record the result as a `REST-eligible mapping set` under this contract, not an exact UI LOV match.

Classify zero exact candidates globally after complete pagination as unresolved identity, multiple exact candidates within the selected application context as `Ambiguous identity`, a missing referenced-rule application context when matches exist only elsewhere as `Input validation`, a REST-proven eligibility mismatch as `Input validation`, an omitted required loader or eligibility field as `Technical lookup gap`, and omitted optional UI-only applicability metadata as a non-blocking disclosure. Never select the first row, treat incomplete pagination as absence, or use `/accountingHubApplications` as a replacement application catalog.

## Identity and Rule-Type Guidance

- On parent `POST`, accept `Name`, `SegmentRuleCode`, either, or neither. Preserve caller-supplied values; automatically derive only an omitted `Name` or `SegmentRuleCode` using the create naming defaults in [ora_defaulting_rules.md](ora-resource/ora_defaulting_rules.md) and `resolve_account_rule_create_naming` in [ora_reference_lookups.md](ora-resource/ora_reference_lookups.md). `Description` is outside that resolver: never derive it from the rule purpose, conditions, derivation details, mapping set, or generated naming. Use existing Account Rule naming patterns in the resolved application and the requested rule context, with a descriptive fallback when no clear pattern exists. A generated code already in use is a candidate to replace: add or increment a suffix and recheck until an unused code is found. Do not offer an occupied code, stop for a naming decision, or turn an explicit create into a no-op merely because another rule has similar or identical details. Show generated values in the protected core preflight/preview artifacts without a separate naming confirmation. Exact GET, PATCH, and DELETE identity requirements and the Data Loader execution approval remain unchanged.
- Treat the user-facing Rule Type as `FlexfieldAssignModeCode`: `A` for Account Combination, `S` for Segment, and `V` for Value Set. When Rule Type is omitted for a new Account Rule, propose `A` as the default and require the user's explicit confirmation before preview or mutation; do not apply it silently. A supported rule-type flow that explicitly selects `S` or `V` does not need this default.
- Keep `SegmentRuleTypeCode` separate from the user-facing Rule Type. Require the exact value `C` for every parent create or update workflow. For `POST`, generate `C`. For `PATCH`, first verify that the existing parent already has `SegmentRuleTypeCode=C`, preserve that value when the live template requires it, and never use PATCH to change the field. Reject an existing `S` parent and every other value before preview; never convert a seeded rule to custom, generate or mutate `SegmentRuleTypeCode` to `S`, or copy `FlexfieldAssignModeCode` into it.
- Resolve COA identity through `/chartOfAccountsLOV` when the rule or detail is COA-dependent.
- Treat `TransactionCOAId` as read-and-preserve only for every assignment mode. It is not derived or selected by the supported Account Rules UI-equivalent flow: omit or null it on `POST`; on `PATCH`, preserve the exact value from the existing parent REST GET and reject any request to set, clear, or change it. Never copy `AccountingCOAId` into it.
- For `FlexfieldAssignModeCode=A`, distinguish the header branches explicitly. On `POST`, when no COA is selected, leave `AccountingCOAId`, `TransactionCOAId`, `FlexfieldSegmentCode`, and `FlexValueSetId` null or omitted. When an accounting COA is selected, populate only `AccountingCOAId` from its exact `StructureInstanceNumber`, then resolve any `FlexfieldSegmentCode` and `FlexValueSetId` required by the Account Rule header from live Data Loader metadata, an exact existing Account Rule REST GET, or supported read-only REST metadata. COA structure metadata may prove which segment carries a requested qualifier, but it does not make `GL_BALANCING` or any other qualifier a universal mode-`A` default. Apply the read-and-preserve-only `TransactionCOAId` rule above in both branches.
- `FlexfieldAssignModeCode=S` with an exact COA and segment label must derive the parent `FlexfieldSegmentCode` as `SEGMENT{n}`, where `{n}` is the selected dynamic field's positive integer `FND_ACFF_SegSeqNo` from `/accountCombinationsLOV/describe?polymorphicType=accountCombinationsLOV:<StructureInstanceNumber>`. For example, a selected field with sequence `1` yields `SEGMENT1`. Do not use the dynamic field name (for example, `_Company`) or a semantic qualifier (for example, `GL_BALANCING` or `GL_ACCOUNT`) as the parent assignment code in this COA-backed Segment Rule path. An unchanged existing parent may preserve its exact REST value during an unrelated PATCH; a create or a changed segment assignment must use the derived `SEGMENT{n}` value. Resolve the COA through `/chartOfAccountsLOV` and use its `StructureInstanceNumber` as the account-combination COA ID. Require exactly one labelled dynamic field, use `FND_ACFF_SegSeqNo` as the only position source, and read `FND_ACFF_ValueSetInfo` from that field when a raw Segment constant must be resolved. Do not substitute `StructureInstanceId`, infer position from JSON order, use a different COA, derive the field from another Account Rule, or silently accept a conflicting caller-supplied segment code.
- `FlexfieldAssignModeCode=V` requires an exact value-set identity. Resolve the supplied business code through `/valueSets`; if the response omits numeric `ValueSetId`, continue the targeted REST identity discovery in `resolve_value_set` rather than asking the user for an ID or declaring the request unsupported. Existing current-target mode-V rules in the containing application may supply candidate IDs only. Validate each candidate using `/valueSets?q=ValueSetId=<candidate>` and require one terminal result with the exact requested `ValueSetCode` and the same parent `@context.key` before assigning `FlexValueSetId`. This successful reverse lookup supplies identity proof even when the numeric field is absent from the response. If no candidate is available, resolve_value_set uses the exact-code numeric-predicate procedure in ora_reference_lookups.md and verifies the derived ID through the same exact reverse lookup; no existing rule is required. Never copy an unverified candidate, use a member ValueId, or invent a PrimaryKey finder bind. Resolve the Constant separately through the selected validation-type branch, preserving its canonical value.
- For an exact-parent GET, every mutation, or an application-scoped search, resolve and verify application identity through `subledgerApplicationsLOV`. Accept an exact `ApplicationName` or `ApplicationShortName`; if both are supplied, require them to identify the same eligible application. When `ApplicationId` is supplied, verify that it returns the same canonical name and short name rather than treating the opaque ID as self-validating. Do not require application identity for a browse that has no application criterion.
- Description is optional. Preserve a supplied value exactly and enforce the smaller of the registered 240-character limit and the current live limit. When omitted, keep it omitted or blank in the artifact; never synthesize a description.

## Registered Hierarchy

| Level | File Discriminator | REST Navigation | Parent Key | Service Version |
|---|---|---|---|---|
| Parent | Read from the current editable sample | `/accountingSetupAccountRules` | none | Read from current metadata |
| Account Rule Detail | Read from the current editable sample | Follow the Account Rule Details child link or relationship exposed by the current parent response and describe metadata | SegmentRuleId; alternative POST user key ApplicationId + SegmentRuleCode when registered | Read from current metadata |

Read operation support from the current registration metadata rather than an internal REST context name. When that metadata reports rollback or spreadsheet loading as unavailable, never promise those capabilities, route this through ADFdi spreadsheet loading, or automatically replay a failed mutation. XLSX remains a supported local intake format because `core.data-loader` converts and validates it against the registered REST business object.

## Operation Contract

| Requested Operation | Read/Write Method | RestAction in DAT/XLSX | Identifier Contract |
|---|---|---|---|
| Search or browse Account Rules | GET | none | Derive a collection GET from a read-only request such as show, list, find, search, or browse. Translate only criteria that current `accountingSetupAccountRules` describe metadata proves queryable; zero, one, or many rows are valid search results |
| Search Account Rules by related detail | GET | none | Derive a relationship search from wording such as used by, derived from, references, or depends on. Resolve the supplied business value to the canonical parent or detail field value exposed by current REST metadata, narrow the parent collection where possible, and traverse the registered details child only as required to produce matching parent summaries with detail evidence |
| Inspect or existence check | GET | none | Match the natural business identity and require exactly one result when an existing row is expected |
| Retrieve complete Account Rule | GET | none | Resolve exactly one parent, then traverse the registered details child and prove complete pagination |
| Create new parent without details | POST | POST | Leave SegmentRuleId blank; Fusion assigns it |
| Create new parent with new details | POST | Parent POST and child POST in one artifact | When the live child registration exposes ApplicationId + SegmentRuleCode as an alternative parent user key, leave SegmentRuleId and SegmentRuleDetailId blank and repeat the parent's exact ApplicationId and SegmentRuleCode on every child |
| Create child under verified parent | POST | Parent PATCH and child POST | Supply the resolved parent SegmentRuleId on the parent and every child row; leave SegmentRuleDetailId blank for each new child |
| Update parent or child | PATCH | PATCH | Resolve and supply SegmentRuleId; also supply SegmentRuleDetailId for an existing child |
| Update complete rule definition | PATCH plus child POST, PATCH, or DELETE as required | One validated mixed-action artifact when the live registration accepts it; otherwise separately previewed and approved stages with verification between stages | Retrieve the complete existing rule, compare it with the complete desired state, preserve server IDs only for existing rows, leave create IDs blank, and assign one exact RestAction to every changed row |
| Delete parent or child | DELETE | DELETE | Resolve the exact current-target server IDs, apply only deletion restrictions proven by exposed Account Rules REST/Data Loader state, then use the immutable-preview and approval gates. Fusion performs the authoritative validation for unexposed seeded, lock, usage, or reference restrictions before commit |
| Inspect mutation status or errors | GET through core.data-loader | none | Require the accepted mutation's Request ID or UCM Content ID. Do not infer completion from initiation acceptance or poll automatically |
| Verify terminally successful mutation | Direct read-only GET through the supported Account Rules REST parent and details-child resources | none | First require a terminal-success receipt for the exact accepted artifact from `core.data-loader`. Create or update must then match the complete intended parent-and-details state; parent DELETE must resolve to zero exact parents after complete-scope proof; child DELETE must resolve to zero exact details under the verified parent after terminal child-scope proof |

Use `MERGE` as the Data Loader record operation for POST and PATCH records when the generated live template requires a record prefix; use the live template for DELETE record layout. `RestAction` selects the REST verb. GET is read-only and is never emitted as a mutating DAT row.

For a read-only request, distinguish parent collection search or browse, related-detail search, exact parent identity, and complete-rule retrieval. Infer a parent collection search when the caller asks to show, list, find, search, or browse rules using header criteria or requests a browse page. Infer a related-detail search when the requested result is a set of parent rules selected by something used, referenced, derived, or stored in their registered details. Neither search mode requires an exact parent key or a separate declaration of `GET`.

For parent criteria, inspect the current target's supported `accountingSetupAccountRules` describe metadata and use only attributes and comparison forms proven queryable there. Map a caller's business term to a REST attribute only when the mapping is unambiguous. When the caller supplies a display value but the parent stores a technical value, reuse the registered REST resolver whose canonical output maps to that parent field; do not compare the label directly or invent the technical value. Resolve application identity only when application is one of the criteria; a cross-application browse does not require application resolution. Apply server-side filters where supported and never invent a finder, `q` attribute, operator, sort key, or case-insensitive or contains behavior.

For a related-detail search, use the current Account Rules parent describe and the Account Rule Details child metadata discovered from its returned navigation to classify each criterion as parent scope, detail scope, or a business display value that first needs canonical REST resolution. Reuse the resolver whose returned technical value maps to the exposed target field; do not maintain a phrase-by-phrase use-case list or infer a technical value from its label. When one term can map to multiple fields or meanings and the caller's context does not select one, ask for that context instead of scanning on an assumption. Apply all supported parent filters first. For each remaining candidate parent, query its discovered details child using only supported server predicates. When the child endpoint does not support the required predicate, page through the returned child fields and perform only an exact typed comparison against the canonical resolved value; do not use fuzzy, substring, case-folded, or display-label comparison as proof. Honor `ValueTypeCode` and its applicable field group when matching a derivation value, and treat `Conditions` as a parsed expression rather than searching its raw string when the request concerns condition usage.

A normal parent browse may return the requested bounded page. A bounded related-detail search may stop after the requested number of matches, but it must report both result pagination and the parent/detail scan continuation state; a zero result from an incomplete scan means zero in the scanned scope, not global absence. Follow every candidate-parent page and every required child page, including the documented nonoverlapping parent partition fallback when required, when the caller requests all matches, an exact count, or a conclusion that depends on absence or uniqueness. Deduplicate matches by the parent natural identity and retain each matched detail's sequence, `ValueTypeCode`, matched field, canonical matched value, and REST receipt as evidence. Return parent summaries plus match evidence, not every child's complete definition. Search cardinality of zero, one, or many is valid; ambiguity is an error only when one exact rule or one canonical lookup value is required.

When the caller selects a result or requests its complete definition, resolve one exact parent and then use `get_complete_account_rule`. A complete-rule GET must return the parent and every detail with server IDs, sequence, `ValueTypeCode`, all applicable value fields, and the exact `Conditions` string. Follow the registered child navigation and every page; compare retrieved detail count with the response count metadata when available. Never describe a parent-only browse, partial related-detail scan, or bounded result as a complete Account Rule or a complete collection.

Determine the create relationship from live child key metadata. Permit a new parent POST and its child POST rows in one artifact only when the child exposes `ApplicationId` and `SegmentRuleCode` as a registered alternative user key for the `SegmentRuleId` parent relationship. Require both values on every child to exactly match the new parent and leave both surrogate IDs blank. If that alternative key is absent or incomplete, create and verify the parent first and then create the children with its returned SegmentRuleId. Do not invent a SegmentRuleId or use `SourceRef*` fields as relationship keys; those fields are staging/reconciliation annotations only.

## Parent Attribute Contract

Required in the final create state: `ApplicationId`, `SegmentRuleTypeCode`, `SegmentRuleCode`, `Name`, `FlexfieldAssignModeCode`, and `EnabledFlag`. Apply the documented create default before required-field validation: when the caller omits enabled state, set loader `EnabledFlag=Y` and identify it as a generated default in the protected core preflight/preview artifacts. Accept an explicitly supplied enabled state only as Boolean `true`/`false` or uppercase string `Y`/`N`, then normalize it to loader `Y` or `N`; reject blank, lowercase, numeric, and every other representation. For PATCH, omission means unchanged: read the current Boolean `EnabledFlag` through the parent REST GET for semantic comparison and omit the attribute from the mutation when the live template permits. If the live loader shape requires the unchanged field, translate REST `true` to loader `Y` or REST `false` to loader `N`; never copy the Boolean transport value into the loader artifact. Treat an explicit activate request as loader `EnabledFlag=Y` and an explicit deactivate request as loader `EnabledFlag=N`; never infer activation from omission. `SegmentRuleTypeCode` must be `C`. An update is supported only when the exact existing parent also has `SegmentRuleTypeCode=C`; preserve `C` in an update artifact when the live template requires the immutable identity field, but never PATCH it to a different value. `SegmentRuleId` must remain blank for a new REST/Data Loader row even if registration metadata describes it as mandatory; Fusion assigns it.

Apply the registered limits: `SegmentRuleCode` 30 characters, `Name` 80, `Description` 240, `SegmentRuleTypeCode` 1, `FlexfieldAssignModeCode` 1, `EnabledFlag` 1, and `RestAction` 10. After all defaults, shortening, and collision suffixes, require the final `SegmentRuleCode` to match `[A-Z0-9_]{1,30}` and fit the smaller of 30 and the current live limit; require final `Name` and any supplied `Description` to fit the smaller of their registered and live limits. An omitted `Description` must remain omitted or blank. Validate these final values again in the core workflow's prepared parent records against their naming receipt; never rely only on an earlier candidate. The length rule does not replace the exact `EnabledFlag` allowlist of `Y` or `N`. Treat 18-digit identifier fields as digit strings in loader artifacts to avoid spreadsheet precision loss. Omit `SourceRef*` fields unless a separately approved reconciliation design requires them. Emit only fields present in the current registered REST Data Loader template; do not add fields copied from another artifact, environment, or design history.

## Child Attribute Contract

Every Account Rule Detail requires `SegmentRuleSequence` and `ValueTypeCode`. For a child POST paired with a new parent in the same artifact, require the registered alternative parent user key `ApplicationId` and `SegmentRuleCode`, make both values exactly match the parent, and leave `SegmentRuleId` blank. For a staged child POST under an already-created parent, require the resolved `SegmentRuleId`. `SegmentRuleDetailId` remains blank until Fusion creates the detail. `Conditions` is one scalar expression string on the Account Rule Detail returned by REST, not a separate child collection or an array of predicates. Do not emit condition-row implementation fields that are not exposed by the current REST/Data Loader contract. For a new or changed expression, preserve embedded double quotes and use the exact current-target connector tokens `'And'` and `'Or'` including both single-quote characters, plus the exact null operators `Is null` and `Is not null`; bare `And` or `Or`, all-uppercase variants, and connector text whose quote characters were stripped are invalid. Derive each accounting-source condition token from the resolved source metadata and preserve the resulting token verbatim in the DAT.

### Conditions Expression Contract

Model a new or changed Conditions value as a recursive expression before serializing it:

```text
expression := element (connector element)*
element    := predicate | "(" expression ")"
connector  := "'And'" | "'Or'"
predicate  := source binary-operator (source | literal)
            | source null-operator
binary-operator := "=" | "!=" | ">" | ">=" | "<" | "<="
null-operator   := "Is null" | "Is not null"
```

Support repeated connectors, mixed `'And'` and `'Or'`, parenthesized groups, and nested groups. Treat each connector as a three-part lexical token: opening single quote, case-sensitive word `And` or `Or`, and closing single quote. Require one exact quoted connector between adjacent elements, balanced parentheses and quotations, and a complete predicate on both sides of every connector. Reject bare `And`/`Or`, `AND`/`OR`, mismatched or typographic quote characters, and a connector embedded in a source or literal boundary. Do not invent operator precedence. When Codex is constructing a mixed `'And'`/`'Or'` expression from prose and the intended grouping is not explicit, stop and ask the user for the grouping; when the user supplies an exact expression, preserve its explicit grouping.

Use this business-to-scalar operator mapping when constructing a new or changed expression:

| User Meaning | Conditions Token | Right Operand |
|---|---|---|
| Equal to, equals, is equal to | `=` | Required |
| Not equal to, does not equal | `!=` | Required |
| Greater than | `>` | Required |
| Greater than or equal to, at least | `>=` | Required |
| Less than | `<` | Required |
| Less than or equal to, at most | `<=` | Required |
| Has no value, is null | `Is null` | Forbidden |
| Has a value, is not null | `Is not null` | Forbidden |

Map only the meanings above. Ask for the intended comparison when wording such as `matches`, `before`, `after`, `earlier`, `later`, `minimum`, `maximum`, or a negated phrase does not select exactly one row. Never substitute contains, starts-with, ends-with, pattern, range, list-membership, or another operator that is not in this contract. Preserve an exact supplied supported token rather than translating it through a display label.

Resolve the left source before selecting an operator. Permit `=` and `!=` for compatible effective character, number, and date values. Permit `>`, `>=`, `<`, and `<=` automatically only for an effective number or date source; for an effective character or unknown datatype, require current-target REST evidence that the requested ordered comparison is supported, otherwise stop before preview. A source-to-source comparison requires both sources to resolve and have compatible effective datatypes. `Is null` and `Is not null` require only the left source and must not carry a right source or literal. Apply the condition-literal contract below when the right operand is a literal. Do not reinterpret an invalid operator after REST rejection or retry with another token.

Keep the expression as one Conditions scalar on the Account Rule Detail identified by current loader metadata. Double quotes around source names and single quotes around logical connectors are business-expression characters. JSON backslashes used to escape embedded quotes are transport encoding only; let core perform transport escaping. Before preview, create a complete-expression receipt recording every ordered predicate, exact connector, grouping, comparison operator and operand category. Reparse the exact Conditions scalar in the core-captured detail record and reconcile it with that receipt and each source-operand receipt. Require exact quoted connector tokens `'And'` or `'Or'`; stripped quotes, bare connectors, parse differences or missing captured evidence block validation. Inspect the exact final ZIP retained by core preflight before Task Hook preview; do not substitute a workbook reread. Core verifies and submits those same retained bytes after approval. Fusion post-save GET may reconstruct whitespace; verify a changed expression by comparing parsed predicates, connectors, order and grouping rather than byte equality.

Validate and serialize Conditions only when the user creates, clears, or changes that business expression and the mutation therefore includes the `Conditions` attribute. When Conditions is unchanged, retain its GET value only in the desired-state comparison and omit the attribute from a child PATCH, including a PATCH that changes another field on the same detail; do not parse, repair, or block on the unchanged expression. REST performs the authoritative validation before committing every submitted Conditions value. If REST rejects a submitted operator or expression, preserve its diagnostic and require the user to correct or clarify the business comparison; do not rewrite the operator or retry automatically. If live Data Loader metadata or preview proves that an unrelated detail PATCH cannot omit Conditions without clearing or resubmitting it, classify an `Unsupported target contract` and stop rather than changing the expression implicitly. Enforce the current target's 200 parsed-condition-entry limit rather than a 4,000-character limit; nested bracket-only entries can consume parsed entries, so do not describe the boundary as 200 atomic predicates.

Conditional value fields:

Treat technical resolution and detail eligibility as separate checks. After resolving a candidate, apply only the eligibility rules proven for its `ValueTypeCode` and the containing `FlexfieldAssignModeCode`: assignment-aware Constant placement, same-mode and acyclic Account Rule references, same-application/matching-output Mapping Sets, the Formula detail's mode and same-application restrictions, and the assignment-aware Source rule below.

- `ValueTypeCode=A` (detail type **Account Rule**): for a new or changed reference, query `/accountingSetupAccountRules` by exact referenced code or exact name and follow every collection page so the same-application and cross-application outcomes are known. If the caller supplies referenced-rule application context, resolve it through `/subledgerApplicationsLOV`, filter the exact candidates locally by that `ApplicationId`, and require exactly one row in that application. If the caller omits referenced-rule application context, use the containing Account Rule's `ApplicationId` as the implicit context and require exactly one exact candidate there. When no exact candidate exists in the containing application but one or more exact candidates exist in other applications, stop and ask the user for referenced-rule application context; show only non-sensitive application choices and never auto-select a cross-application candidate, even when it is globally unique. Multiple exact candidates in the selected application are ambiguous, and zero exact candidates globally are unresolved. Once one candidate is selected, require the referenced header's Boolean GET `EnabledFlag=true` and its `FlexfieldAssignModeCode` to equal the containing rule header's `FlexfieldAssignModeCode`: Account Combination can reference only Account Combination, Segment only Segment, and Value Set only Value Set. Also compare the two headers' `AccountingCOAId`: when the containing value is non-null, accept only the same candidate value or a null candidate value; when the containing value is null, accept only a null candidate value. Do not fall through to an outside-application candidate when the selected same-application candidate fails eligibility. Exclude a candidate whose exact identity tuple `ApplicationId + SegmentRuleTypeCode + SegmentRuleCode` equals the containing rule. Retrieve every page of the selected rule's reachable Account Rule references and reject any repeated identity or path that returns to the containing rule; do not accept direct self-reference or an indirect cycle, and preserve the two-level reference limit. Then populate `ValueSegmentRuleApplId` from the referenced header's `ApplicationId`, `ValueSegmentRuleTypeCode` from its `SegmentRuleTypeCode`, and `ValueSegmentRuleCode` from its `SegmentRuleCode`. The referenced header's `SegmentRuleTypeCode` may legitimately be `C` or `S`; never derive the detail field from the containing rule's `SegmentRuleTypeCode`, assignment mode, or a locally assumed `C`. For PATCH of an unchanged reference, preserve the exact existing `ValueSegmentRuleApplId`, `ValueSegmentRuleTypeCode`, and `ValueSegmentRuleCode` from the complete detail GET; do not ask for application context merely to restate an unchanged identity.
- `ValueTypeCode=S`: use accountingSetupSources first, querying exact source code or name and completing relevant pagination before filtering to the explicit source application or, when omitted, the containing rule application. One exact primary candidate proceeds through existing eligibility checks without requiring an LOV match. Only after a successful complete primary lookup returns zero exact candidates in that application, try accountingSourcesLOV finder findAccountRuleSources under the same source application and rule context. Use only current-described finder binds and exact predicates. Normalize fallback SourceApplicationId, SourceCode and Name to source ownership, code and name; LOV ApplicationId is the containing-context echo, not source ownership. A unique fallback may proceed only when every required identity and eligibility field is proven. Source-not-found requires both complete successful lookups to return zero in the selected context. If implicit context has outside-application candidates, request source-application context only after the same-application fallback is also zero; never auto-select another application. Ambiguity, positive ineligibility, conflicts, missing required fields and required-read failures remain independent blockers and do not trigger fallback. Empty optional LOV cannot invalidate a primary-resolved source. Resolve each detail independently, without inheriting another detail's or condition operand's source application. Select identity before applying eligibility and never fall through to another application after an eligibility failure. A supplied application must agree with the selected row. Explicitly selected cross-application sources are supported; disclose the selected source application when it differs from the containing rule's application. Require Boolean `VisibleFlag=true` and `DatatypeCode` equal to `C` or `N`; reject `VisibleFlag=false`, `DatatypeCode=D`, or any other exposed datatype for a Rule Detail Source. If either eligibility field is absent, stop with `Technical lookup gap`. This does not prevent date sources from being resolved and used in Conditions. Apply assignment-mode compatibility after selecting the exact source. For mode `A`, require nonblank `FlexfieldApplicationName`. For modes `S` and `V`, resolve the required parent segment or value-set identity through its declared resolver. Ordinary C/N sources keep `ValueFlexfieldSegmentCode` null without source/storage datatype equality. An ordinary numeric `N` Source is not invalid merely because a value set stores `VARCHAR2` text. Do not convert source metadata or demand extra datatype lookups to force equality. Enforce source identity, visibility, C/N eligibility, required parent context and assignment restrictions actually proven by current-target REST. Source assignment and Conditions literal typing are separate checks; setup acceptance does not prove future derived-member correctness. When a selected mode-`S` or mode-`V` source has nonblank `FlexfieldApplicationName`, a new or changed detail also requires the exact source flexfield segment and its datatype compatibility with the target output. Preserve `ValueFlexfieldSegmentCode` only for an unchanged source detail from the exact existing REST GET. Because the current Sources REST response does not expose the source flexfield code, selectable source segments, or their physical `SEGMENTn` identity, block a new or changed flexfield-backed mode-`S` or mode-`V` source with `Technical lookup gap`; do not ask for, infer, or fabricate `ValueFlexfieldSegmentCode`. Do not apply these detail-only gates to a source used only in `Conditions`. If enabled-state or other optional UI-applicability metadata is absent, disclose that limitation rather than inventing a filter. Populate `ValueSourceApplicationId` and `ValueSourceCode` from the normalized selected source tuple and record a `REST-eligible Rule Detail Source` receipt. Derive `ValueSourceTypeCode` deterministically: use `Y` when `ValueSourceApplicationId=602`, otherwise use `S`. Do not ask for or infer another source type for a Source detail. Do not derive `ValueSourceOriginCode` from `ValueSourceTypeCode`, application `602`, another application, or an assumed seeded/custom classification; preserve it only from the exact existing detail returned by REST on PATCH, otherwise omit it or leave it null.
- `ValueTypeCode=M`: query `/accountingSetupMappingSets` by exact `Name` or exact `MappingSetCode`, follow every returned page, then require the selected parent row's `ApplicationId` to equal the containing Account Rule's `ApplicationId` and its `OutputType` to equal the containing rule's `FlexfieldAssignModeCode`: `A` for Account Combination, `S` for Segment, or `V` for Value Set. When the current response exposes Boolean `EnabledFlag`, require `true`. When both name and code are supplied, require them to identify the same eligible row. Cross-application or cross-output-type Mapping Sets are invalid even when the global name or code is unique. Populate `ValueMappingSetCode` from the eligible row and record a `REST-eligible mapping set` receipt. `ValueMappingSetCode` is the only applicable Mapping Set derivation field: omit `InputSourceApplicationId`, `InputSourceTypeCode`, and `InputSourceCode` from POST, PATCH, and DELETE payloads when the artifact shape permits omission; otherwise leave their loader cells blank. Never copy them from Mapping Set metadata, preserve them from an existing detail GET, or serialize any nonblank value for them. Reject a preview or artifact that submits any of those three fields with a value. Normal child identity, sequence, `ValueTypeCode`, and changed `Conditions` fields remain governed by their separate contracts. Do not impose an additional eligibility gate that is absent from the supported REST response.
- `ValueTypeCode=C`: derive the detail field from `FlexfieldAssignModeCode`. For `A`, populate only `ValueCodeCombinationId` from one exact account-combination REST receipt and leave `ValueConstant` null. If the completed exact lookup returns zero, use the controlled CCID-creation fallback below; do not synthesize an ID. For `S`, preserve the exact parent `FlexfieldSegmentCode`, populate only REST-canonicalized `ValueConstant`, and leave `ValueCodeCombinationId` null. For `V`, populate parent `FlexValueSetId` and only a REST-proven canonical `ValueConstant`, leaving `ValueCodeCombinationId` null. An unchanged existing detail REST GET is authoritative for PATCH; every new or changed raw input must pass the assignment-aware REST resolver below.
- `ValueTypeCode=F`: reject Formula details in Account Combination mode `A`. For a new or changed Formula in Segment or Value Set mode (`S` or `V`), resolve the exact supplied name or code through `resolve_formula` using only `accountingFormulas`, scoped to the containing application. Require exactly one definition with matching `ApplicationId` and custom `FormulaOriginCode=C`. Map returned `ApplicationId`, `FormulaCode`, and `FormulaOriginCode` to `ValueSourceApplicationId`, `ValueSourceCode`, and `ValueSourceOriginCode`; set `ValueSourceTypeCode=F` as the deterministic Formula discriminator. `FormulaId` is not the assignment code. Do not query `accountingSourcesLOV` or require a source-finder candidate for a Formula detail. Reject conflicting supplied identity, a different application, seeded/non-C origin, or incomplete definition lookup evidence. Preserve an unchanged existing Formula detail exactly on unrelated PATCH. Formula creation is outside this skill.

Treat `ValueTypeCode` as the discriminator for the detail value field groups. Accept non-applicable fields only when they are omitted or explicitly null; reject a non-null source, mapping-set, constant, formula, or referenced-rule field that belongs to another value type.

Classify every condition operand before serialization:

- For an ordinary accounting source, resolve the source through `/accountingSetupSources` and begin its token as `"<SourceName>"`.
- For a flexfield-backed accounting source, use the same source lookup. When the caller omits the segment or supplies it as blank, deterministically default the condition segment to `All`; when the caller supplies a nonblank segment, resolve and preserve that exact segment and never replace an invalid or unresolved explicit value with `All`. Begin the token as `"<SourceName>"."<ResolvedSegmentOrAll>"`. `FlexfieldApplicationName` selects this two-part path and is never rendered. This default applies only to condition-source operands; it does not default an Account Rule header segment or a Rule Detail Source segment.
- For a formula used only as a condition operand, require explicit Formula classification and its exact name or code. Resolve it through `resolve_condition_formula` using `accountingSourcesLOV` finder `findAccountRuleConditionSources` scoped to the containing application. Require one returned type `F`, same-application, custom-origin `C` tuple and serialize the returned canonical `Name` as `"<FormulaName>"`; block names the supported expression grammar cannot represent unambiguously. Preserve an unchanged existing expression on unrelated PATCH. Do not query `accountingSetupSources` as a formula catalog, populate Formula-detail fields, or infer Formula classification from a failed source lookup.

For each ordinary or flexfield-backed source operand, query all exact name or code candidates with complete pagination. If the caller supplied source-application context, resolve it through `/subledgerApplicationsLOV` and select exactly one candidate in that application. Otherwise use the containing Account Rule's `ApplicationId` as the implicit context: select one exact same-application candidate, treat multiple exact same-application candidates as ambiguous, and when no same-application candidate exists but exact candidates exist elsewhere, stop and ask for source-application context rather than selecting a cross-application candidate. Zero exact candidates globally leaves the operand unresolved. After selecting the candidate, count its resolved `SourceCode` across all source-service application contexts; qualifier decisions are based on `SourceCode`, never on duplicate display names. Count every application occurrence of the code, including a different source kind or display name; do not exempt flexfield-backed sources or sources selected implicitly from the containing application.

Build the complete base operand first, then append the application qualifier only when the same `SourceCode` occurs in more than one application. The qualifier is never prefixed to the source and is never inserted between the source and its segment. Retain the resolved source, segment default or explicit-segment decision, SourceCode cardinality, qualifier decision, and final canonical token in the lookup receipt.

| Source Kind | SourceCode Occurrences | Canonical Form |
|---|---:|---|
| Ordinary | 1 | `"<SourceName>"` |
| Ordinary | More than 1 | `"<SourceName>"(<ApplicationShortName>,S,S)` |
| Flexfield-backed, explicit segment | 1 | `"<SourceName>"."<SegmentName>"` |
| Flexfield-backed, explicit segment | More than 1 | `"<SourceName>"."<SegmentName>"(<ApplicationShortName>,S,S)` |
| Flexfield-backed, omitted or blank segment | 1 | `"<SourceName>"."All"` |
| Flexfield-backed, omitted or blank segment | More than 1 | `"<SourceName>"."All"(<ApplicationShortName>,S,S)` |

For every ordinary or flexfield-backed source occurrence in a new or changed expression, create a condition-source operand receipt before constructing the complete `Conditions` value. The receipt must identify the predicate and operand position and retain `SourceName`, `SourceCode`, selected `ApplicationId` and `ApplicationShortName`, raw `FlexfieldApplicationName`, derived source kind, caller-supplied segment text, segment decision (`not-applicable`, `explicit`, or `defaulted-All`), resolved segment, complete SourceCode occurrence count, qualifier decision, base token, and final canonical token. Do not reduce this evidence to a generic statement that the source lookup passed.

Immediately before preview or artifact generation, first parse the complete final proposed `Conditions` value against the recursive grammar and reconcile its exact quoted connectors, predicates, operators, operand categories, order, and grouping with the complete-expression receipt. Then reconcile every ordinary or flexfield-backed source occurrence one-to-one, in predicate order and operand position, with its source receipt. Require the token in the final expression to equal the receipt's final canonical token exactly. A nonblank `FlexfieldApplicationName` requires the final base token to contain `."<ResolvedSegmentOrAll>"`; an omitted or blank segment specifically requires `."All"`. A blank `FlexfieldApplicationName` requires the ordinary one-part base and forbids a segment component. Recheck qualifier presence and suffix position from SourceCode cardinality during this comparison. A bare or altered connector, missing expression receipt, missing source receipt, uncovered or duplicate expression occurrence, source-kind or segment mismatch, or any manually assembled token that differs from its receipt blocks preview. A caller-provided or task-validation `passed` status is not evidence of either reconciliation.

The rule owner, each explicitly selected detail Source and each explicitly selected ordinary or flexfield-backed condition Source may have different application contexts. Resolve them independently; Formula and Mapping Set ownership restrictions remain unchanged. Existing referenced-rule graphs carry explicit application/type/code tuples: traverse them and enforce cycle, depth and compatibility checks without substituting the containing application or extending caller-fixture application limits to existing nested references.

If the caller supplies an explicit qualifier, validate it against the selected ordinary or flexfield-backed source rather than preserving or inventing non-`S` type/origin values. Disclose an explicitly selected cross-application source. Apply this resolution independently to every condition operand; never reuse one operand's application context for another. Keep a right-side source token quoted and a right-side literal unquoted. If an operand is not explicitly classified as a formula and cannot be resolved as a source, block and ask for its category rather than guessing.

### Condition Literal Contract

For every new or changed binary predicate whose right operand is a literal, resolve the left source through `/accountingSetupSources` and retain `DatatypeCode`, `LookupType`, `FlexfieldApplicationName`, and any value-set-backing attribute exposed by the current response or describe. Normalize the REST datatype codes only as `C` = character, `N` = number, and `D` = date; an absent or different code is unknown. Determine the effective datatype before validating the literal:

- A flexfield-backed source token such as `"<SourceName>"."<ResolvedSegmentOrAll>"` has an effective character literal because the selected segment member is serialized as code text, even when the source row reports `DatatypeCode=N`.
- An ordinary source with `DatatypeCode=N` and a nonblank `LookupType` or REST-exposed value-set backing has an effective character literal because its selected code is serialized as text.
- Otherwise use the exact `DatatypeCode` returned for the selected ordinary source.
- Distinguish absent backing metadata from fields explicitly returned null or blank. For an ordinary `N` source, exposed null/blank `LookupType`, `FlexfieldApplicationName` and value-set-backing fields retain effective `N`. Only positive same-source REST backing evidence permits effective `C`. If a backing field needed to classify a requested text literal is genuinely absent, resolve it read-only; unresolved subtype evidence is a `Technical lookup gap` before preview, not permission for a text-literal trial write. Valid numeric literals may retain provisional confidence; ordered comparisons still need proven effective number/date support. A current-target numeric-condition diagnostic is evidence for that exact source. Successful assignment to a text value set does not establish character Conditions semantics.
- For an explicitly classified formula operand, use the `DatatypeCode` returned by `resolve_condition_formula`, and reject a conflicting caller datatype. Do not infer datatype or ordinary-source subtype metadata from its name. If datatype is absent, disclose unknown validation and apply the existing unknown-expression rules and Account Rules REST validation.

Serialize literal text using the Account Rules scalar grammar, not JSON string syntax. Do not surround a character literal with double or single quotes merely because its effective datatype is character: current REST round trips return alphabetic, alphanumeric, and digit-only character values without literal quotes. Preserve the caller's exact nonblank character token after trimming only unintended outer whitespace. When its spaces, parentheses, quotes, or connector-like text make the predicate boundary ambiguous, require the caller's exact intended scalar expression or current-target round-trip evidence rather than adding escape syntax.

For proven effective `N`, accept only an unquoted signed base-10 whole-number token that the current Account Rules REST parser can validate; reject decimal, exponent, grouping, currency, Boolean, and quoted representations before preview. Preserve leading zeroes in the reviewed scalar token rather than converting the user's text. For effective `D`, do not invent ISO, US, or another universal date representation: the current Account Rules service parses date constants using target-session date conventions and this skill has no REST field that publishes that convention. Require the caller's exact target-recognized date literal or preserve an exact date literal from the same target's existing Account Rule; submit it unchanged and treat REST pre-commit validation as authoritative. If REST rejects it, preserve the diagnostic and require a corrected literal without automatic reformatting or retry.

When the right operand is another source, do not apply literal rules: resolve both sources and compare their effective datatypes. Null operators forbid a right operand. Record the raw `DatatypeCode`, effective datatype and reason, right-operand category, exact scalar literal, and any unavailable datatype/date-format validation in the readiness preview.

Construct and validate the complete desired parent-and-details state before every PATCH. Reject a request to set, clear, or change `TransactionCOAId`; preserve its exact existing REST value when the live template requires the field, otherwise omit it from the PATCH payload. Before changing `FlexfieldAssignModeCode` between `A`, `S`, and `V`, run an exact existence query on the verified parent's registered details child with `limit=1` and only the minimum identifying field required by the current REST contract. If one child is returned, block immediately without retrieving further rows; do not convert or revalidate children into the new mode, and do not combine child DELETE rows with the parent Rule Type PATCH in one artifact. Treat zero children as proven only when the correctly scoped request succeeds, returns no item, and reports `hasMore=false`, `count=0`, or equivalent authoritative terminal evidence. If zero cannot be proven, classify a `Technical lookup gap`. The caller must first complete a separately previewed and approved child-deletion operation, then repeat this existence check and prove zero children before requesting the Rule Type change. When zero children are proven, resolve and validate the header fields required by the proposed new mode and clear only mutable fields that no longer apply. For a PATCH that keeps `FlexfieldAssignModeCode` unchanged but changes `AccountingCOAId`, `FlexfieldSegmentCode`, or `FlexValueSetId`, retrieve every existing detail first and re-resolve every retained detail against the proposed final header context, including details omitted from the user's patch. Block that context PATCH when any retained detail would need a different value-field group, cannot be revalidated, or cannot be represented in the current target loader contract. Never apply an assignment-context PATCH as a header-only change.

For a complete-rule update, compute an exact sequence-keyed semantic diff between current and desired details. Emit child POST for a new sequence with blank surrogate IDs, PATCH for a changed existing sequence with both verified IDs, DELETE for an explicitly removed existing sequence with both verified IDs, and no row for an unchanged detail unless the live template requires it. A missing detail from a partial patch means retain, not delete; removal must be explicit or the user must declare that the supplied list is the complete replacement set. Never PATCH `ApplicationId`, `SegmentRuleTypeCode`, or `SegmentRuleCode`; create a new rule when the natural business identity must change.

Assignment-mode handling:

- Preserve the user's requested combination of assignment mode and detail value type only when the live Data Loader contract represents it and the explicit unsupported combinations below do not reject it.
- Resolve technical fields only through the live target Data Loader template, an exact existing-object REST GET, a supported read-only REST/LOV lookup, a deterministic default defined by this skill, or a caller-supplied value that the REST contract requires and that has passed every available REST validation.
- Do not independently reject a REST-resolved Source, Constant, Formula, condition source, or referenced Account Rule solely because the read-only REST representation omits optional UI applicability or output-capability metadata. Disclose that REST cannot prove exact UI-choice equivalence. For Mapping Sets, always enforce the exposed parent `ApplicationId` and `OutputType` eligibility contract; do not add a flavor-level eligibility gate.

Use this supported-combination contract:

| Assignment Mode | A - Referenced Rule | S - Source | M - Mapping Set | C - Constant | F - Formula Detail |
|---|---|---|---|---|---|
| A - Account Combination | Supported | Supported | Supported | Supported | Unsupported; block before preview |
| S - Segment | Supported when represented by the current target contract | Supported when represented by the current target contract | Supported when represented by the current target contract | Supported with Segment constant placement | Supported with the Formula ValueSource field contract |
| V - Value Set | Supported when represented by the current target contract | Supported when represented by the current target contract | Supported when represented by the current target contract | Supported with Value Set constant placement | Supported with the Formula ValueSource field contract |

Apply the same exact resolver and value-field-group contract for supported `A`, `S`, and `M` details. Constant field placement varies by assignment mode. A formula used only inside `Conditions` remains valid for mode `A` when it is explicitly classified and serialized under the condition-operand contract; it does not make the detail a Formula detail. `Conditions` is otherwise orthogonal to both discriminators. On a new detail, empty or omitted Conditions means unconditional. On PATCH, omission means unchanged; send an explicit blank or null only when the user requests clearing the expression and live Data Loader metadata and preview prove that representation. A populated new or changed value must pass complete expression and operand validation. If the live registration or target template does not expose the fields needed for a requested supported combination, classify it as unsupported for that target and block before preview.

For every supported Account Rule detail in the matrix, the referenced rule must have the same `FlexfieldAssignModeCode` as the containing rule. The matrix does not permit cross-mode references.

### Assignment-Aware Constant Resolution

Use this branch when `ValueTypeCode=C` and the requested value is new or changed rather than preserved unchanged from an exact existing-detail REST GET. Load `ora-resource/ora_input_validation.md` and `ora-resource/ora_reference_lookups.md`; those files own the detailed REST lookup, validation-type, cardinality, timeout, and failure contracts.

| Assignment Mode | Required Input and Resolution | Generated Fields |
|---|---|---|
| A - Account Combination | Resolve one exact COA, obtain its delimiter and ordered dynamic segments from polymorphic account-combination metadata, preserve leading zeroes, and require one exact usable tuple across every segment | Populate `ValueCodeCombinationId` from `_CODE_COMBINATION_ID`; leave `ValueConstant` null |
| S - Segment | Resolve the exact COA and parent segment code, retain semantic and physical segment identities separately, derive its assigned value set, and resolve the supplied exact value or description | Populate canonical returned `Value` in `ValueConstant`; leave `ValueCodeCombinationId` null |
| V - Value Set | Resolve one exact value-set parent and validation type, populate `FlexValueSetId`, and require proof of the member representation Fusion persists | Populate proven canonical `ValueConstant`; leave `ValueCodeCombinationId` null |

For `INDEP` and `SUBSET`, resolve exact `Value` or exact `Description` through the navigated values child. For `DEP`, require and resolve the controlling independent value before the dependent member. For `FORMAT`, accept a literal only and validate it from datatype, subtype, length, precision, scale, case, zero-fill, and bounds metadata; show and confirm any normalization. For `TABLE`, inspect the navigated validation-table metadata and use `attributeDerivationValueSetValues` only with the exact value-set finder, an exact `q` predicate, fields `ValueId,Value,Description`, `limit=2`, `onlyData=true`, and a bounded timeout. Never execute validation-table SQL or retry with an unfiltered scan. Persist `ValueId` instead of `Value` only after a current-target round-trip proves that representation.

### Account Combination CCID Creation Fallback

Use this fallback only when all three scope conditions are true: the Account Rule uses `FlexfieldAssignModeCode=A` (**Account Combination**), the rule is on the selected-accounting-COA branch with an exact `AccountingCOAId`, and the detail uses `ValueTypeCode=C` (**Constant**). The fallback begins only after the exact, complete `accountCombinationsLOV` tuple lookup in that selected COA returns **zero** rows. It is not available for a no-COA mode-`A` rule, another detail type or assignment mode, an ambiguous or ineligible result, or a failed or incomplete lookup, and it never replaces an existing CCID selection.

1. Resolve the exact enabled COA and retrieve its current `accountCombinationsLOV` polymorphic `describe` contract using `StructureInstanceNumber`. Map the user-supplied values only to the returned ordered dynamic segment fields, using `FND_ACFF_SegSeqNo`; retain field names, labels, position, and values as the proposed combination receipt. Require every required segment value from the user. Do not infer values, reorder them from JSON order, normalize leading zeroes, or derive values from another rule.
2. Build a proposed `GlBulkComboInterface.csv` row through the `erp.financials.financial-reporting-structures.manage-account-combinations` handoff contract: resolved COA code and number, the ordered Segment1–Segment30 values, flags/dates only when explicitly supplied or safely defaulted by that skill, and the source `accountCombinationsLOV` describe receipt. Persist the proposed combination and its source receipt separately from the Account Rule preview.
3. Show the exact COA, ordered segment labels and values, concatenated display value, and the planned Account Combinations creation route. Require explicit user confirmation to request this fallback. This confirmation authorizes only the handoff; it is not approval of the FBDI package and is not approval of the Account Rule artifact.
4. After confirmation, invoke `erp.financials.financial-reporting-structures.manage-account-combinations`. This declared pillar dependency applies only to this confirmed zero-result fallback; it is not a prerequisite for other Account Rule operations. The owning skill delegates FBDI validation, final archive preparation, official preview, approval, upload, initiation, status, and diagnostics to its current `core.data-loader` session contract. Use that workflow's approval workflow once; do not require a separate ZIP preview or additional execution approval. This skill must not create the combination directly or invoke an adapter outside the owning skill's route. If that route is unavailable or incomplete, record the workflow gap and stop.
5. When the owning skill reports accepted initiation, return its complete `Data Load In Progress` result and retain the Request ID, UCM Content ID when available, target, and proposed combination identity. Stop without polling, re-querying the CCID, or continuing the Account Rule mutation. Only on a later explicit status or verification request, delegate status and diagnostics through the owning skill's `core.data-loader` route. A failed, partial, pending, or uncertain result blocks this fallback; do not retry or substitute a different route.
6. Only after the later status request proves terminal success for that exact accepted import, re-query `accountCombinationsLOV` by the same exact COA and every ordered segment value. Require exactly one eligible row and use its returned `_CODE_COMBINATION_ID` as `ValueCodeCombinationId`. Revalidate the Account Rule in a fresh core workflow before its official preview and current artifact-bound approval; a saved or expired pending session cannot resume the load. An attachment or initiation receipt alone is not terminal-success evidence.

If the user declines, the import fails or remains pending, the post-import lookup is zero or ambiguous, or the re-queried row is ineligible, stop with the applicable blocker and do not generate the Account Rule Constant detail.

Treat every validation type outside `INDEP`, `SUBSET`, `DEP`, `FORMAT`, and `TABLE` as unsupported until its lookup and persistence contract is documented and proven in the current target. Do not fall through to independent-value handling.

For `/valueSets` reads, request `REST-Framework-Version: 9` and use the exact selected parent's `@context.key` as the opaque navigation key. Build `/valueSets/{@context.key}/child/values` without decoding or percent-encoding the key again; use the same parent key for item and other declared child navigation. Returned links can contain a double-encoded key, so do not prefer them over `@context.key`, extract a key from them, substitute numeric `ValueSetId`, or reconstruct the path from the display code. Keep exact member predicates separate as query parameters. A missing or malformed context key is a navigation-contract gap, not proof that the set or member is invalid. This key is not numeric identity evidence for the separate Account Rule `FlexValueSetId` requirement. Resolve that field independently from runtime-authoritative evidence; never derive it from the parent navigation key, a member key/ValueId, or an unverified candidate from another rule. A zero exact result, timeout, rejected filter, missing controller, ambiguity, malformed metadata, or incomplete scope blocks only the conclusions requiring that evidence.

When an Account Rule collection reports more than 500 parents, do not conclude completeness from ordinary offset pagination. Compare against `totalResults=true` and use nonoverlapping `SegmentRuleId` range partitions with bounded pages until the retrieved unique count equals the reported total.

Preserve unique positive `SegmentRuleSequence` values. On parent create, keep SegmentRuleId blank. On child create, keep SegmentRuleDetailId blank; either keep SegmentRuleId blank and use the registered matching ApplicationId + SegmentRuleCode alternative key for a same-artifact parent create, or populate SegmentRuleId only from a verified existing-parent receipt. On PATCH or DELETE, resolve the parent and child IDs rather than inventing them.

## Business and Lifecycle Guidance

- A segment-specific rule takes precedence over an account-combination rule where both apply. Make that impact visible during design review.
- Do not allow more than two levels of referenced Account Rules.
- Preserve detail and condition sequence because it controls evaluation priority; never reorder rows silently.
- Warn when an unconditional detail precedes another detail because the later priority may be unreachable; do not reorder it without confirmation.
- Offer an evaluation scenario review when the rule contains multiple details or conditions, covering sequence, NULL branches, fall-through, and overlaps when useful. Treat this as advisory and never block preview or mutation because a test matrix or approved precedence statement is absent.
- Resolve mapping sets, sources, supported formula details, condition formulas, constants, COAs, segments, value sets, and referenced rules to the technical fields required by the target loader contract using only the runtime-authoritative evidence defined above. For Mapping Sets, require same application and `OutputType` equal to the rule assignment mode while keeping flavor metadata non-blocking. When REST omits optional UI applicability metadata, disclose the limitation without inventing a gate or claiming UI equivalence; always reject a Formula detail for Account Combination mode.
- Reject duplicate detail key combinations and duplicate `SegmentRuleSequence` values.
- Preserve condition literals and source-name delimiters exactly, escaping them only as required by the generated artifact. Do not impose a punctuation blacklist beyond syntax or length constraints present in the current target Data Loader contract.
- When an existing rule resolves with `SegmentRuleTypeCode=S`, prohibit PATCH of its header, details, or conditions. Require a separately approved create-new or supported replacement decision.
- Before DELETE, resolve the exact current-target parent or detail and enforce every deletion restriction exposed by the Account Rules REST/Data Loader response. Treat `EnabledFlag` only as enabled state; never infer that `Y` proves active use, a lock, or delete ineligibility. A complete related-detail search may prove references from other Account Rules only; do not represent that result as complete usage or lock validation across other accounting components. When seeded ownership, lock state, usage, or external references are not exposed, disclose that they were not independently prevalidated and let Fusion perform its authoritative validation before commit. If Fusion rejects the approved DELETE, preserve and report the server diagnostic and do not retry, disable, remove references, or perform cleanup automatically.
- Do not supply audit fields on `POST`. Limit post-create verification to the rule's business identity and semantic state.

## REST Source Precedence and Readiness

Source details use the primary/fallback policy above; an empty or unavailable optional-only LOV cannot block an otherwise fully validated primary source. Required-read failures never count as zero matches. Keep the two Formula uses separate. Direct Formula details resolve only through
`accountingFormulas` via `resolve_formula`; its unique definition supplies the
assignment identity under the same-application, custom-only and detail-mode
restrictions. An empty or unavailable `accountingSourcesLOV` result must not
block a definition-resolved Formula detail, and no source-finder request is
required for that branch. Formulas used as operands in `Conditions` resolve
only through `accountingSourcesLOV` finder `findAccountRuleConditionSources`
via `resolve_condition_formula`; do not substitute `accountingFormulas` for
that condition lookup. Missing, ambiguous, conflicting or incomplete evidence
from the resolver required by the selected branch blocks that branch.

The definition service exposes neither formula level nor `EnabledFlag`; do not
invent either or treat raw `Status` as an enabled flag. Inspect supported status
semantics when needed, without adding an unexposed applicability gate.

Resolve runtime technical values in this order:

1. Live registered `accountingSetupAccountRules` Data Loader metadata and generated template.
2. Exact existing state returned by `accountingSetupAccountRules` and its registered details child.
3. Supported read-only target REST/LOV lookups, including `subledgerApplicationsLOV`, conditional `accountingHubApplications` event-context validation, `accountingSetupAccountRules`, `accountingSetupMappingSets`, `chartOfAccountsLOV`, `valueSets`, `attributeDerivationValueSetValues`, `accountCombinationsLOV`, `accountingSetupSources`, `accountingFormulas` for direct Formula details, and `accountingSourcesLOV` with `findAccountRuleSources` as the conditional Source-detail fallback or `findAccountRuleConditionSources` for Formula operands in Conditions.
4. Deterministic defaults explicitly defined by this skill and caller-supplied inputs required by the REST contract, after every applicable REST validation succeeds.

Anything outside these runtime evidence classes is non-authoritative for execution and must not fill or approve a required technical value.

Before returning mutation-validation success, reconcile every prepared parent and child record with the resolved operation, exact keys, RestAction, required/generated/defaulted values, omissions and lookup receipts. For each conditional detail, validate the exact prepared archive Conditions scalar with visibly preserved connector quotes and its complete-expression/source receipts. Reconcile prepared archive Name, SegmentRuleCode and Description with explicit/generated/omitted provenance, raw naming stem, effective limits, suffix reservation, final lengths, format checks, complete uniqueness evidence and batch reservations. Block mismatches, unsupported mappings or unresolved required fields; omitted Description must stay omitted or blank. Keep these facts, target and impact evidence in the protected core preflight/preview artifacts. Return ordered ruleResults before core's official preview and approval; the retained archive and matching digest are required; core owns preview formatting and submission approval. Optional evaluation scenarios remain non-blocking. Do not submit a load to discover a known required technical default from its failure log.

Treat accepted initiation, terminal processing, and semantic verification as separate states. An accepted `core.data-loader` initiation is only `Data Load In Progress`; retain its Request ID, UCM Content ID when available, approved artifact identity, operation, target, and business key for a later explicit status or verification request. Do not poll or perform an Account Rules GET in the initiation request.

After a later `core.data-loader` status request proves terminal success for that exact accepted artifact, perform operation-specific semantic verification. For create or update, retrieve the complete Account Rule and compare parent identity and assignment mode, detail count, each detail sequence and `ValueTypeCode`, the applicable value field group, `Conditions`, enabled state, and referenced technical codes. Ignore omitted-versus-null differences for non-applicable value fields. For a new or changed Conditions value, reparse the reviewed expression and the returned canonical string and compare predicates, connectors, order, and grouping; accept whitespace-only reconstruction differences and retain the returned canonical string, but report every semantic difference. For parent DELETE, require a complete-scope exact identity query to return zero parents. For child DELETE, require the exact sequence under the verified parent to return zero details with terminal child-scope evidence. Report process success separately from semantic verification, report partial verification when GET omits a requested field, and never claim full semantic verification from process success alone. A nonterminal, failed, partially successful, ambiguous, or incomplete-scope result never satisfies semantic verification.

## Runtime Contract Provenance

Apply evidence redaction before persistence or display, following the owning
[error-handling contract](ora-resource/ora_error_handling.md).

Value-set navigation was checked against current-target REST Framework Version 9
responses on 2026-11-03: the parent `@context.key` supplied the usable encoded
segment while returned links contained double encoding. The public
[26D valueSets contract](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-valuesets-get.html)
documents numeric identity and finder fields that a target may not expose.
Require current target evidence for those fields and finder binds; a public
schema alone does not prove that a numeric-identity lookup works on the target.

The Formula detail versus Conditions routing above follows developer-supplied
product guidance and the definition fields observed in the target REST describe.
The latest available public Financials documentation checked on 2026-11-02 was
the [26D REST endpoint index](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/rest-endpoints.html);
it does not list `accountingFormulas` or `accountingSourcesLOV`. Treat these lookup
contracts as developer guidance verified against current-target metadata, rather
than as publicly documented 26D endpoints. Verify required fields and finders on
the selected target before use.

The latest Accounting Hub documentation located on 2026-11-04 was [26D How You Define Account Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiac/how-you-define-account-rules.html) and [26D Account Rules](https://docs.oracle.com/en/cloud/saas/financials/26d/faiac/account-rules.html); no newer Accounting Hub documentation was located. These describe Source derivation and cross-application reuse but do not publish a source/storage datatype equality gate. Ordinary N Source/text-value-set acceptance and numeric-condition rejection were distinguished on the selected test target; this is not a universal compatibility matrix or proof of transactional derivation. Ground each execution in its current target contract.

Use only the following evidence classes while executing this skill. Do not retain environment-specific example object names or other non-runtime design history as evidence.

| Evidence Class | Allowed Use | Required Receipt |
|---|---|---|
| Live Data Loader contract | Prove the registered business object, parent-child hierarchy, fields, keys, lengths, operations, generated identifiers, and accepted artifact shape | Target, release, as-of time, business object, generated metadata or template identity, sanitized fingerprint, and fields used |
| Supported read-only REST or LOV response | Resolve identity, cardinality, exposed eligibility, technical values, and supported navigation | Target, release, as-of time, method and resource name, normalized filter or key, requested fields, result count, pagination or terminal evidence, selected natural key, and sanitized fingerprint |
| Exact existing Account Rule REST state | Preserve unchanged values, obtain server identifiers, compute a semantic diff, and verify the result | Exact parent business identity, registered child scope when used, fields returned, pagination or existence evidence, and sanitized fingerprint |
| Deterministic skill rule | Transform already resolved inputs only where this skill explicitly defines the mapping or default; never use it to fabricate an identity or replace a required lookup | Rule name, resolved inputs, generated value, and disclosure in preview |
| Conservative safety policy | Restrict an operation or stop when runtime evidence is absent, ambiguous, unsupported, or unsafe | Failure class, missing or conflicting evidence, affected field or operation, and safe next action |

Target-specific results must be refreshed on the current target before mutation and must not be promoted to a universal REST claim. Store only sanitized evidence needed for the decision; never persist credentials, authorization headers, tokens, customer-sensitive payloads, or raw responses when a field-level receipt is sufficient. If a required technical value cannot be reproduced from the permitted runtime evidence, stop with `Technical lookup gap` or `Unsupported target contract` rather than relying on design history.

## Rule Resource Read Order

Before returning task-validation results for core preview, evaluate the task-local resources in this order:

1. `ora-resource/ora_input_validation.md`
2. `ora-resource/ora_reference_lookups.md`
3. `ora-resource/ora_dependency_readiness.md`
4. `ora-resource/ora_defaulting_rules.md`
5. `ora-resource/ora_design_enforcement.md`
6. `ora-resource/ora_error_handling.md`

The resource-authoring workflow intentionally does not create `ora_rest_execution.md`, `ora_bulk_intake.md`, or `ora_input_intake.md`; those responsibilities belong to this runbook and `core.data-loader`.


## Download Fusion Data Loader Sample

Use this workflow when `dataloader_import_mode: "REST"` and a Fusion Data Loader sample is needed for the task’s business object.

1. Confirm that `accountingSetupAccountRules` is the exact registered Data Loader business object.
2. Generate the default editable XLSX sample through `core.data-loader`:

   ```bash
   python3 core/data-loader/scripts/generate_sample_dat.py \
     "accountingSetupAccountRules" \
     --output-dir "<project-artifact-directory>"
   ```

3. Keep the current target-generated evidence set together:
   - editable sample
   - attribute-details workbook
   - key-fields workbook
4. Review the parent and child headers, surrogate and alternative user keys, lengths, operation support, and generated-ID roles before preparing source data. Do not pair an editable sample with older attribute or key workbooks. The operation uses read-only Fusion metadata and does not upload or import data.
5. Use the current editable workbook as the starting point for the later Data Loader preparation and approval workflow, and retain all three files as preflight evidence.



## Inputs

- `implementation_objective`
- `project_context`
- `requested_operation`
- `account_rule_search_criteria`
- `account_rule_definition`
- `account_rule_detail_definitions`
- `setup_data_source_or_artifact`
- `target_fusion_environment`
- `execution_approval`

## Outputs

- `validated_account_rule_definition`
- `account_rule_search_results`
- `data_loader_artifact_or_preview`
- `operation_result`
- `verification_result`
- `skill_run_record`
- `token_usage_record`

## Implementation Notes

Use the parent functional-area skill `erp.fusion-accounting-hub.accounting-transformation` for functional-area sequencing and scope decisions. Preserve supplied values literally except for documented defaults, never store credentials, and never infer approval from a plan or preview request. Track token usage for any generated project artifact or skill-run record using the manifest policy.
