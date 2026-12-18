# Manage Legal Authorities Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Task and baseline | Owning FSCR workflow confirms project/Run Book, environment, privileges and CSV support, then obtains one populated native task export through shared.setup-export.task-level-export |
| 2 | Identity | Read-only lookup nodes establish exact organization identity, name/number consistency and selected native rows |
| 3 | Conditional references | Resolve country for a new/changed address and enabled legislative categories only when requested; no unrelated ledger, retained earnings, legal entity or jurisdiction prerequisite |
| 4 | Domain readiness | Evaluate this task's dependency rules, defaults and design gates before returning to the runbook for package preparation and core.data-loader approval/import |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| task_support | Available CSV setup task | Yes | Every preflight | Verify | Current effective catalog and live task metadata | verify_authority_task | Avoid wrong task or unsupported import route | Stop on identity/flag mismatch; do not substitute a similarly named task | Verified XLE_MANAGE_LEGAL_AUTHORITIES identity and Y support flags |
| baseline | Native export and selected rows | Yes | Every preflight; verification when required | Verify | Completed same-environment export supplied by shared export | select_authority_export | Establish native headers, parent keys, prior values and preservation baseline | Obtain one populated export; never invent XML or overwrite unrelated rows | Template, selected rows, absent/existing state, alias, dates and public keys |
| identity | Organization party | Yes | All create/update/verify records | Verify | Live CRM organization lookup plus matching export | resolve_authority_identity | A legal authority uses an organization party; a non-authority organization collision is still a collision | New create must be absent; update/verify needs exactly one existing active authority, not an unrelated organization to convert | Canonical name/number, identity result, selected address and usage/classification state |
| tax_profile | Authority profile | Conditional | Existing authority or verification | Verify | Read-only tax profile and selected native tax row | verify_authority_tax_profile | Prevent duplicate or orphan tax profile; detect partial earlier commits | Missing profile is a repair investigation, not silent full recreation | Existing type, profile existence and preservation evidence |
| country | Address territory | Conditional | New address or requested country change | Verify | Current territories reference | resolve_authority_country | Do not invent country/default from test data | Provide a valid country code or unambiguous country name | Canonical Country |
| categories | Legislative classification codes | Conditional | Requested new categories or their effective-date change | Verify | Current LEGISLATIVE_CATEGORY lookup codes | resolve_authority_category | An accepted text label alone does not establish enabled/effective code | Provide active exact code/meaning or correct effective date | Canonical ClassCode list and validity evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Every applicable named lookup completed and its required condition is met; optional absent groups need no lookup | Read-only lookups through declared validation route; no dependent setup creation |
| Blocked | Missing/ambiguous/inactive identity or reference, orphan profile, unresolved export, unsupported task, or missing workflow prerequisites | Stop before package approval/import; report the exact dependency and safe next action |
| Not Applicable | No address/category requested, or unrelated ledger/legal entity/jurisdiction | No lookup or automatic creation for that dependency |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MLA.DEPENDENCIES | decision | 30 | resolve_dependency | satisfied->MLA.DEFAULTS;blocked->MLA.ERROR | MLA.LOOKUPS | stop | Evaluate all applicable dependency states using completed named lookup evidence |
