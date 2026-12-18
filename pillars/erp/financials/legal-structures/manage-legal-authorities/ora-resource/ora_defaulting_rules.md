# Manage Legal Authorities Defaults and Derivations

Defaults below are field rules for runbook-owned native CSV processing, not a payload generator. Apply new-row defaults only to intended new rows; an included existing row starts from its selected native values. The research established these CSV names and values by successful imports and readback. Proposed public-key generation is a disclosed skill policy and requires collision checks; it is not claimed as an Oracle numbering algorithm.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| PartyNumber | Explicit user value, otherwise a proposed stable identifier no longer than 30 characters captured by the runbook before preflight; use existing canonical value for update | New root requires a public key; never copy PartyId or change an existing number | No; generated proposal must be shown and collision checked | resolve_authority_identity |
| PartySiteNumber | Explicit site number, otherwise a stable proposed public identifier no longer than 30 characters; preserve existing selected site number | First new address only; validate uniqueness across the entire native export and planned batch | No | select_authority_export |
| Parent-key columns | Exact canonical XLE_LEGAL_AUTHORITY_PARTY.PartyNumber on every selected organization child; address purpose additionally uses ORA_XLE_LEGALAUTH_PARTY_ADDRESS.PartySiteNumber | Every emitted child row | No; technical join derived from selected parent, not an independently editable input | select_authority_export |
| Root/profile/address PartyNumber and tax PartyNumber | Same canonical public root key, in the columns present in the native template | New rows or context rows of the selected authority | No | resolve_authority_identity |
| Profile OrganizationName; tax PartyName | Requested final authority name for create/rename; otherwise current canonical name. Tax PartyName is required even when PartyNumber is populated | Intended profile/tax row | No silent change to user name; do not omit tax name | resolve_authority_identity |
| Profile UniqueNameAlias | Preserve the nonblank exported alias in the import for an existing profile; do not blank it or derive it from a new requested name. New minimal profile may leave it blank for Fusion to populate | Existing profile row included; refresh the saved alias after any rename before a later update. Input preservation does not promise an unchanged system-generated alias; apply the rename readback rule in ora_error_handling.md | No; alias is preserved system context, not a user override | select_authority_export |
| Tax ReportingAuthorityFlag and CollectingAuthorityFlag | Reporting=Y/N; Collecting=N/Y; Both=Y/Y; preserve current flags on updates that omit type | A tax row is required for create, rename or requested type change | No business-choice default; reject contradictory flags | |
| Tax PartyTypeCode and RecordTypeCode | TAX_AUTHORITY and USER_DEFINED | New ZX_TAX_AUTHORITY_PROFILE.csv row | No | |
| CreatedByModule; address LocationCreatedByModule | XLE_CREATE_LE in the applicable native columns | New root, profile, usage, classification, address and Legal purpose rows | No; preserve an existing row's module values | |
| Profile InternalFlag and Status | N and A | New organization profile | No | |
| Usage PartyUsageCode and StatusFlag | LEGAL_AUTHORITY and A | New ORA_XLE_LEGALAUTH_PARTY_USAGE.csv row | No | |
| Usage EffectiveStartDate; classification/address StartDateActive; purpose BeginDate | Requested effective start, otherwise the runbook's declared target-environment business date rendered YYYY/MM/DD | New applicable row only; same date used during category validation and preview | No; explicit user date wins; existing omitted dates remain unchanged | |
| Usage EffectiveEndDate; classification/address EndDateActive; purpose EndDate | Requested end, otherwise 4712/12/31 | New applicable row only | No; preserve omitted existing values | |
| Classification ClassCategory, OwnerTableName, Status and ClassCode | LEGISLATIVE_CATEGORY, HZ_PARTIES, A and the resolved exact LookupCode | One new ORA_XLE_LEGALAUTH_PARTY_CLASSIFICATION.csv row per requested absent category | No | resolve_authority_category |
| Address Country | Resolved TerritoryCode | First address create or explicit supported country change | No country default | resolve_authority_country |
| Address Address1–Address4, City, PostalCode, State, Province, County and Mailstop | Exact supplied literal strings; optional cells blank on new rows; selected existing values retained on omission | Intended address row | No inferred geography or removal | |
| Address OverallPrimaryFlag and IdentifyingAddressFlag | Y and Y only for the sole first address; preserve current values on existing-site update | First-address create / selected existing address | No automatic primary reassignment | select_authority_export |
| Address PartySiteType | ONE_TIME for explicit one_time=Yes; blank on new ordinary address; preserve when omitted | New or existing selected address | No automatic clearing when an existing ONE_TIME is requested as No; that reversal is unsupported | |
| Address purpose SiteUseType, PrimaryPerType and Status | LEGAL, Y, A only when Legal purpose is explicitly requested for the sole first address | New ORA_XLE_LEGALAUTH_PARTY_ADDRESS_USAGE.csv row | No automatic purpose when omitted; preserve existing purpose rows outside the change set | |
| Address Mailstop explicit clear | Empty quoted CSV cell only when clear_mailstop=true on an existing uniquely selected site | Supported explicit clear; omission instead retains prior Mailstop | No other field may be cleared by analogy | |
| Remaining native CSV columns | Leave blank for new rows unless a rule above assigns them; preserve selected existing-row values without translating IDs into business keys; retain headers even when all rows are omitted | Unexposed CRM, derived display, audit and enrichment fields | No direct user inputs; never copy another party's values | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLA.DEFAULTS | decision | 40 | apply_default | applied->MLA.DESIGN;blocked->MLA.ERROR | MLA.DEPENDENCIES | stop | Apply applicable new-row defaults and existing-row preservation rules; retain original input presence and visible default provenance |
