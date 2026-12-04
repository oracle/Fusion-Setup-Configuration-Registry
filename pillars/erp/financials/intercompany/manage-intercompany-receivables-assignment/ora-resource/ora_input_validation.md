# Receivables Assignment Input Shape

Physical CSV/XML shape comes from the supplied same-task ZIP. Native table,
entity and service facts were separately reviewed on 2026-11-17; see
../references/assignment-source-evidence.md. Database, UI and native XML facts
do not establish every CSV adapter's omission/clear behavior.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Operation and scope | Explicit create/update/read intent; selected project, environment and task | Stop dependent action | Use active project workflow; mutation still requires Core approval | Every request | |
| Assignment definition | TrxTypeCode, BuName, RaCustName, RaCustSetCode, MemoLineName, ArMemoSetCode | Stop affected mapping | Use the supplied same-task fields; target references and native requiredness need separate evidence | Create or changed assignment | resolve_icra_package_contract |
| Existing assignment | Exact TrxTypeCode/BuName resolved to unique native TRX_TYPE_ID/BU_ID; current complete populated same-task target export | Stop collision, update or equivalence decision | Use the Organizations baseline-evidence pattern with assignment-specific source identity; establish complete requested-key scope and target compatibility | Create, existing match, comparison or update | resolve_icra_assignment |
| Reversal options | NegRecTxnType is the negative credit-memo type name; explicit standard/on-account choice maps to Y/N; legacy blank retained distinctly | Stop affected option | Resolve name in the source-verified BU-assigned/Common-set scope; Y requires a negative type; disclose remaining native eligibility | Reversal option supplied | resolve_icra_receivables_references |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Physical schema | Exact two members, 29 ordered CSV headers and XML name/type mapping from Verified Package Contract; every row has 29 fields; XML and CSV orders differ | Every import | resolve_icra_package_contract |
| Native constraints | Apply Source-Verified Shape and Business Rules below; retain exact CSV/XML metadata and typed dateTime representation. Native operation eligibility and adapter acceptance remain pending under the explicit 2026-11-17 decision, not a guessed pass | Create or update | resolve_icra_package_contract |
| Bulk rows | Enforce unique resolved Intercompany type/BU pair; AR type or memo changes do not create a distinct key. Coalesce only proven identical input and reject differing definitions with source row references; no child CSV is present in this observed contract | Multiple definitions | resolve_icra_assignment |
| Omitted versus cleared | Preserve omitted update values from the complete baseline; reject unsupported explicit clearing. Do not translate a blank spreadsheet cell into a clear, No or zero | Update | resolve_icra_package_contract |
| Intent intake | Accept conversation or tables as business input only; retain supplied decisions and distinguish omitted, explicit and cleared values; a physical mapping gap belongs to the task author | Every request | |
| Conflicting bulk intent | Block conflicting rows with source row references; never choose first or last or silently submit a subset; exact identity remains subject to the established task key | Multiple definitions | resolve_icra_assignment |
| Scoped references | Resolve RaCustName with RaCustSetCode and MemoLineName with ArMemoSetCode; no first-name-match selection | Assignment fields supplied | resolve_icra_receivables_references |
| Native negative-name compatibility | The reviewed native migration concatenates the negative name into a quoted SQL literal without verified escaping. Reject a NegRecTxnType containing a single quote or control character before preparation; do not change the name, invent SQL escaping or waive this retained safety check under native-eligibility delegation | NegRecTxnType supplied | resolve_icra_package_contract |
| AR lookup names and sets | Use invoiceTransactionType, creditMemoTransactionType and memoLineSearch with exact returned Name/SetName matching; CSV set codes require authoritative mapping to SetName and BU applicability; no q filtering on Name or SetName | AR references supplied | resolve_icra_receivables_references |
| Supplied DFF | Enforce source storage bounds; preserve supplied supported columns without inventing enabled segments or defaults. Deployed DFF context/segment/value-set eligibility is delegated to native import and must be disclosed before approval | Nonblank DFF input | resolve_icra_package_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICRA_INPUT | step | 10 | validate_input | success->ICRA_REFERENCES;failure->ICRA_ISSUES | none | stop | Validate observed package shape and assignment-specific source constraints; classify delegated native checks separately and refuse unsupported clearing |

## Source-Verified Shape and Business Rules

| Field or Rule | Verified Contract | Required Handling |
|---|---|---|
| Native identity | TRX_TYPE_MAP_ID NUMBER(18,0), generated/global entity identity; unique TRX_TYPE_ID plus BU_ID | Do not prompt for a new generated ID or add it to the CSV; reject duplicate resolved key pairs and key renames |
| Referenced IDs | TRX_TYPE_ID, BU_ID and AR_TRX_TYPE_ID are NOT NULL NUMBER(18,0); AR_CM_TRX_TYPE_ID is nullable NUMBER(18,0) | Verify referenced business values; internal IDs are exact integers, never floating-point approximations or new CSV columns |
| Memo identity | MEMO_LINE_ID is nullable NUMBER(18,0) in storage and the entity validator accepts null | Do not infer CSV clear support from database nullability; retain the supported name/set representation and block unsupported clear requests |
| DFF storage | ATTRIBUTE_CATEGORY length 30; ATTRIBUTE1 through ATTRIBUTE15 each length 150 | Validate known deployment length semantics without truncation; disclose deployed context/segment eligibility as pending native validation; no inferred enabled segments |
| Audit fields | CREATED_BY/LAST_UPDATED_BY length 64; LAST_UPDATE_LOGIN length 32; creation/update TIMESTAMP(6) | System managed and service-view nonupdateable; no customer create input, fabricated values or truncation; preserve native-template handling |
| Version | OBJECT_VERSION_NUMBER NUMBER(9,0), DEFAULT 1 | Leave service-managed generation/concurrency to native import; never add/reset an absent CSV version |
| Standard credit memo | Assignment boolean setter maps true/false to Y/N; getter returns false for null; native validator rejects Y without AR_CM_TRX_TYPE_ID | Use source-verified Y/N for explicit choices, require a negative name for Y and preserve baseline blank/omission distinction. Native CSV acceptance remains pending; unsupported clearing is refused |
