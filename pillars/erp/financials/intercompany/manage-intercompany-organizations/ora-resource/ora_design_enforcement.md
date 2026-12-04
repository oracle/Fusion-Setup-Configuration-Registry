# Manage Intercompany Organizations Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate input | Check names, lengths, legal entity, enabled code, optional invoice units, and effective dates |
| 2 | Resolve defaults | Use exported FSM metadata first and record field-level source evidence |
| 3 | Check existence | Compare organization by ID, exact name and short code. If it is a new organization and no association row was requested, skip association existence and identifier checks. If an association was requested, compare it by ID and organization/value/start date |
| 4 | Check readiness | Require exact CSV and XML members, all columns, applicable input and defaulted values, unresolved-value classification and approval state; exclude the new organization's system-generated INTERCO_ORG_ID from pre-insertion value requirements and do not require INTERCO_ORG_BSV_ID for an organization-only create |
| 5 | Route execution | Use shared.setup-export.fsm-csv-export and core.data-loader through declared workflows; exact mutating import needs explicit approval |

## Design Rules

The 2026-10-22 developer decision assigns remaining primary eligibility, tax-registration ownership and existing-record operation validation to Data Loader/Fusion import. No separate preflight service or receipt is required. These checks remain pending native validation and must be disclosed before approval; failed retained preflight checks still block.

Secondary/third balancing segment validation is delegated to Data Loader/Fusion. Association metadata prevalidation covers the primary balancing value and its ledger/chart/value-set relationship only.

Contact validation is delegated to Data Loader/Fusion import. Do not add contact-specific prevalidation, lookup dependencies or missing-contact-service blockers. Retain normal template and approval checks and native Fusion validation; do not claim that FSCR has verified contact eligibility.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Applicable native import checks | Error |  | The task handoff omits pending-import notices, represents deferred checks as independently passed, modifies the Core approval preview or proposes bypassing native entity validation | Disclose applicable notices in the task response before the unchanged Core preview, record the same warning issues from ora_error_handling.md and obtain normal Core approval for the captured load | Yes |
| End-user task responses | Error |  | Internal placeholders, resolver names or raw registry diagnostics are shown instead of a business explanation; an unresolved technical route is represented as missing user input or falsely reported as ready | Keep technical markers in developer diagnostics. Explain the affected validation and next owner in plain language using ora_error_handling.md; preserve the blocked status and do not ask users to author reports or routes | Yes |
| Legal reporting name or establishment ID supplied | Error | validate_intercompany_legal_reporting_unit | Supplied reporting identity is not uniquely verified under the organization's LE, name/ID conflict, or lookup evidence is incomplete | Validate against the LE-scoped collection or known-ID item. Source verifies LegalReportingUnitId as EstablishmentId; preserve template-specific serialization | Yes, before preview |
| Organization create | Error | resolve_existing_intercompany_organization | Exact ID, name, or short code collision; match not reconciled | Report identical object or show differences and request update/new choice | Yes, before package |
| Payables or Receivables BU is supplied | Error | resolve_intercompany_business_units | The supplied role lacks a unique verified active BU linked to the organization's resolved legal entity, or name text remains in its prepared ID field | Complete the declared BU resolver and apply its mapped ID to the correct role before preview; correct mismatched or ambiguous BU selections | Yes, before preview |
| Organization create and user-facing task responses | Error |  | A missing new-organization INTERCO_ORG_ID is treated as a blocker, requested from the user, or displayed as a pending import resolution | Handle sequence generation internally. Omit this technical field from intake prompts, missing-field lists, readiness summaries, approval explanations and completion messages; do not tell the user it must be provided or will be resolved during import | Yes |
| New organization without an association row | Error | resolve_existing_intercompany_organization | Organization absence is not confirmed, or an association row or INTERCO_ORG_BSV_ID is being required solely because the organization is new | Confirm organization absence, then prepare only the organization record; preserve required template members without inventing an association row or ID | Yes |
| Multitier numbering | Error | resolve_task_export_defaults | Short code absent, longer than four characters, or duplicate | Supply unique supported short code | Yes |
| Association create | Error | resolve_existing_intercompany_bsv | Existing association by ID or composite key; effective intervals overlap | Reconcile or end-date existing association with approved workflow | Yes, before package |
| Association-only import for an existing organization | Error | resolve_existing_intercompany_organization | The source lacks a verified unchanged existing-parent context row, contains only parent headers, links a child to a different parent, or changes the parent's business values without a separate approved update | Enforce Association-Only Parent Context before preview; retain the native parent context while creating no unintended organization. A parent already existing in Fusion does not replace its required context row in the submitted package | Prepare a corrected native source before capture; never repair an approved or captured source in place |
| Association create | Error | resolve_association_metadata | LE-derived ledger, chart, primary value set and primary balancing value do not form one supported relationship, or supplied ledger input conflicts with that derivation | Resolve from the organization LE and correct conflicting input; do not require a ledger input when derivable. Assignment policy is owned by resolve_association_metadata and checked during native import; secondary/third validation remains delegated | Yes |
| Any import candidate | Error | resolve_task_export_defaults | Member list, metadata XML, column list, technical codes, applicable existing-reference identifiers, or default source are unresolved; absence of a new organization's generated INTERCO_ORG_ID is excluded | Acquire and validate task export or supported read-only metadata; association identifiers apply only to requested association rows | Yes |
| Any import candidate | Error | resolve_task_export_defaults | UI label is placed in an internal-code field without export evidence | Use the proven internal code | Yes |
| Conversion type supplied | Error | resolve_intercompany_conversion_type | Display/code mapping is unresolved, conflicting or uses the excluded User conversion type | Resolve one eligible ConversionType. Check UI feature visibility only for an explicitly requested UI capability; it is not a demonstrated FSM import gate | Yes, before preview |
| Legal entity changed | Error |  | A prior reporting/registration selection or dependent lookup receipt is reused after the legal entity changes | Clear the four reporting fields reset by the UI and rerun applicable BU, reporting, ledger and association resolution against the new legal entity | Yes, before preview |

## Import Readiness Record

| Required Record Field | Gate |
|---|---|
| Target environment, release, task code and export fingerprint | Must match candidate package |
| Every required CSV and metadata XML member, and every required column | Must be enumerated from same-task export; TBD until export exists |
| Every applicable input, existing-reference and defaulted technical value with source evidence | Must be resolved before ZIP generation; optional contact fields and secondary/third balancing fields are passed through the supported template for native import validation without an FSCR eligibility receipt; do not require secondary/third value-set IDs to be resolved by FSCR. The new organization's system-generated INTERCO_ORG_ID is not a required pre-insertion value and must not appear as unresolved; remaining primary eligibility, registration ownership and operation eligibility need no separate FSCR receipt; no INTERCO_ORG_BSV_ID value for an organization-only request |
| Unresolved business decisions and technical lookup gaps | Gaps in retained preflight/source/template requirements block preparation; explicitly delegated native contracts are pending import checks, not readiness gaps |
| Existence result and field-level differences | Must show confirmed absence or identical-object skip |
| Live import approval | Must bind exact environment, operation and immutable artifact; never infer approval from a plan |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| validate_intercompany_legal_reporting_unit | After LE resolution whenever a reporting name or establishment ID is supplied | Exact reporting-unit/establishment identity and LE linkage receipt | ora_reference_lookups.md |
| resolve_existing_intercompany_organization | Before organization create | Exact existing definition or confirmed absence | ora_reference_lookups.md |
| resolve_intercompany_business_units | After legal entity resolution whenever either BU role is supplied | Verified BU ID mapped to the supplied role and legal-entity linkage evidence | ora_reference_lookups.md |
| resolve_existing_intercompany_bsv | Before association create | Existing association or confirmed absence | ora_reference_lookups.md |
| resolve_association_metadata | Association requested | Primary ledger derived from resolved LE, consistent chart, primary value set and primary value | ora_reference_lookups.md |
| resolve_task_export_defaults | Before package generation | CSV and XML shape, codes, defaults and identifiers | ora_reference_lookups.md |
| resolve_intercompany_conversion_type | Supplied conversion type | Eligible display-name/internal-code mapping | ora_reference_lookups.md |

## Association-Only Parent Context

This policy is owned by ICORG_ENFORCE. Reviewed task evidence FSCR-TEST-D01 and FMT-07 records that header-only parent data caused the native importer to skip association rows; corrected packages retained unchanged existing-parent context and the reported readback confirmed the associations without new parents. This rule adds no new transport or serialization implementation.

| Situation | What Happens |
|---|---|
| An association is requested for an existing organization | Use resolve_existing_intercompany_organization and resolve_task_export_defaults evidence to prepare the native context required by the selected same-task, same-target package. Preserve the existing parent's business values and the verified template-defined child-to-parent mapping. Do not invent a new identifier, regenerate a parent from a partial display record, or treat the context row as a new-organization create |
| Parent file is missing, empty or header-only | Block association-only preparation and preview. The existence of the organization in Fusion, a valid ZIP marker, a complete header list or a successful generic source classification does not supply the missing parent data row |
| A child has no exact matching parent context or resolves ambiguously | Block the affected source. Use only the actual package's supported relationship fields; do not infer a universal CSV key from database columns or silently attach the child to another organization |
| Parent business values differ from the verified existing row | Block association-only approval. Restore the verified unchanged context or obtain an explicit separate parent-update decision and revalidate the resulting scope; do not overwrite business values merely to enable an association import |
| Several associations reference one verified existing parent | Retain the required native parent context once for that distinct parent using the supported package contract; preserve each intended child relationship. Do not create duplicate parent records or require a new parent for every child |
| Source corrections are required | Prepare a separate corrected native source before Data Loader captures it. Preserve the original, cancel an already captured session if necessary, and obtain fresh normal validation, preview and approval; no additional approval mechanism or automatic retry is introduced |
| Import returns an aggregate success or loaded-object count | Follow the native-result diagnostics in ora_error_handling.md. A parent/object count does not establish association application; missing-parent skips and unavailable association evidence cannot be reported as verified association success |

### Parent-Context Golden Scenarios

These are controlled preparation and gate scenarios. They do not authorize or claim new native imports.

| Scenario | Controlled Source | Expected Outcome |
|---|---|---|
| PC01 missing context | Existing-parent evidence and a child row are supplied, but the native parent member is missing or has headers only | ICORG_ENFORCE is blocked; no approval or submission |
| PC02 mismatched relationship | A child refers to a different parent than the retained native context, or the relationship mapping is unresolved | ICORG_ENFORCE is blocked; no guessed relationship repair |
| PC03 changed parent | The retained parent business values differ from the verified original while the request is association-only | ICORG_ENFORCE is blocked; no silent parent update |
| PC04 unchanged context | Supported native source retains the verified existing-parent row unchanged and each intended child uses its supported relationship mapping | This parent-context check passes; all other task checks and the normal Data Loader preview/approval still apply; no new parent create is claimed |
| PC05 several children | Two intended children link through supported metadata to the same single unchanged parent context row | This parent-context check passes without duplicating the parent; other association and approval checks remain mandatory |
| PC06 misleading aggregate result | A controlled native result reports zero processed associations and a missing-parent warning while the outer status says success | Report skipped or unverified association outcome through the owning diagnostics; never infer association success from the aggregate status |

## Source Mapping

| Rule Family | Source |
|---|---|
| Task scenarios and reviewed execution evidence | FSCR - Manage Intercompany Organizations Testing; reviewed version 15, updated 2026-10-23. The page records 64 PASS, 0 FAIL, 0 BLOCKED and 0 PENDING, retaining 30 attachment references. The 23 assisted/controlled cases remain explicitly synthetic; these totals do not mean all 64 cases ran native imports. OPT-06 passed the user-authorized existing-data variant with native completion, ProcessLog and readback evidence; the original QA-specific fixture variant remains unexecuted historical scope. Separate actual LE-first lookup proof records five successful declared GETs without a supplied ledger seed, not an additional functional case. Consult the current page and its evidence references; this link does not authorize execution or establish native ledger confirmation or primary-value assignment for a later association import |
| Primary-only association metadata prevalidation; secondary/third validation and value-set mapping delegated to Data Loader/Fusion | Developer decision on 2026-10-22; preserve supplied template-supported values without separate FSCR secondary/third validation or readiness receipts |
| Contact validation delegated to Data Loader/Fusion; no FSCR contact-ID/name prevalidation, eligible LOV lookup, report prerequisite or contact readiness blocker | Developer decision on 2026-10-22 supersedes the earlier contact prevalidation policy; native binding/entity behavior is retained in ora_reference_lookups.md |
| Internal unresolved markers are not end-user messages; retain the block and explain the affected validation and responsible next action | Developer instruction on 2026-10-22; business-message mapping in ora_error_handling.md |
| Organization identity, legal entity, enabled flag, optional BU, short code and uniqueness | https://docs.oracle.com/en/cloud/saas/financials/26b/faigl/manage-intercompany-organizations.html ; https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/funintercoorganizations-25471.html |
| Association keys, required fields and length | https://docs.oracle.com/en/cloud/saas/financials/25d/oedmf/funintercoorgbsvs-10823.html |
| Multitier primary value and nonoverlap | https://docs.oracle.com/en/cloud/saas/financials/25d/faigl/associating-intercompany-organization-with-one-or-more-balancing-segment-values.html |
| CSV support and task identity | knowledge/setup-task-catalog/effective/setupTasksAll.json; actual CSV/XML members require same-environment export |
| ENABLED_FLAG default Y when omitted | User instruction on 2026-10-05; confirm physical import acceptance with same-task export or supported metadata |
| Association row and INTERCO_ORG_BSV_ID optional for organization-only create | User instruction on 2026-10-05; association primary-key meaning from Oracle FUN_INTERCO_ORG_BSVS 25d |
| Organization ID generated internally during insertion; no user prompt, readiness blocker or user-facing import-resolution message | Developer instruction on 2026-10-13 |
| Supplied BU name resolves within the organization legal entity and maps to the supplied Payables/Receivables role | Developer instruction on 2026-10-14; Oracle finBusinessUnitsLOV contract in ora_reference_lookups.md |
| Import safety and approval | FSCR shared setup-export, core.data-loader and repository AGENTS.md |
| Association field shape, table-specific DFF limits and numeric scale, agent audit fields, initial version and exact unique keys | User-provided .table source URLs, verified in the selected ADE view on 2026-10-20; source links and SHA-256 fingerprints in ora_input_validation.md. ICORG_VALIDATE owns these checks; schema declarations do not establish deployed constraints, CSV columns or additional live routes |
| UI LOV eligibility, source short-code regex, transaction/edit restrictions, feature gates and UI/FSM association differences | Source Code Review Evidence and Source-Resolved UI LOVs in ora_reference_lookups.md; reviewed in the selected ADE view on 2026-10-20. The three unsupported native-validation contracts are delegated to import; retained supported lookups block on failed or ambiguous results |
| FSM BU identity validation and existing-BU update restrictions; no extra UI role-function gate | FSM BU Import Validation Path in ora_reference_lookups.md; importer, service VO, BU PVO/PEO and entity/association trace on central source label 261020.1800.S on 2026-10-21. Preserve the task's active-BU and direct legal-entity linkage policy; editable UI filters are separate source context |
| Remaining association, reporting-registration and operation contracts | Remaining FSM Contract Trace in ora_reference_lookups.md; refreshed-view review on 2026-10-21 confirms the inspected source against label 261020.1800.S. The three unsupported preflight contracts were delegated to Data Loader/Fusion on 2026-10-22. Native behavior remains source context with pending validation disclosed before approval; no new read adapter is implied |

## Native Entity and UI Restrictions (Source Reference)

These inspected restrictions remain Fusion behavior. They are not separate FSCR pre-import lookup requirements. Data Loader uses the supported native import route; this policy does not authorize a UI or SQL execution route.

| Native Operation | Source Restriction and Handling |
|---|---|
| Registration selection supplied, or retained while its LE/reporting unit changes | Establishment identity is verified but its party/profile/registration ownership and eligible registration row remain unresolved Verify the same-row registration and tax discriminators. Do not equate EstablishmentId with PartyId or RegistrationId, or require a new registration for reporting-only FSM input |
| Multitier UI capability requested | ORA_MULTITIER_INTERCOMPANY_OPERATIONS state is unknown or disabled for a request relying on the UI association/short-code capability Verify feature applicability for the selected route; UI feature visibility does not prove FSM import behavior |
| Organization-specific conversion capability requested through UI | ORA_ORG_SPECIFIC_CURRENCY_CONVERSION_RATE_TYPE_MULTITIER_INTERCOMPANY state is unknown or disabled for the selected UI capability Verify target feature state for that UI capability. The inspected importer/entity path does not gate a conversion-type value on this visibility check |
| Change an existing nonnull Payables or Receivables BU | Organization HasTransaction is Y and the changed role already has a nonnull BU Preserve the existing BU; source EO makes that field nonupdateable. A previously null role is not covered by this specific restriction, but must pass all other checks |
| Disable an enabled organization | CanBeDisabled is N because open transactions or, with multitier enabled, open intercompany agreements exist Preserve the EO's Y-to-N validation on all applicable routes; do not generalize it to every edit |
| Change reporting-unit selection through UI | Reporting-unit change has open transactions under the UI-row restriction Respect the UI-row restriction for that route; do not claim the same usage check is part of the FSM entity path. FSM registration changes still require applicable ownership validation |
| Delete existing organization | Transactions exist as initiator or receiver, or any intercompany agreement exists with multitier enabled Block deletion. UI disables delete and the EO suppresses DML_DELETE when HasTransaction is Y; a call returning without an exception does not prove deletion |
| Update existing balancing association | START_DATE is changed, or a balancing value is changed while the shared organization-level OpenTransactionsForOrgVC returns a row or END_DATE is nonnull Use IntercoOrgId for the shared open-transaction check; do not restrict it to this association's ledger, values or dates, or substitute CanBeDisabled. Preserve the immutable start date; this method has no FSM exclusion. UI END_DATE read-only behavior is separate |
| Derive operation flags from standalone SQL | SQL omits backing VO joins/criteria or the multitier-dependent agreement checks, or required target feature state is unknown Preserve Operation Context Query Trace in ora_reference_lookups.md; consume actual entity-computed flags or complete and verify the source-equivalent query contract |
| Supplied operation flags used as eligibility evidence | HasTransaction or CanBeDisabled is accepted from import input or an unrelated/stale receipt instead of authoritative target computation Retrieve flags for the selected organization and baseline. Keep the separate open-transaction result for association edits; computed flags do not authorize their own bypass |
| New association through UI entity path | More than one new/initialized association for the same organization in one save, duplicate changed primary/secondary/third combination or unsupported start-date order Save one association per organization at a time; preserve the EO's combination, history and maximum-accounting-date checks. Do not add a blanket future-date rule: the system-date rejection in startDtValidation is commented out |
| Association rollover or removal through UI entity path | Preview omits generated changes to other association rows or assumes UI rollover also runs in FSM Preview the UI insertion's end-dating of prior open association to new START_DATE minus one day and deletion's possible reopening side effect. create/doDML explicitly skip this custom block for IntercompanyOrganizationServiceAM; verify FSM behavior separately |
| Delete existing balancing association through UI | Parent HasTransaction is Y and the selected association is end-dated, or an open-ended association has transactions in its effective interval Source isBsvDeleteButtonEnabled allows new/initialized rows or parent HasTransaction N; for a persisted open-ended row under a used parent it checks both batch GL_DATE and source-document SOURCE_DOCUMENT_DATE from START_DATE through 4712-12-31. Require complete usage evidence; a caught lookup exception must not be treated as permission |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICORG_ENFORCE | step | 5 | design_enforcement | passed->ICORG_GATE;blocked->ICORG_STOP | ICORG_DEFAULT | stop | Always; association-only sources must retain verified unchanged existing-parent context and matching child relationships before preview |
