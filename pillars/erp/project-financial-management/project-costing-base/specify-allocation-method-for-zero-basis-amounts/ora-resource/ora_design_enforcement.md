# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Fix scope | Only application 10036, PJC_ALLOC_METH_BASIS_ZERO, SITE/SITE |
| 2 | Choose disclosed effect | Set chooses existing-row PATCH or confirmed-absence POST; explicit create/update/clear must satisfy its presence condition |
| 3 | Prepare preview | Apply choice/default/null rules and preserve exact before-state; approval is not a prerequisite for preparing a preview |
| 4 | Execute only after approval | Manifest contract owns fresh pre-write comparison, one core request and independent readback |
| 5 | Preserve other state | No row removal, profile/level/lookup edits, unrelated profile values or allocation processing |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any change preflight | Error | resolve_zero_basis_profile | Definition inactive or unexpected seeded lookup validation | Report mismatch; do not execute caller SQL or change definition | Request correction only |
| Any change preflight | Error | verify_zero_basis_site_level | Site not enabled/updatable | Stop; do not alter level flags or switch levels | No automatic fix |
| Nonblank desired method | Error | resolve_zero_basis_method_codes | Requested code is outside allowlist, ambiguous, disabled or inactive | Select an active allowed code; do not substitute one | Consultant choice |
| Create or set on confirmed absence | Error | resolve_zero_basis_site_value | Absence not independently confirmed or another Site row exists | No POST until absence is certain; explicit create never overwrites | Fresh assessment |
| Update/clear | Error | resolve_zero_basis_site_value | Site row absent or ambiguous | Stop; do not silently switch to create | Explicit new intent/preview |
| Existing blank or unrecognized value | Warning | resolve_zero_basis_site_value | No preflight blocker when exact state is readable and desired choice valid | Disclose raw before-state and planned valid replacement/explicit blank | Approved PATCH only |
| Selected create/update/clear | Error | verify_zero_basis_rest_contract | Selected operation, field or required nullability unsupported | Stop; no upsert, another API, loader or UI fallback | Contract correction |
| Set/update/clear with valid presence and current equals desired, including clear of present null | Information | resolve_zero_basis_site_value | No blocker; write would be redundant. Explicit create on an existing row is always blocked before this check | Return verified no-op through assessment without write metadata, approval or request; report capability/activity findings | No change |
| Preparing preview | Information | | Execution approval or post-write evidence not yet available | Produce preview; mark execution pending; do not demand future evidence in preflight | No mutation |
| Immediately before mutation | Error | | Exact current preview approval, active Run Book, required privilege/access or fresh before-state comparison missing | Stop before request; changed facts require a new preview/approval | Complete missing execution gate |
| After mutation response | Error | | Independent matching item readback missing, wrong key/value, or row absent after clear | Report unverified/unknown; no automatic retry or rollback | Read-only reconciliation |
| FSM/CSV import requested | Error | | Matching, null/omission and unrelated-row preservation remain uncertified | Refuse import pending separate certification; do not substitute loader/UI | Authoring/certification required |
| Delete/remove, upsert or unrelated changes requested | Error | | Request removes a row, changes other profile/level/lookup data or processes allocations | Refuse the unsupported effect; explicit blank is only a null-valued row-preserving PATCH | Narrow scope |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_zero_basis_profile | Every run | Fixed identity, activity, expected validation | ora_reference_lookups.md |
| verify_zero_basis_site_level | Every run; write gate only on mutation | Observed Site flags | ora_reference_lookups.md |
| resolve_zero_basis_method_codes | Nonblank method selection; assessment labels/findings | Requested code validity and unambiguous labels | ora_reference_lookups.md |
| resolve_zero_basis_site_value | Assessment, effect selection, pre-write and readback | Presence, exact raw value and item agreement | ora_reference_lookups.md |
| verify_zero_basis_rest_contract | Change preflight | Selected POST/PATCH and field/nullability support | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJCZB.DESIGN | decision | 9 | design_enforcement | pass->PJCZB.VALIDATED;fail->PJCZB.ERROR | PJCZB.READINESS | stop | Evaluate only preflight/preview rules now; execution and post-response rules apply later under the manifest contract |
