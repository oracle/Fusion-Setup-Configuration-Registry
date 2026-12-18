# Manage Legal Authorities Design Enforcement

These are task-specific constraints on the runbook's native FSM package and validation evidence. The runbook owns processing and payload construction, shared.setup-export.task-level-export owns exports, and core.data-loader owns import preview, approval and submission. This skill never substitutes UI, database DML, direct setup REST writes or separate business ESS orchestration.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Supported scope and identity | Validate normalized intent, exact identity, live task support and native baseline before constructing changes |
| 2 | References and derivations | Apply only requested country/category references and documented defaults; preserve omitted values and alias |
| 3 | Change set and parent closure | Compare requested values against current evidence; identify new/changed rows and only their required selected parent context |
| 4 | Package and preservation | Validate the captured native sources and final proposed package against the same immutable input/row diff; block unrelated rows, changed metadata, dropped headers or unsupported fields |
| 5 | Handoff | No change or verify-only returns READY_FOR_VERIFICATION with no import. Changed input returns to the owning runbook for Data Loader preparation and approval; after import the runbook invokes phase=verify. These preparation terminals do not mean setup succeeded |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| action=create | Error | resolve_authority_identity | Requested name or public number is owned by any organization, or name/number evidence disagrees | Stop rather than convert, rename or overwrite an existing party. A fresh absent name/number is required | User may choose fresh keys; never silent upsert |
| action=update or verify | Error | resolve_authority_identity | Identity is absent, inactive, ambiguous or not an existing legal authority with LEGAL_AUTHORITY usage | Request exact identity and reconcile partial state. Do not convert another organization by adding usage | No automatic creation/conversion |
| Existing authority preflight | Error | verify_authority_tax_profile | Required TAX_AUTHORITY profile missing or conflicting with selected export | Report partial/inconsistent setup; separate explicit repair after per-object readback | No silent full-record replay |
| Rename | Error | resolve_authority_identity | Proposed name conflicts with another party or profile/tax final names diverge | Keep public PartyNumber stable, use final OrganizationName and matching tax PartyName; include preserved existing UniqueNameAlias as context and verify the saved name/profile independently | Only explicit rename; do not rewrite alias from the requested name |
| Existing profile included | Error | select_authority_export | UniqueNameAlias is blank/missing or unrequested selected-row values were overwritten | Preserve the current exported nonblank alias; if unavailable refresh source rather than invent it. Omit profile entirely when the requested operation does not need it | Restore selected native values |
| Existing data already matches requested values | Error | select_authority_export | An unnecessary import or duplicate child is planned | Compare only explicit intent and required technical invariants. Preserve omitted data. Return READY_FOR_VERIFICATION; independently verify before declaring no-op | Remove no-change rows from proposed package |
| New minimal authority | Error | | Required root/profile/LEGAL_AUTHORITY usage/tax row is absent, or tax name/number does not match final profile identity | Require XLE_LEGAL_AUTHORITY_PARTY.csv, ORA_XLE_LEGALAUTH_PARTY_PROFILE.csv, ORA_XLE_LEGALAUTH_PARTY_USAGE.csv and ZX_TAX_AUTHORITY_PROFILE.csv rows with the defaults and keys documented in the defaulting resource | Correct documented fields before preview |
| Category addition | Error | resolve_authority_category | Unresolved/inactive code, wrong ClassCategory, duplicate category key or unrequested category removal | Add only absent requested LEGISLATIVE_CATEGORY rows; existing categories remain. Category list means additive intent unless unsupported replacement/removal is explicitly rejected | Add valid absent requested categories only |
| Address or purpose | Error | select_authority_export | More than one new address requested, an additional address/primary reassignment is attempted, selected site belongs to another authority, or a purpose has no selected address parent | Initial support is the sole first address and updates to an existing uniquely selected site. Preserve primary flags and purposes on update; OverallPrimaryFlag must be present for address create | Correct selected keys/first-address flags; no broader primary lifecycle |
| Country/address | Error | resolve_authority_country | New/changed country lacks valid live resolution; country-specific native import rejects address | Preserve literal address and surface native validation. Local format validation does not certify postal geography | User supplies correction; no invented address |
| Explicit clear or lifecycle | Error | | Requested clear is not Mailstop on one selected existing address; deletion, inactivation, number change, category replacement/removal, additional-site creation or one_time Yes-to-No reversal requested | Reject unsupported operation before submission. Blank input is not permission to clear | Only documented Mailstop clear; no destructive fallback |
| Contact, communications or extra CRM input | Error | | Contact/person/relationship, department/job/responsibility, email/phone/URL, address time zone, DFF/enrichment or other unexposed input requested | Return UNSUPPORTED with affected fields. Native contact imports failed; address time zone has no supported address CSV column. Do not substitute similarly named person/phone fields or UI/DB routes | No automatic partial acceptance; user must explicitly narrow a mixed request |
| Every proposed import | Error | select_authority_export | Package includes unrelated existing rows, missing native files/columns, edited XML, unsafe member paths, bad CRC or mismatched target/task | Start from one populated export. Retain all 20 CSV headers and ASM_SETUP_CSV_METADATA.xml byte-for-byte; remove baseline data and add only intended new/changed rows plus required selected parent context. Preserve exact header order, field count, UTF-8 without BOM, full quoting, LF and final LF as researched | Rebuild package from the bound baseline, then revalidate |
| Selected update rows | Error | select_authority_export | User omission became blank, unrequested child rows were copied, or foreign/generated IDs replaced public keys | Start included existing rows from their own same-target native values, apply only requested supported changes, and omit unrequested children. Keep required native parent context. New rows leave all unexposed fields blank | Restore only this authority's selected values; do not clone another authority |
| Batch preview | Error | | Any record is invalid, contradictory, unresolved or missing required context; valid rows would be submitted silently while others fail preflight | Present all row-level issues and stop the batch. A user-approved reduced batch requires a new captured input and preview | Explicitly reviewed subset only; native partial commit remains possible |
| Captured input changes | Error | | Input, environment, baseline/lookup evidence, default date or package differs from the version reviewed | Rebuild and rerun affected validations; Data Loader approval is bound to the exact immutable package and target | New preview through owning workflow |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_authority_identity | All preflight identity checks; rename and verification | Canonical party, exact match cardinality, active status, stable keys, intended child ownership | ora_reference_lookups.md |
| verify_authority_tax_profile | Existing authority and post-import verification | Expected unique tax profile and current native tax type | ora_reference_lookups.md |
| select_authority_export | Every package; CSV-only verification | Exact template, metadata, selected values, alias, child keys and preservation baseline | ora_reference_lookups.md |
| resolve_authority_category | Requested category addition or date validation | Canonical enabled/effective code | ora_reference_lookups.md |
| resolve_authority_country | New address or country change | Enabled non-obsolete country code | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLA.DESIGN | decision | 50 | design_enforcement | changed->MLA.GATE;unchanged->MLA.READY_VERIFY;blocked->MLA.ERROR | MLA.DEFAULTS | stop | Apply all design rules; unchanged means verified current requested state or action=verify; changed means a valid intended change set ready for runbook preparation |
