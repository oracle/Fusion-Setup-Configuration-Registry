# Dunning input validation

Execution-blocked static task guidance. Field, dependency and execution holds remain. Compiler completeness does not qualify candidate preparation or import.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Exact plan identity | Name and explicit intended operation | Clarify; do not silently create or update | Establish exact Name and context; do not assume same-name-per-set uniqueness | Every request |  |
| Treatment route | AgedStagedFlag | Clarify aged or staged intent | Use the methodology binding owned by reference lookups | Every proposed plan | verify_dunning_methodology |
| Set context | SetCode | Clarify reference-data ownership | Establish existing target set through the reference contract | Plan and selected details | resolve_dunning_reference_set |
| Aged reference inputs | BucketName; detail BucketSequenceNum | Clarify missing aged bucket/line context | Supply exact references; internal IDs are application-resolved | Aged route | resolve_dunning_aging_context |
| Letter identity | TemplateName; a supplied XdoTemplateId is unverified transport evidence, not a substitute for letter selection | Ask for the exact letter/template name; never invent or derive a numeric template ID from a string identifier | Pass the letter intent to verify_dunning_template_asset; retain any supplied numeric ID for verification and block candidate construction until the report/layout-to-ID mapping is established | Each selected detail | verify_dunning_template_asset |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Package schema | Require exact task identity, three entity headers and derived child-to-parent Name links; never replace export-local node ordering with a guessed global sequence | Any package reasoning |  |
| Name | EO requires Name and declares Name-only uniqueness; duplicate error is IEX:::DUPE_DUNNING | Plan identity |  |
| StageNumber | Require a positive supplied integer; staged create UI marks it required. Ask for a missing staged value; do not allocate it from the EO expression. No contiguity or business maximum is established, so do not invent either; qualify duplicate/key and operation behavior at DUN.DESIGN | Staged detail; supplied stage values |  |
| WaitDays | Staged requires non-null integer >=0; zero is permitted by the reviewed rule. IEX:::POSITIVE_DAYS_REQUIRED reports the known invalid path | Staged detail |  |
| CallbackDays | CallbackFlag Y requires non-null positive CallbackDays; do not infer a value for N or null | Callback requested |  |
| Additional transported plan fields | DunningLevel describes dunning scope; descriptive Party/Account/BillTo/Delinquency terms are not a qualified wire-code list. IncludeTrxCopy concerns invoice-copy inclusion, but its codes/defaults and delivery behavior remain unqualified. ProgramUpdateDate records concurrent-program update history, not a business effective date; clarify a requested change rather than treating it as StartDate/EndDate. None of these source meanings qualifies a create/update or silent omission | DunningLevel, IncludeTrxCopy or ProgramUpdateDate selected |  |
| TemplateName | Non-null required; IEX:::NO_LETTER_NAME is the observed null validation. This does not prove target asset existence | Selected detail |  |
| Audit/history inputs | Reject business-requested changes or clears to CreatedBy, CreationDate, LastUpdatedBy, LastUpdateDate and LastUpdateLogin: all five are IsUpdateable=false in each of the three import VOs. They are package/history fields, not user-editable inputs. Do not infer create omission, audit regeneration or transport carry-through behavior; retain the full source package and require its separately qualified operation/preservation contract before building | All three entities |  |
| Date and precision contracts | Retain the supplied value and its intended calendar meaning; ask when it is ambiguous. Do not infer wire format, timezone conversion, byte/character length units or unproven limits from EO annotations or a sample. A request needing an unqualified date/precision encoding remains evidence_unresolved at DUN.DESIGN; no candidate may serialize or truncate it | Unqualified fields |  |
| Operation and transport contract | Capture the requested operation, exact entity/field/value, and omission versus explicit-clear intent. Evaluate known input rules first, then carry unresolved create/update mutability, matching, transport encoding and rename consequences to the blocking DUN.DESIGN gate. Do not turn unresolved evidence into product-unsupported status or a candidate; trusted platform helper definitions are outside task-level review | Before any executable candidate |  |
| Omitted detail/translation rows | Preserve existing rows; absence is not a delete or replace instruction. A candidate must retain/reconcile them through a qualified implementation | Update or partial business input |  |
| Explicit blank business field | Treat as a clear request; validate requiredness, identity/key, service-history, type and operation eligibility before any candidate. Reject invalid clears; do not silently ignore the blank or substitute a default. Zero and false are supplied values | Deliberately blank field represented by the selected input format |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Any unresolved material reference or operation field | Blocked for candidate preparation; preserve the original request and identify the affected field and evidence owner | Route reference gaps to the six named resolver contracts and operation/encoding gaps to DUN.DESIGN. Record source identity, needed target evidence and the next verification step; resume only after the affected evidence is verified and fresh checks pass. Do not infer invalid product behavior from missing evidence or start prerequisite creation implicitly |  |

## Input Review Boundary

The input tables define how to collect intent, reject known-invalid input and
return unresolved evidence. Their authoring completeness does not establish
field-level FSM operation support. All 44 create/update dispositions below
remain unresolved, including transport treatment of read-only audit fields.
The date/precision encoding and template numeric-ID mapping gaps remain open
under DUN.DESIGN and the owning reference contract. The local offline adapter does not qualify these operations. Candidate
preparation and live execution remain blocked by the task qualification guard.

## Reviewed source validation limits

These source observations constrain later qualification; they do not enable a
field operation or clear the existing DUN.DESIGN and execution holds.

| Fields | Confirmed source observation | Qualification boundary | Source IDs |
|---|---|---|---|
| EnabledFlag and detail rowset | The bound validateDunningPlanEO method returns false when EnabledFlag equals Y and getDunConfDetail().getRowCountInRange() is zero; the EO binds IEX:::DUNNING_DETAILS_REQUIRED | This is the inspected method and in-range rowset behavior, not proof of general FSM invocation, complete detail coverage or all-row atomicity. Establish exact detail scope before any later qualified operation | DUN-SRC-FUP-PLAN |
| StartDate; EndDate; DunningLevel; ProgramUpdateDate; IncludeTrxCopy | Inspected typed setters use setAttributeInternal; create and doDML delegate to their superclass | These method bodies establish no wire encoding, general default, allowed-code list, blank/clear behavior, input immutability or absence of framework validation. Retain each unresolved field contract | DUN-SRC-FUP-PLAN |

## Field Contract Inventory

Positions and names below preserve the XML attribute inventory plus the two explicitly identified CSV relationship columns. These rows do not declare operation support.

The inventory is not a list of 44 independently editable business fields.
Fifteen entries are the five audit/history columns repeated across three
entities. Their import VOs explicitly mark IsUpdateable=false and the mapped
entities identify HistoryColumn ownership. The existing audit-input rejection
rule applies to direct business edits and clears; it does not decide whether
FSM carries, omits, regenerates or preserves those columns during an import.
Two other entries are derived CSV parent links rather than independent business
attributes. Retain the exact selected parent identity; a conflicting parent
request needs clarification and cannot silently reparent a row.

That leaves 27 other transported attributes requiring their own field/operation
analysis. This classification does not qualify any new create/update operation:
all 44 transport dispositions below remain unresolved. Do not count audit-input
exclusion or parent-link derivation as successful transport/preservation tests.

| Entity | Field | Transport type | Create disposition | Update disposition | Role / source boundary | Source IDs |
|---|---|---|---|---|---|---|
| IEX_DUNNING_PLAN | Name | string | unresolved | unresolved | Business identity: exact Dunning configuration Name | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | Description | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | StartDate | date | unresolved | unresolved | Transported date business attribute; not exposed in reviewed create form. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | EndDate | date | unresolved | unresolved | Transported date business attribute; not exposed in reviewed create form. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | EnabledFlag | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | DunningLevel | string | unresolved | unresolved | Dunning scope described by the owning table as Party/Account/BillTo/Delinquency. Descriptive names are not transport codes; do not import code literals from the separate operational IEX_DUNNINGS object. Value/default and operation contracts remain unqualified. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-PLAN-FIELD-MEANINGS; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | CreationDate | dateTime | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | CreatedBy | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | LastUpdateDate | dateTime | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | LastUpdatedBy | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | LastUpdateLogin | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | ProgramUpdateDate | date | unresolved | unresolved | Concurrent-program update history. It is not an effective/start/end date. Unlike the five explicit read-only audit attributes, the reviewed VO/EO does not declare this field read-only/history-managed through those annotations; source meaning alone does not prove immutable input, omission, regeneration or preservation. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-PLAN-FIELD-MEANINGS; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | AgedStagedFlag | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | IncludeCurrent | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | IncludeDisputed | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | IncludeTrxCopy | string | unresolved | unresolved | Invoice-copy inclusion intent. Owning-table meaning and runtime parameter pass-through do not establish a Y/N binding, FSM default/validator or actual invoice attachment. Keep separate from the five fields with reviewed Boolean-like bindings. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-PLAN-FIELD-MEANINGS; DUN-SRC-INVOICE-COPY-CONSUMER; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | IncludeCreditMemo | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | BucketName | string | unresolved | unresolved | Portable reference name/code or sequence; importer resolves internal identifier. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN | SetCode | string | unresolved | unresolved | Portable reference name/code or sequence; importer resolves internal identifier. | DUN-SRC-DUNNINGPLANVO; DUN-SRC-DUNNINGPLANEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | Name | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | Description | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | Language | string | unresolved | unresolved | Translation target language code; exact LanguageCode preflight is owned by reference lookups. Import operations/defaults/clearing remain unqualified. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-TRANSLATION-COLUMNS; DUN-LIVE-LANGUAGE-READ; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | SourceLang | string | unresolved | unresolved | Original-authorship language code, verified independently of Language; do not infer a default or equal-code requirement. Import operations/defaults/clearing remain unqualified. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-TRANSLATION-COLUMNS; DUN-LIVE-LANGUAGE-READ; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | CreatedBy | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | CreationDate | dateTime | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | LastUpdateDate | dateTime | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | LastUpdatedBy | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUNNING_PLAN_TRANSLATION | LastUpdateLogin | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNNINGPLANTRANSLATIONVO; DUN-SRC-DUNNINGPLANTRANSLATIONEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | XdoTemplateId | long | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | StageNumber | int | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | CallbackFlag | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | CallbackDays | int | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | WaitDays | int | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | CreatedBy | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | CreationDate | dateTime | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | LastUpdatedBy | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | LastUpdateDate | dateTime | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | LastUpdateLogin | string | unresolved | unresolved | System-managed history/audit; exclude from normal business design. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | TemplateName | string | unresolved | unresolved | Business input; operation contract unresolved | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | BucketSequenceNum | long | unresolved | unresolved | Portable reference name/code or sequence; importer resolves internal identifier. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | BucketName | string | unresolved | unresolved | Portable reference name/code or sequence; importer resolves internal identifier. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | SetCode | string | unresolved | unresolved | Portable reference name/code or sequence; importer resolves internal identifier. | DUN-SRC-DUNCONFDETAILVO; DUN-SRC-DUNCONFDETAILEO; DUN-SRC-AMIMPL |
| IEX_DUN_CONF_DETAIL | IEX_DUNNING_PLAN.Name | CSV relationship column; string parent Name | unresolved | unresolved | Derived package relationship from exact parent Name; not a separate user-maintained child attribute. | SRC-FSM-PACKAGE; DUN-SRC-SETUPBUSINESSOBJECTSD |
| IEX_DUNNING_PLAN_TRANSLATION | IEX_DUNNING_PLAN.Name | CSV relationship column; string parent Name | unresolved | unresolved | Derived package relationship from exact parent Name; not a separate user-maintained child attribute. | SRC-FSM-PACKAGE; DUN-SRC-SETUPBUSINESSOBJECTSD |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| DUN.INPUT | step | 10 | validate_input | valid->DUN.DEPENDENCIES;invalid->DUN.RETURN_ISSUES | none | stop | Selected Dunning task |

## Evidence

| Source ID | Location / revision | Supported claim |
|---|---|---|
| SRC-FSM-PACKAGE | Exact-task export metadata and template; retained only in the ignored project evidence | Package members, fields, keys, nodes and process evidence. |
| DUN-SRC-AMIMPL | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/dunningService/applicationModule/DunningServiceAMImpl.java | Reviewed 626-line class. Import resolves set and aged bucket/line references, removes unresolved nodes with recoverable row errors, updates primary keys by AltKey and calls shared readXML then root commit. Export emits IEX_DUNNING.xml. |
| DUN-SRC-DUNNINGPLANEO | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanEO.xml | Entity metadata declares Name-only uniqueness, aged-bucket validation and enabled-plan detail validation callback. Annotation precision is not an import contract or a proven byte/character limit. |
| DUN-SRC-DUNCONFDETAILEO | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunConfDetailEO.xml | Entity metadata defines StageNumber/DunningPlanId/AgingBucketLineId AltKey; positive stage; aged line required; staged WaitDays required and nonnegative; TemplateName required; callback Y requires positive CallbackDays. |
| DUN-SRC-DUNNINGPLANTRANSLATIONEO | fusionapps/fin/components/receivables/iex/correspondence/model/src/oracle/apps/financials/collections/correspondence/model/entity/DunningPlanTranslationEO.xml | Translation entity identifies DunningPlanId+Language and history-owned audit metadata; no inferred omission or clearing semantics. |
| DUN-SRC-IMPORT-VO-AUDIT | DunningPlanVO.xml; DunConfDetailVO.xml; DunningPlanTranslationVO.xml in correspondence/dunningService/view, captured label 261119.0600.S | All five transported audit attributes have IsUpdateable=false in all three import VOs. This establishes exclusion from business-requested edits, not create omission, audit regeneration or generic-import carry-through behavior. |
| DUN-SRC-FIELD-ROLE-RECHECK | The same three import VOs and mapped model/entity EOs; exact logical-view paths were unreadable, so central FPHDEV fallback was captured on 23 November 2026. Private receipts: dunning-contract-resolution-20261120/vm-source/field-role-*-receipt.json | Rechecked all 15 audit entries against explicit IsUpdateable=false and mapped HistoryColumn annotations. Confirms source-level input ownership only; no deployed parity, FSM default, preservation or operation outcome is inferred. |
| DUN-SRC-PLAN-FIELD-MEANINGS | fusionapps/fin/components/receivables/iex/correspondence/dbSchema/database/fusionDB/FUSION/iex_dunning_plans_b.table:217-223,487-493,578-584; exact logical-view path unreadable, central FPHDEV fallback captured 23 November 2026 | Owning-column comments establish dunning-scope, concurrent-program history and invoice-copy purpose. Descriptions and storage types do not establish valid wire codes, write/default/omission contracts, length units or deployed parity. |
| DUN-SRC-INVOICE-COPY-CONSUMER | fusionapps/fin/iex/db/plsql/iex_dunning.pkb:1337-1347,1455-1457,1493-1496,1519-1522 in the retained source capture; scoped INCLUDE_TRX_COPY CodeSearch follow-up | Selected plan value is read into l_include_trx_copy and passed as p_include_inv_copies. This bounded consumer trace is not a validation/default contract or proof of output attachments; no procedure or correspondence was executed. |
| DUN-SRC-TRANSLATION-COLUMNS | IEX_DUNNING_PLANS_TL table definition, central FPHDEV fallback; full source location and boundary owned by ora_reference_lookups.md | LANGUAGE identifies the translation target's code; SOURCE_LANG identifies original authorship. No automatic equality/defaulting or imported-write behavior is inferred. |
| DUN-LIVE-LANGUAGE-READ | Project evidence dunning-readonly-followup-20261123/language-verification.json | Native language-LOV read corroborates the existing code references and installed/active state. It does not qualify create/update, omission, clearing or preservation. |
| DUN-SRC-TEMPLATE-ID-TRACE | VM ade codesearch FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; logical sndeshpa_view_auditagent_attr reads of correspondence/model/entity/DunConfDetailEOImpl.java:158-168,314-316; correspondence/uiModel/view/DunConfDetailVO.xml:86; correspondence/dunningService/view/DunConfDetailVO.xml:103-108; correspondence/model/entity/DunConfDetailEO.xml:78-85,334-344 | Numeric and string setters are independent. UI not-null, import/entity attribute annotations and retained design-time check description differ; no implicit ID mapping, omission/default contract or live success is inferred. Fresh import/entity files match the captured 261119.0600.S bytes. |
| DUN-SRC-CREATE-PAGE | fusionapps/fin/components/receivables/iex/correspondence/ui/public_html/oracle/apps/financials/collections/correspondence/ui/page/CorrespondenceConfigCreate.jsff (logical view read; 261119.0600.S) | Type, Name and Set UI inputs; aged AgingBucketLineId required; staged StageNumber/WaitDays required; Letter Name required. UI state does not prove all import constraints. |
| DUN-CONTRACT-INTENT | Confirmed task input requirements | Omitted detail/translation rows must be preserved; explicit blanks request clear, subject to validation. This defines requested behavior, not an observed or qualified FSM transport outcome. |

Source code evidence is scoped to FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, label 261119.0600.S where stated. Deployed-source and target-release parity remain unverified. A source link is a navigation pointer, not proof of a fresh search.
