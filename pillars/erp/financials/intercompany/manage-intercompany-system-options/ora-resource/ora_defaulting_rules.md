# Intercompany System Options Defaulting Rules

Source: supplied Manage_Intercompany_System_Options.md, Default Derivation Guidance and First-Go Import Quality Gate. Derive technical values before generating a package; a failed import is not a discovery mechanism.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Technical values and required import fields | Do not generate extra technical defaults or fetch current settings for a native FSM package. Preserve supplied native representations; Fusion owns target-local resolution and application-managed fields. Keep explicit values, blanks and omissions distinct. Do not infer Reset or fill omitted options; reject unsupported requested edit representations rather than inventing serialization | Before package generation | No; reject unsupported user mappings | resolve_system_option_export_contract |
| Numbering, rejection, transfer and summarization representations | Preserve the supplied native FSM representation. Fusion application lookup validation owns accepted-code enforcement; no separate FSCR code resolver is required. Never replace a supplied code with an arbitrary UI label or invent a missing business choice | Corresponding option is requested | No; normalize only from proven mapping |  |
| Minimum transaction currency | Same canonical currency as the selected intercompany entered currency, serialized only through the verified task mapping | An intercompany currency is selected and minimum currency was omitted; disclose any applied derivation through the owning Data Loader preview, without inventing current values | No; an explicitly entered different currency is rejected by the equality rule in ora_design_enforcement.md, even if minimum amount is omitted | resolve_intercompany_currency |
| Period type | Exact resolved_calendar.PeriodType from the selected accounting calendar record; never PeriodTypeId or an assumed Monthly constant | Calendar is selected | No independent period-type override | resolve_intercompany_calendar |
| Default transaction type identity | Exact enabled and eligible type from the resolver; never an invented numeric key | Default transaction type is selected | No unsupported identity substitution | resolve_default_transaction_type |
| Supplied native option values | Keep the selected native source values intact through Data Loader; native FSM owns update handling. Do not claim omitted values were preserved by an independent FSCR baseline read | Update affects only selected options | No silent reset or blanking |  |
| Numbering or rejection choices omitted from an update | Do not add a value, infer Reset or fetch the current setting. Pass supported supplied native data through Data Loader and let the native update contract handle omission | Native input omits the option and no explicit Reset to Default intent exists | No silent choice |  |
| SYSTEM_OPTION_ID and optional default reference IDs | No default is declared in XDF; preserve or derive only through the verified task contract; the inspected ADF entity uses SYSTEM_OPTION_ID=0, but verify target compatibility and import identity representation before any serialization; never reuse an AR/memo ID as DEFAULT_TRX_TYPE_ID | Mapped identity fields are processed | No | resolve_system_option_export_contract |
| EXCHG_RATE_TYPE, NUMBERING_TYPE, ALLOW_REJECT_FLAG, GL_BATCH_FLAG and APAR_BATCH_FLAG | Keep supported supplied native values intact; no separately fetched baseline or implicit Reset. Inspected application Reset constants are Corporate, SYS, Y, B and Y respectively; they are not instructions to fill omitted import fields. The native migrator resolves portable references and excludes target-local/version fields. Data Loader owns the approved source and native update submission | A changed option requires one of these fields; ADF reset values below are not FSM defaults | No guessed defaults |  |
| GL_BATCH_FLAG | No invented value or UI business choice; XDF marks the column Not currently used. Preserve existing exported value; resolve technical handling from update metadata; Reset to Default also changes hidden GL-transfer settings in the ADF transaction and is not inferred from an ordinary update | This required technical field is exposed | No | resolve_system_option_export_contract |
| APAR_BATCH_FLAG | Resolve the intended Receivables-distribution summarization choice; XDF identifies this as the summarization flag, not a generic AP/AR transfer mode | Summarization option is requested or retained | No unsupported mapping or default |  |
| Conversion rate omitted from an update | Do not add a value, infer Reset or fetch the current setting. Pass supported supplied native data through Data Loader and let the native update contract handle omission | Native input omits the option and no explicit Reset to Default intent exists | No silent choice | resolve_conversion_rate_type |
| Currency omitted from an update | Do not add a value, infer Reset or fetch the current setting. Pass supported supplied native data through Data Loader and let the native update contract handle omission | Native input omits the option and no explicit Reset to Default intent exists | No silent choice | resolve_intercompany_currency |
| OBJECT_VERSION_NUMBER | The inspected SystemOptionServiceAMImpl migration export explicitly excludes ObjectVersionNumber. Do not reset, increment or add it to that source payload; preserve only through a separately verified task/concurrency contract if another supported format exposes it. The XDF creation default 1 is not an update default | Version handling is exposed by the task | No | resolve_system_option_export_contract |
| SEED_DATA_SOURCE | XDF declares a server expression using the seed-file context with SDFFILE fallback; record this as database behavior only, never evaluate or serialize the expression | Internal seed metadata is encountered | No | resolve_system_option_export_contract |
| ORA_SEED_SET1 and ORA_SEED_SET2 | XDF declares database default Y with defaultOnNull=Y for both; these are internal EBR fields, not customer defaults or import instructions | Internal seed metadata is encountered | No | resolve_system_option_export_contract |
| Who fields and AGENT_TEAM_CODE / AGENT_TEAM_VERSION | No default is declared in XDF. Preserve or omit only per the supported service contract; do not fabricate user, timestamp, login or AI-agent attribution | Audit or attribution columns are present | No | resolve_system_option_export_contract |
| Optional currency, calendar, DFF and reference fields | No database default is declared in this XDF; nullability does not authorize clearing an existing value | Optional mapped fields are processed | No silent clearing | resolve_system_option_export_contract |

Schema source: Developer-supplied XDF table definition, series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64, header revision /st_fusionapps_pt-v2mibfphdev/7 dated 2026-09-17 12:12:44. This is schema evidence for that source revision, not proof of the target environment release, live row values or FSM import shape.

## Evidence Precedence

1. Exact same-task FSM metadata and CSV templates.
2. Supported read-only Fusion metadata or lookup contracts.
3. Oracle functional documentation for business behavior.
4. Oracle EDM for schema meaning and constraints.

Record each derived value with its source, target field, applicability and override decision. Missing technical evidence blocks preparation. Conflicts require resolution; lower-priority documentation cannot override an accepted-code definition from the verified export. Missing business decisions remain separate from technical lookup gaps.

## FSM Migration Reference Representation

The inspected service migration payload resolves UserConversionType, UserPeriodSetName and TrxTypeCode to target-local identifiers on import. Export excludes the derived conversion/calendar/period-type fields and reference IDs listed in ora_reference_lookups.md. Preserve actual same-task exported representations; do not construct a raw-ID XML or CSV row from the UI LOV identity. Target CSV mappings still require its template evidence.

## ADF Reset and Explicit Input Behavior

These are application actions from the supplied code analysis, not automatic import defaults. Reset changes an edit transaction; saving is required. Never infer Reset to Default from an omitted field.

| Field or Action | Inspected ADF Behavior | Import Boundary |
|---|---|---|
| Reset numbering | System generated; application code SYS | Confirm exact FSM serialization separately |
| Reset currency and amount | Intercompany Currency blank; Minimum Entered Currency blank; minimum amount 0 | Do not clear omitted fields in an ordinary update |
| Reset conversion rate | Corporate | Resolve eligible reference and target accepted representation; do not silently substitute on ordinary updates |
| Reset rejection and summarization | Both Yes | Yes is a UI choice; preserve the supported native representation and let Fusion validate its code. Do not infer an import reset from omission |
| Reset calendar and period type | Each is cleared only when that attribute is updateable and changed in the current transaction | No unconditional calendar clearing; enforce calendar-change eligibility |
| Reset default transaction type | Retained | Do not clear it as a reset side effect |
| Explicit blank minimum amount | ADF normalizes to zero | Native blank/omission behavior belongs to the supported import contract. Do not turn an omitted input into an explicit blank or fetch a baseline to fill it |
| Select nonblank Intercompany Currency | ADF also assigns Minimum Entered Currency | Show the resulting change; reject explicitly conflicting proposal values |
| Clear Intercompany Currency | ADF does not automatically clear Minimum Entered Currency | Preserve the distinction from explicit clearing of the minimum currency |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICSO.DERIVE_DEFAULTS | step | 20 | apply_default | derived->ICSO.CHECK_DEPENDENCIES;blocked->ICSO.ERROR | ICSO.RESOLVE_REFERENCES | stop | Apply only evidenced defaults; retain unresolved fields as blockers instead of trial-importing |

## Supplied ADF Evidence

Developer-supplied ADF implementation analysis (2026-10-20), inspected series FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64; runtime behavior was not exercised. SystemOptionEOImpl.java (identity/create/delete: 350; amount/currency/precision: 72; warnings: 213; synchronization: 257; reset: 319), SystemOptionEO.xml (validators: 947), SystemOptionVO.xml (LOV mappings: 59), PeriodStatusVVO.xml (open-period criterion: 143), and FunSystemOptionBean.java (save handlers: 108).

This source establishes inspected application behavior only. It does not establish an FSM field/header, target runtime identity, accepted import code, live read contract or local data authority. Keep unresolved execution contracts blocking.

## Contract Completion Requirements

Use the normal compiled task plan with the existing Data Loader preview/approval workflow. Native field/reference resolution, code acceptance, calendar eligibility and update/existence/conflict handling are delegated to Data Loader/Fusion. This task performs no independent baseline read, before/after comparison or no-change shortcut, and makes no guarantee that Data Loader compares current settings or preserves omitted values through a separate read. Keep supplied native data intact and report actual native results. Structural readiness is separate from behavioral evidence and merge authorization.
