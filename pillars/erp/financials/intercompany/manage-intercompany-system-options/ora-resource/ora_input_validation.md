# Intercompany System Options Input Validation

Source: supplied Manage_Intercompany_System_Options.md, Mandatory Intercompany System Options Validations and First-Go Import Quality Gate. These tables validate input/output shape. Business policy belongs to ora_design_enforcement.md; lookup mechanics belong to ora_reference_lookups.md.

## Required Groups

FSCR derives the target pod from the properties file selected by its existing core/shared clients, defaulting to `core/auth/fusionEnv.properties`. The enclosing task manifest supplies task identity. No separate user-supplied pod or task-specific identity resolver is required; existing client target checks and workflow approval gates still apply.

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Business options | Requested numbering classification, conversion rate type and receiver rejection; required Receivables summarization; optional currency, amount, calendar and default transaction type; hidden transfer controls are not business input | Do not invent a missing business choice; follow supported native input requirements and Data Loader validation | Use native task representations from the supported FSM artifact/metadata. Keep requested edits explicit and native supplied values intact; do not retrieve current configuration or infer defaults for omitted input | Update of the existing configuration; creation/deletion is outside the inspected application contract |  |
| Export contract | Complete same-task export package and metadata evidence | Stop artifact generation | Delegate standard export to shared.setup-export.task-level-export using the task identity declared in SKILL.md. Use the returned FSM package and metadata; do not require the user to supply a field inventory. | An exported package is needed for downstream preparation or import; not an additional prerequisite for invoking standard export | resolve_system_option_export_contract |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Input names, types and enums | Consume the standard FSM task artifact using its registered metadata. Data Loader preserves native archives; the registered Fusion intercompany migrator and application validators own field loading, code acceptance and target-local reference resolution. Task Hook retains explicit task business rules on captured values without rebuilding FSM header mappings. Preserve native exported representations; do not substitute UI labels, raw IDs or guessed headers. If a requested edit cannot be expressed through actual supported metadata, return an unsupported input/mapping issue rather than inventing a value or trial-importing for discovery. Native import validation is not a claim of completed execution. | Every provided option | resolve_system_option_export_contract |
| Numbering classification | Business meanings are System generated and Manual; inspected application codes are SYS and MAN. For a native FSM artifact, preserve its actual representation and rely on native lookup validation. Do not independently discover a new codebook or assume arbitrary display labels are accepted | Numbering is supplied |  |
| Minimum amount | Require a numeric supplied value; supplied ADF evidence normalizes explicit blank to zero and rejects negatives/invalid currency precision. Omission is distinct from blank. Keep native artifact input intact and let the supported native update contract handle omission; do not fill an omitted value from a separate FSCR baseline | Threshold is supplied | resolve_system_option_export_contract |
| Source-version compatibility | Require target-bound task metadata to agree with the supplied XDF revision for every mapped field; stop on schema/export discrepancies instead of treating this development-series source as the target schema | Any XDF-derived check is used | resolve_system_option_export_contract |
| Declared string lengths | Enforce the mapped database column's declared VARCHAR2 length from Schema Meaning below; reject overflow rather than truncate; confirm byte/character semantics from target metadata before boundary acceptance | A string field is exposed by the actual task contract | resolve_system_option_export_contract |
| Integer precision and scale | SYSTEM_OPTION_ID and DEFAULT_AR_TRX_TYPE_ID, DEFAULT_MEMO_LINE_ID, DEFAULT_TRX_TYPE_ID are NUMBER(18,0); OBJECT_VERSION_NUMBER is NUMBER(9,0). Reject fractional values and precision overflow rather than relying on coercion | A verified exported field maps to one of these numeric columns | resolve_system_option_export_contract |
| Threshold numeric contract | MIN_TRX_AMT has no declared precision, scale, range check or default in this XDF. The supplied ADF validators independently require amount >= 0 and currency-compatible precision; do not attribute those rules to XDF or invent a universal two-decimal scale | Minimum amount is supplied | resolve_system_option_export_contract |
| Mandatory option and flag nullability | The database requires EXCHG_RATE_TYPE, NUMBERING_TYPE, ALLOW_REJECT_FLAG, GL_BATCH_FLAG and APAR_BATCH_FLAG, with no declared defaults. Ensure the actual import contract supplies, preserves or service-fills them; do not equate NOT_NULL with a mandatory user-entered CSV column | An update touches these mapped fields; no initialization artifact is authorized by the inspected ADF contract | resolve_system_option_export_contract |
| Flag shape and enumeration | The application model validates AllowRejectFlag and AparBatchFlag through FUN_YES_NO and NumberingType through FUN_NUMBERING_TYPES. Preserve actual native artifact representations; database column length alone is not a CSV serialization rule. Do not expose GlBatchFlag as an invented business choice or infer missing flag defaults | A business option maps to one of these fields |  |
| Nullable fields and flexfields | Preserve verified null/omission semantics for optional fields. ATTRIBUTE1 through ATTRIBUTE15 have length 150 and ATTRIBUTE_CATEGORY length 30; include only task-exposed fields with valid flexfield context metadata | Optional or DFF input is in the approved task scope | resolve_system_option_export_contract |
| Identity-domain distinction | DEFAULT_TRX_TYPE_ID, DEFAULT_AR_TRX_TYPE_ID and DEFAULT_MEMO_LINE_ID are distinct numeric columns; do not substitute one for another or infer a declared foreign key from their names | A default reference is exposed by task metadata | resolve_system_option_export_contract |
| Schema fields versus accepted input | The presence of 42 table columns does not make 42 writable CSV fields. Reject unmapped columns and customer overrides of internal seed or audit/agent attribution fields unless the exact supported task contract explicitly permits them | Proposed input includes a table column or technical field | resolve_system_option_export_contract |
| Calendar selector shape | Accept CalendarId as an integer identifier with documented precision hint 18, or an exact PeriodSetName/UserPeriodSetName of at most 15 characters. Reject empty selectors when calendar validation applies; an omitted optional calendar is not an instruction to clear the current calendar | A calendar is supplied or explicitly validated | resolve_intercompany_calendar |
| Calendar selector consistency | If multiple selector fields are supplied, require all to describe the same matched record. Do not interchange CalendarId, PeriodSetId and PeriodTypeId, and do not use Description as an identity | Multiple calendar selectors are supplied | resolve_intercompany_calendar |
| Calendar period type assertion | Treat user-supplied period type as an assertion against the returned PeriodType, not an override. Require exact agreement; the returned string has maximum length 15 | A period type is supplied alongside a calendar | resolve_intercompany_calendar |
| Currency selector shape | Accept a nonempty typed CurrencyCode or exact CurrencyName; CurrencyCode has maximum length 15. Do not conflate a display name with the stored code | A currency is supplied or validated | resolve_intercompany_currency |
| Default transaction type selector shape | Accept a typed TrxTypeId integer with precision hint 18, TrxTypeCode up to 15 or exact TrxTypeName up to 25; preserve integer precision and require supplied selectors to agree | A default transaction type is supplied or validated | resolve_default_transaction_type |
| Conversion rate selector shape | Accept an explicit ConversionTypeId or UserConversionType string of at most 30 characters; reject empty selectors when required. Do not require a numeric identifier or accept Description as identity | Conversion Rate Type is supplied or validated | resolve_conversion_rate_type |
| Conversion rate selector consistency | Require supplied ID and display name to agree when both are present. Do not infer clearing, fetch current values or insert a default for an omitted native update field | Multiple rate selectors are supplied | resolve_conversion_rate_type |
| Package structure | Obtain the native FSM package through shared.setup-export.task-level-export; do not require a user-authored member inventory or reconstruct the package. Use shared/core artifact checks and Data Loader source validation, followed by Task Hook for task-specific checks. Before import handoff, verify through the supported task/package contract that the selected task data is present and complete; a generic FSM archive marker alone is insufficient. The inspected internal migrator skips its import body when the expected XML element is absent. Do not infer that FUN_SYSTEM_OPTIONS.xml must be an outer CSV ZIP member. Unsupported completeness evidence blocks import preparation, not invocation of standard export. | Before package generation | resolve_system_option_export_contract |
| Readiness record shape | Before import handoff, require applicable shared artifact/source-validation results, Task Hook task-specific results, evidence for transformed/defaulted values, task-specific data completeness and the selected executor’s preview/approval state. Reuse existing workflow outputs; do not require the user to recreate a generic header/member inventory. Missing required evidence blocks handoff. | Before handoff | resolve_system_option_export_contract |
| Minimum currency precision evidence | Require resolved_currency.Precision from the same matched preferredCurrenciesLOV row when amount precision is validated; require a nonnegative integer, reject missing/null values, do not substitute ExtendedPrecision or assume two decimals. Native entity float-string boundary behavior still requires QA | Minimum amount precision is validated | resolve_intercompany_currency |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| A reference identity is supplied | Input presence does not prove reference readiness | Pass validated reference inputs to ora_dependency_readiness.md |  |

Calendar validation source: Oracle 26D Accounting Calendars LOV, collection GET and item GET. These read-only documentation contracts supply calendar identity and period-type evidence; they do not prove the FSM serialization mapping or calendar-change period status.

## Schema Meaning

Schema source: Developer-supplied XDF table definition, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, header revision /st_fusionapps_pt-v2mibfphdev/7 dated 2026-09-17 12:12:44. This is schema evidence for that source revision, not proof of the target environment release, live row values or FSM import shape.

Use the following 42-column facts only after the actual export proves a field-to-column mapping. Database nullability is not CSV requiredness; database defaults are not instructions to serialize those values. Who and internal seed fields remain service-managed under the supported task contract. A missing DEFAULT element means no default is declared in this file, not that another application layer cannot supply one.

| Database Column | Declared Type | Database Nullability | Declared Database Default | Source Line |
|---|---|---|---|---|
| SYSTEM_OPTION_ID | NUMBER(18,0) | NOT NULL | None declared | 47 |
| DEFAULT_CURRENCY | VARCHAR2(15) | Nullable | None declared | 89 |
| MIN_TRX_AMT | NUMBER | Nullable | None declared | 129 |
| MIN_TRX_AMT_CURRENCY | VARCHAR2(15) | Nullable | None declared | 168 |
| EXCHG_RATE_TYPE | VARCHAR2(30) | NOT NULL | None declared | 208 |
| NUMBERING_TYPE | VARCHAR2(30) | NOT NULL | None declared | 249 |
| ALLOW_REJECT_FLAG | VARCHAR2(1) | NOT NULL | None declared | 290 |
| GL_BATCH_FLAG | VARCHAR2(1) | NOT NULL | None declared | 331 |
| APAR_BATCH_FLAG | VARCHAR2(1) | NOT NULL | None declared | 372 |
| ATTRIBUTE1 | VARCHAR2(150) | Nullable | None declared | 413 |
| ATTRIBUTE2 | VARCHAR2(150) | Nullable | None declared | 453 |
| ATTRIBUTE3 | VARCHAR2(150) | Nullable | None declared | 493 |
| ATTRIBUTE4 | VARCHAR2(150) | Nullable | None declared | 533 |
| ATTRIBUTE5 | VARCHAR2(150) | Nullable | None declared | 573 |
| ATTRIBUTE6 | VARCHAR2(150) | Nullable | None declared | 613 |
| ATTRIBUTE7 | VARCHAR2(150) | Nullable | None declared | 653 |
| ATTRIBUTE8 | VARCHAR2(150) | Nullable | None declared | 693 |
| ATTRIBUTE9 | VARCHAR2(150) | Nullable | None declared | 733 |
| ATTRIBUTE10 | VARCHAR2(150) | Nullable | None declared | 773 |
| ATTRIBUTE11 | VARCHAR2(150) | Nullable | None declared | 813 |
| ATTRIBUTE12 | VARCHAR2(150) | Nullable | None declared | 853 |
| ATTRIBUTE13 | VARCHAR2(150) | Nullable | None declared | 893 |
| ATTRIBUTE14 | VARCHAR2(150) | Nullable | None declared | 933 |
| ATTRIBUTE15 | VARCHAR2(150) | Nullable | None declared | 973 |
| ATTRIBUTE_CATEGORY | VARCHAR2(30) | Nullable | None declared | 1013 |
| CREATED_BY | VARCHAR2(64) | NOT NULL | None declared | 1053 |
| CREATION_DATE | TIMESTAMP(6) | NOT NULL | None declared | 1094 |
| LAST_UPDATED_BY | VARCHAR2(64) | NOT NULL | None declared | 1135 |
| LAST_UPDATE_DATE | TIMESTAMP(6) | NOT NULL | None declared | 1176 |
| LAST_UPDATE_LOGIN | VARCHAR2(32) | Nullable | None declared | 1217 |
| AGENT_TEAM_CODE | VARCHAR2(255) | Nullable | None declared | 1257 |
| AGENT_TEAM_VERSION | VARCHAR2(255) | Nullable | None declared | 1277 |
| INTECO_CALENDAR | VARCHAR2(15) | Nullable | None declared | 1297 |
| INTECO_PERIOD_TYPE | VARCHAR2(15) | Nullable | None declared | 1337 |
| DEFAULT_AR_TRX_TYPE_ID | NUMBER(18,0) | Nullable | None declared | 1377 |
| DEFAULT_MEMO_LINE_ID | NUMBER(18,0) | Nullable | None declared | 1418 |
| OBJECT_VERSION_NUMBER | NUMBER(9,0) | NOT NULL | 1 | 1459 |
| SUBLEDGER_INTERCO_CURRENCY | VARCHAR2(15) | Nullable | None declared | 1506 |
| DEFAULT_TRX_TYPE_ID | NUMBER(18,0) | Nullable | None declared | 1546 |
| SEED_DATA_SOURCE | VARCHAR2(512) | Nullable | Seed-file context expression; server-managed, see source | 1587 |
| ORA_SEED_SET1 | VARCHAR2(1) | NOT NULL | 'Y'; defaultOnNull=Y | 1608 |
| ORA_SEED_SET2 | VARCHAR2(1) | NOT NULL | 'Y'; defaultOnNull=Y | 1634 |

XDF does not specify byte/character length semantics in these column definitions. No foreign-key or check-constraint list is declared. The disabled logical primary-key declaration and edition-aware unique indexes are described by design enforcement; do not infer singleton enforcement from them. The older public EDM remains contextual documentation, while this supplied XDF is the source for the schema facts above.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICSO.VALIDATE_INPUT | step | 1 | validate_input | valid->ICSO.RESOLVE_REFERENCES;invalid->ICSO.ERROR | none | stop | Validate request and evidence contract; unresolved canonical authority fields stop the task |

## Supplied ADF Evidence

Developer-supplied ADF implementation analysis (2026-10-20), inspected series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; runtime behavior was not exercised. SystemOptionEOImpl.java (identity/create/delete: 350; amount/currency/precision: 72; warnings: 213; synchronization: 257; reset: 319), SystemOptionEO.xml (validators: 947), SystemOptionVO.xml (LOV mappings: 59), PeriodStatusVVO.xml (open-period criterion: 143), and FunSystemOptionBean.java (save handlers: 108).

This source establishes inspected application behavior only. It does not establish an FSM field/header, target runtime identity, accepted import code, live read contract or local data authority. Keep unresolved execution contracts blocking.

## Contract Completion Requirements

Use the normal compiled task plan with the existing Data Loader preview/approval workflow. Native field/reference resolution, code acceptance, calendar eligibility and update/existence/conflict handling are delegated to Data Loader/Fusion. This task performs no independent baseline read, before/after comparison or no-change shortcut, and makes no guarantee that Data Loader compares current settings or preserves omitted values through a separate read. Keep supplied native data intact and report actual native results. Structural readiness is separate from behavioral evidence and merge authorization.
