# Manage Legal Authorities Input Validation

Runbook inputs may be plain text, a table or a supplied file, normalized to one authority intent per record. This file owns input shape and result-contract checks; Fusion reference existence belongs to the lookup file, and business/package policy belongs to design enforcement.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request intent | action=create, update or verify; infer only an unambiguous create/update/verify phrase | Ask for intended action; do not silently upsert | Preserve exact requested intent; an ensure request that already matches can be verified as no-op, otherwise clarify the intended change | Every record | |
| Run context | Active project and target environment; exact task code; phase=preflight for preparation, phase=verify for readback; runbook business date when defaults need today | Return MISSING before dependent work | Owning workflow supplies these local routing facts; they do not prove setup existence | Every invocation | |
| New authority | authority_name and authority_type; optional party_number | Ask for missing name or Reporting/Collecting/Both | Do not choose a tax role for the user; omitted public number may be proposed by the runbook and collision checked | action=create | |
| Existing authority | Existing authority_name or party_number; new_authority_name only for explicit rename | Ask for an existing business identifier | Resolve exact identity before update or verify; supplied name and number must agree | action=update or verify | resolve_authority_identity |
| Address selection | address object; country for a new address; site_number optional for first create and required when multiple existing sites prevent unique selection | Ask for missing country or unique site | A new address needs structured country/address values; no whole-address string is silently split into guessed geography | Address create/update | |
| Legal purpose | address_purpose=Legal and a selected address | Ask for the intended address | Purpose has the selected site's parent key; it is not a separate legal-address setup request | Address purpose supplied | |
| Verification evidence | Normalized expected values, no-op or submitted-import receipt, per-record prior state and completed result/log when submitted | Return MISSING; never infer success | Owning runbook supplies immutable preparation/result evidence; refresh current state through declared lookups | phase=verify | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Supported input fields | Accept action, authority_name, party_number, new_authority_name, authority_type, legislative_categories, effective_start, effective_end, and address fields site_number, country, Address1–Address4, City, State, Province, County, PostalCode, Mailstop, one_time, address_purpose and explicit clear_mailstop. Accept corresponding business-language aliases; reject unknown or conflicting duplicate fields | phase=preflight | |
| Name and public-key lengths | Nonempty name/new name, at most 360 characters; PartyNumber and PartySiteNumber nonempty when provided, at most 30. Preserve strings, postal leading zeros and exact business identifiers. Internal numeric IDs are not user keys | phase=preflight | |
| Tax type | Accept Reporting, Collecting or Both; normalize case only for these enumerations. Reject both-false flags, unsupported type or conflicting type/flag input | Type supplied; mandatory on create | |
| Address lengths and shape | Address1–Address4 at most 240 characters each; City, State, Province, County, PostalCode and Mailstop at most 60; country is a nonempty code/name. Require a meaningful structured address for create, including Address1 in the initial supported flow. Country-specific mandatory/geography validation remains native FSM-owned | Address supplied | |
| Optional lists and flags | Categories are distinct exact codes/meanings in a list; address purpose accepts Legal only. one_time accepts Yes/No. Reject a list where a single selected address is expected and contradictory aliases/flags | phase=preflight | |
| Dates | Accept unambiguous ISO date or YYYY/MM/DD, validate real calendar date, serialize native YYYY/MM/DD; start must not exceed end. Use documented defaults only for new applicable rows; omission in update is not a new date | Dates supplied or defaulted | |
| Omission versus clear | Retain a presence mask for each field. An omitted field means preserve; an explicit empty value is not silently treated as omitted. clear_mailstop=true requires one existing selected address and cannot coexist with nonempty Mailstop | phase=preflight | |
| Batch shape | One authority intent per input record with at most one addressed site; reject conflicting intents for the same name/number/site and duplicate planned keys before package approval. Report every invalid record; no silent partial acceptance | Multiple records | |
| Outcome classification | For MLA.INPUT, valid preflight input takes preflight; valid verify evidence takes verify; missing, invalid or unsupported shape takes invalid. For MLA.RESULT, every expected requested value and preserved facet must be confirmed; mismatch or missing evidence takes failed. Existing identical state with no import is verified_noop; a verified submitted change is verified_change | At the corresponding Task Node | |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Existing identity or current values must be established | Pending authoritative lookup, never assumed from input | Follow lookup and dependency nodes before design evaluation | resolve_authority_identity |
| Verification requires current CSV-only values such as alias, purpose or flags | Pending authoritative export selection | Owning workflow supplies a fresh completed task export when live reads cannot prove the facet | select_authority_export |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLA.INPUT | decision | 10 | validate_input | preflight->MLA.LOOKUPS;verify->MLA.READBACK;invalid->MLA.ERROR | none | stop | Normalize and validate applicable request fields; classify preparation versus verification |
| MLA.RESULT | decision | 110 | evaluate_result | verified_noop->MLA.DONE_NOOP;verified_change->MLA.DONE_VERIFIED;failed->MLA.ERROR | MLA.READBACK | stop | phase=verify; compare observed and expected values and preservation evidence using result-contract rules |
