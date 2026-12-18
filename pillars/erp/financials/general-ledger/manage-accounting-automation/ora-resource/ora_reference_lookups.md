# Manage Accounting Automation Reference Lookups

The user-approved research workbook and Code Search seed list are the authoring
sources. The runbook supplies the current task export as the authoritative local
baseline. This file owns all resolution mechanics; callers use resolver names.
No lookup writes setup, changes security, uses the UI, or queries a database.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MAA.RESOLVE_REFERENCES | step | 20 | reference_lookup | resolved->MAA.CHECK_DEPENDENCIES;issues->MAA.REPORT_ISSUES | MAA.VALIDATE_INPUT | stop | Evaluate applicable Local Lookups and Live Lookups; skip inapplicable resolvers without inventing values |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_exported_setup_context | Every additions request | Current completed ORA_GL_MANAGE_ACCOUNTING_AUTOMATION data export supplied by the runbook; ASM_SETUP_CSV_METADATA.xml and all five CSVs | Match exact task, environment and five file names. Require exactly one row in ORA_GL_AUTOMATE_ACCOUNTING_SETUP.csv; retain its original cells and header order. Read NotificationPreference as User or Role | baseline.global_row; baseline.mode; baseline.headers; baseline.metadata_bytes; baseline.detail_rows; baseline.export_fingerprint | Zero or multiple global rows, missing files, unsupported headers, wrong environment or unknown mode: block. Do not manufacture a singleton or recipient |
| resolve_error_category_seed | Each notification whose category is not explicit All | ErrorCategoryName or category code supplied by the user; Seeded Category Values below, approved as the local LoV | Match exactly one Meaning or Lookup Code from the 14-row seed reference, with Enabled Flag Y and source dates covering the task date. The explicitly requested All literal is resolved by resolve_notification_literal, not counted as an ORA_ERROR_CATEGORIES seed | resolved.category_code for identity checks only; canonical Meaning -> Notifications.ErrorCategoryName; copy that same meaning to the matching child reference | Missing: ask for category. Unknown or ambiguous: block before preview and offer supported meanings. Do not forward unknown text, choose a near match, default to All, or claim the snapshot reflects live tenant changes |
| resolve_notification_literal | User explicitly requests All for category/source or Any or No Ledger for User-mode ledger scope | User instruction plus researched LITERAL values: ALL = All; ANY_OR_NOLEDGER = Any or No Ledger | Exact English meaning only; All is valid only for notification category/source, Any or No Ledger only for notification ledger. Never use either for exclusions | Canonical All or Any or No Ledger -> relevant parent CSV field; copy unchanged into user-child references. Internal ledger sentinel -99 is explanatory only and is not written to CSV | Missing or unrelated use: block; no automatic broadening of scope. Role-mode blank ledger is distinct and does not call this resolver |
| check_addition_keys | After all requested reference values resolve | baseline.detail_rows from resolve_exported_setup_context and canonical requested additions | Notification key is canonical ErrorCategoryName + LedgerName + UserJeSourceName + RoleNameMeaning; User role component blank, Role ledger component blank. User-child key is the three-field parent tuple + canonical Username. Source exclusion key is canonical UserJeSourceName; ledger exclusion key is canonical LedgerName. Compare against baseline and other requested rows | duplicate_report; new_parent_keys; expected_child_keys; expected_exclusion_keys; preservation_baseline | Any existing or repeated requested key blocks a create package. Report it without silently updating, adding recipients to an existing parent, or dropping conflicting rows. For a mixed batch report every conflicting row |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_journal_source | Real journal source on a notification or source exclusion; explicit notification All uses local literal resolver | User-supplied source display name | GET /fscmRestApi/resources/11.13.18.05/journalSourcesLOV; q=UserJeSourceName='<name>'; onlyData=true; limit=100 | JeSourceName, UserJeSourceName | Page all results and require one exact UserJeSourceName match; do not use partial matching or undocumented code query variants | Canonical UserJeSourceName -> notification/exclusion field; JeSourceName retained only for identity diagnostics | Zero: unresolved source; many: ambiguous. Ask for exact name; no source creation |
| resolve_ledger | Named User-mode notification scope or ledger exclusion; not Role notifications or the explicit Any or No Ledger literal | User-supplied ledger or ledger-set Name | GET /fscmRestApi/resources/11.13.18.05/ledgersLOV; q=Name='<name>'; onlyData=true; limit=100 | LedgerId, Name, LedgerCategoryCode, LedgerTypeCode | Page all results and require one exact Name match. Return category/type for exclusion policy; do not query BOSS for completion merely to populate CSV | Canonical Name -> LedgerName; LedgerId, category and type remain validation context only | Zero or many: block and ask for an exact name. A denied or empty secured result is not proof that the ledger does not exist |
| resolve_active_user | Each distinct recipient in a User-mode addition | Exact requested Username | GET /hcmRestApi/resources/11.13.18.05/userAccountsLOV; q=Username='<username>'; onlyData=true; limit=100 | Username, ActiveFlag | Require one exact Username and ActiveFlag=true after pagination | Canonical Username -> child Username; user.active=true | No exact active match: block as unresolved/ineligible; never substitute current operator or a display name |
| resolve_user_person | Each recipient after resolve_active_user | Resolved Username | GET /hcmRestApi/resources/11.13.18.05/userAccounts; q=Username='<username>'; fields=UserId,Username,PersonId,SuspendedFlag; onlyData=true; limit=100 | UserId, Username, PersonId, SuspendedFlag | Require one exact account, a nonnull PersonId and SuspendedFlag=false | user.PersonId -> resolve_current_person_name input only; no IDs written to CSV | Zero, many, missing PersonId, suspended, or denied: block eligibility as unverified or ineligible as supported by the response; no UI/DB fallback |
| resolve_current_person_name | Each recipient after resolve_user_person | PersonId and current effective task date | GET /hcmRestApi/resources/11.13.18.05/workers; finder=findByPersonId;PersonId=<PersonId>; fields=PersonId;names:PersonNameId,EffectiveStartDate,EffectiveEndDate; effectiveDate=<YYYY-MM-DD>; onlyData=true; limit=100 | PersonId; names.PersonNameId, names.EffectiveStartDate, names.EffectiveEndDate | Require one matching worker and at least one name effective on task date; inspect all nested names pages. Multiple effective name rows do not duplicate the user. Do not request NameType, which the researched target rejected | user.effective_name_verified=true; all returned person/name IDs stay outside CSV | Missing/denied worker coverage: eligibility unverified, not necessarily invalid account. Stop with required HCM access or supported-account evidence; do not silently bypass the predicate |
| resolve_notification_role | Each Role-mode notification | Exact role display name | GET /hcmRestApi/resources/11.13.18.05/rolesLOV; q=RoleName='<name>'; onlyData=true; limit=100 | RoleName, RoleCode, ActiveFlag, JobRole, AbstractRole | Filter exact RoleName, ActiveFlag=true and either JobRole=Y or AbstractRole=Y, then require exactly one eligible result across all pages. Active/inactive duplicate names were observed | Canonical RoleName -> RoleNameMeaning; RoleCode for identity checks only | Zero eligible or multiple eligible matches: block. Never select the first row or send a role code in the meaning column |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Live resolver invocation | Use core.fusion-api.rest-api-client and its standard Fusion REST route with the active project environment. Send REST-Framework-Version: 9. URL-encode query parameter values with the client; escape embedded apostrophes for q. Do not interpolate user text into shell code |
| Pagination | Follow same-origin returned next links or documented limit/offset until hasMore=false. Include all pages before deciding uniqueness. Resolve nested name pages independently; never manufacture hashed resource keys |
| Resolver order | Resolve exported context and category/literals first; real source/ledger next; active user -> account/person -> effective names for User mode, or eligible role for Role mode; compare addition keys last. Store one result per distinct identifier within this request |
| Authentication and authorization | Delegate login/refresh to core auth through the REST service. Refresh a rejected cached read token once. Persistent 403 or empty secured responses stop dependent checks; do not switch services, accounts, UI or DB as a workaround |
| Category source | User approved the following seed values as the reference LoV on 1 December 2026. This is a local, versioned catalog, not a successful live REST lookup. Generic category endpoints are not required and must not be retried to validate category input |
| Release or language mismatch | Seed meanings below are English from 11.13.27.01.0, corroborated by the research target 11.13.27.04.0. Do not translate meanings or infer a customized value. An unsupported meaning or import-resolution mismatch requires an explicit reference revision before retry |

## Seeded Category Values

Source reference: `SeedLookupTypeSD.xml`, source release `11.13.27.01.0`,
lookup block at line 13069. Lookup type ORA_ERROR_CATEGORIES,
ViewApplicationId 101, SetId 0. The complete supported values are embedded
below; runtime resolution does not require source-repository access.

| Lookup Code | Meaning | Enabled Flag | Start Date | End Date |
|---|---|---|---|---|
| ORA_ACCOUNT_MAPPING | Account Mapping | Y | 2016-11-17 | none |
| ORA_ACCOUNT_STATUS | Account Status | Y | 2016-11-17 | none |
| ORA_APPROVAL | Approval | Y | 2016-11-17 | none |
| ORA_BALANCING | Balancing | Y | 2016-11-17 | none |
| ORA_BUDGETARY_CONTROL | Budgetary Control | Y | 2016-11-17 | none |
| ORA_CRITICAL_ERROR | Critical Error | Y | 2016-11-17 | none |
| ORA_CURRENCY_CONVERSION | Currency Conversion | Y | 2016-11-17 | none |
| ORA_FAH_IMPORT_TXN | Accounting Hub Data | Y | 2026-06-29 | none |
| ORA_JOURNAL_INTERFACE | Journal Interface | Y | 2016-11-17 | none |
| ORA_OTHER | Other | Y | 2016-11-18 | none |
| ORA_PERIOD_STATUS | Period Status | Y | 2016-11-17 | none |
| ORA_SUBLEDGER_TRANSACTION_DATA | Subledger Transaction Data | Y | 2016-11-17 | none |
| ORA_SYSTEM_ERROR | System Error | Y | 2016-11-17 | none |
| ORA_WARNING | Warning | Y | 2016-11-17 | none |
