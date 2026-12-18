# Manage Suspense Accounts Input Validation

The confirmed FSM export has GL_SUSPENSE_ACCOUNT.csv and
ASM_SETUP_CSV_METADATA.xml, with 17 named attributes. The XML and CSV attribute
orders differ: map XML types by name. Use the current selected task specification
for compatibility, not the historical export's rows as defaults or runtime state.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Change intent | Explicit create, review or update; original exact ledger/source/category selectors for update, with proposed values separate | Return MISSING; never derive operation from row existence | Obtain intent and approved scope from the calling workflow | All requests | |
| Business inputs | Name (Ledger), JeSourceKey (Source), JeCategoryKey (Category), CcidSegments (Account) | Return missing field names; no universal business defaults | Obtain requested values and resolve references | Create/update | |
| Package contract | Exact task/BO, required members, matching header/type names, uniform logical row width and quoted multiline fields | Block malformed or incompatible package | Inspect designated source and final candidate | FSM preparation | inspect_suspense_package |
| Runtime evidence authority | Native reference-export receipts and live GET results from the declared routes, bound to target, current release/specification, capture time and scope; explicit caller authority for any substituted file | MISSING; do not invent caller-maintained inventories or treat a sample as current state | Use Reference Export Acquisition and Live Lookups in the lookup resource through the selected framework workflow | Reference resolution | |
| Managed fields | Audit fields are FSM-managed; no caller timestamps, users or login defaults required | Do not request invented technical values | Retain standard transport shape and delegate management to FSM | All packages | |
| Native account eligibility | Fresh task-specific Oracle UI Search Results receipt, acquired through explicitly selected Assisted Account Eligibility preparation and bound to exact account/context | Return MISSING for assisted acquisition/resume; generic LOV metadata or prefilled account is insufficient | Calling workflow selects the documented internal-browser search procedure; task node evaluates its recorded result without extracting hidden session context | Account eligibility | verify_suspense_ui_eligibility |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Ledger name | Require nonblank string; referenced GL_LEDGERS.NAME VARCHAR2(30) | Create/update | |
| Source/category keys | Require nonblank strings; business keys VARCHAR2(25); do not substitute display labels or internal names without resolution | Create/update | |
| Account vector shape | Parse as one quoted multiline CSV field: 30 physical SEGMENTn positions, each terminated by LF, including blank unused positions and final LF; preserve leading zeros; reject CR and literal backslash-n substitution | Account supplied | |
| Account segment size | Each final physical SEGMENTn storage is VARCHAR2(25); apply target segment value constraints through reference evidence; do not derive semantic meaning from physical ordinal | Account supplied | |
| Existing account combination | Require an exact existing eligible combination in the resolved chart. Missing combination returns UNSUPPORTED missing_existing_account_combination before preview/import; this skill does not create combinations or invoke an unnamed dependency workflow | Create/update | resolve_suspense_account |
| Layer-specific vector length | Service transient precision 255 differs from staging entity precision 800. Flag above-255 vectors for compatibility review and block unresolved acceptance before preview. Never truncate or advertise 800 as the supported end-to-end maximum | Account supplied | |
| Derived chart fields | ChartOfAccountsId XML long comes from the target ledger. ChartOfAccountsIdTrans is transient, not a suspense table column or independent required business input | Package preparation | |
| Duplicate requested tuple | Reject duplicate Name + JeSourceKey + JeCategoryKey rows in a single candidate | Bulk or multirow request | |
| DFF | Do not validate DFF: skip skill-side requiredness, context, value-set, datatype/length and default checks for Attribute1..5 and AttributeCategory. Generic CSV/XML structural checks still apply | DFF present, omitted or preserved | |

## Export Attribute Mapping

Database sizes are reference metadata, not caller requiredness. In particular,
the DFF sizes below do not authorize skill-side DFF validation.

| FSM Attribute | UI Concept | Table / Column Relationship | Datatype / Size | Input Disposition |
|---|---|---|---|---|
| Name | Ledger | GL_LEDGERS.NAME resolves GL_SUSPENSE_ACCOUNTS.LEDGER_ID | String; NAME VARCHAR2(30), stored ID NUMBER(18) | Required business identity; existing UI ledger read-only |
| JeSourceKey | Source | GL_JE_SOURCES_B.JE_SOURCE_KEY resolves GL_SUSPENSE_ACCOUNTS.JE_SOURCE_NAME | String; both VARCHAR2(25) | Required key; UI label is localized and separate |
| JeCategoryKey | Category | GL_JE_CATEGORIES_B.JE_CATEGORY_KEY resolves GL_SUSPENSE_ACCOUNTS.JE_CATEGORY_NAME | String; both VARCHAR2(25) | Required key; distinct from DFF context |
| LastUpdateDate | No task entry | GL_SUSPENSE_ACCOUNTS.LAST_UPDATE_DATE | XML dateTime; TIMESTAMP, storage not null | FSM-managed |
| LastUpdatedBy | No task entry | GL_SUSPENSE_ACCOUNTS.LAST_UPDATED_BY | String; VARCHAR2(64), storage not null | FSM-managed |
| CreationDate | No task entry | GL_SUSPENSE_ACCOUNTS.CREATION_DATE | XML dateTime; TIMESTAMP, storage not null | FSM-managed |
| CreatedBy | No task entry | GL_SUSPENSE_ACCOUNTS.CREATED_BY | String; VARCHAR2(64), storage not null | FSM-managed |
| LastUpdateLogin | No task entry | GL_SUSPENSE_ACCOUNTS.LAST_UPDATE_LOGIN | String; VARCHAR2(32), nullable | FSM-managed |
| Attribute1 | Deployed DFF segment | GL_SUSPENSE_ACCOUNTS.ATTRIBUTE1 | String; VARCHAR2(150), nullable | Do not validate DFF |
| Attribute2 | Deployed DFF segment | GL_SUSPENSE_ACCOUNTS.ATTRIBUTE2 | String; VARCHAR2(150), nullable | Do not validate DFF |
| Attribute3 | Deployed DFF segment | GL_SUSPENSE_ACCOUNTS.ATTRIBUTE3 | String; VARCHAR2(150), nullable | Do not validate DFF |
| Attribute4 | Deployed DFF segment | GL_SUSPENSE_ACCOUNTS.ATTRIBUTE4 | String; VARCHAR2(150), nullable | Do not validate DFF |
| Attribute5 | Deployed DFF segment | GL_SUSPENSE_ACCOUNTS.ATTRIBUTE5 | String; VARCHAR2(150), nullable | Do not validate DFF |
| AttributeCategory | DFF context | GL_SUSPENSE_ACCOUNTS.ATTRIBUTE_CATEGORY | String; VARCHAR2(150), nullable | Do not validate DFF |
| ChartOfAccountsIdTrans | Chart selector context | Nonpersistent; no direct table column | XML long / ADF Long | Preserve standard transport; no invented numeric default |
| ChartOfAccountsId | Derived chart | GL_LEDGERS.CHART_OF_ACCOUNTS_ID; used with GL_CODE_COMBINATIONS.CHART_OF_ACCOUNTS_ID | XML long; NUMBER(18) | Derive from target ledger, never copy unrelated environment ID |
| CcidSegments | Account key flexfield | GL_CODE_COMBINATIONS.SEGMENT1..30 resolves GL_SUSPENSE_ACCOUNTS.CODE_COMBINATION_ID | String; final segments VARCHAR2(25), CCID NUMBER(18); VO 255 / staging 800 | Required approved account vector; no direct CCID_SEGMENTS storage column |

Do not append excluded internal columns such as SuspenseAccountId, LedgerId,
CodeCombinationId, internal source/category names or ObjectVersionNumber to the
CSV. Import resolves technical identity. The physical CSV order above is the
reviewed export order; preserve the actual current specification.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MSA.VALIDATE_INPUT | decision | 10 | validate_input | pass->MSA.CHECK_PACKAGE;blocked->MSA.HANDLE_ERROR | none | stop | Apply input/shape checks to the explicit request, selected artifact and receipt provenance; do not validate DFF |
