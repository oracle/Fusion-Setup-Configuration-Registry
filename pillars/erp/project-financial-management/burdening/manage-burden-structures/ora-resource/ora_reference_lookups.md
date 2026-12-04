# Burden Structure Reference Lookups

The owning export/runbook workflow supplies current downloaded FSM artifacts as authoritative sources. Artifact inspection does not submit exports. Live lookups use core.fusion-api.apps-common.lookups after target, identity and privilege preflight. Obtain complete collections before matching; a failed or incomplete read never proves absence.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| inspect_burden_structure_artifacts | Create preparation | Selected target/task, current template and populated task ZIPs, requested name | Completed receipts must bind exact target and PJF_MANAGE_BURDEN_STRUCTURES. Validate safe root members, original metadata, exact four CSV headers, CSV widths, unique keys and parent relationships. Parse all current header rows; exact name must be absent | Native schema/metadata/digests and confirmed new identity; retain complete baseline rows for readback | Missing data blocks; template alone cannot prove absence. Existing or duplicate name holds create; do not upsert |
| resolve_burden_structure_references | Every requested hierarchy | Fresh owning-task exports PJF_MANAGE_BURDEN_COST_BASES, PJF_MANAGE_BURDEN_COST_CODES, PJF_MANAGE_EXPENDITURE_TYPES; exact requested business names, any supplied base-type meaning, and effective date | Match eligible bases by exact CostBase without forcing INDIRECT COST. Derive each matched row's actual CostBaseType and verify it with resolve_burden_base_type. If several active base/type combinations match, ask for the business type choice and resolve that meaning independently; never choose from the manual comparison export. Match code by exact IndCostCode and expenditure by exact ExpenditureTypeName. Require one active parent identity for each. Expenditure names are globally unique; inspect linkage/set rows as relationships to the same parent, not competing named parents, without imposing a business-unit requirement on this global task | Current exact reference rows, independently resolved native base types, effective dates, expenditure linkage/set evidence and parent-identity cardinality findings | Zero or genuinely conflicting parent matches, inactive references, missing receipts or failed exports block; return all affected references. Conflicting expenditure parents are a data-integrity finding, not a supported same-name/different-set choice. Never auto-create prerequisites |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_burden_structure_type | Before defaulting/package | Exact supplied IndStructureTypeMeaning; fixed PJF_BURDEN_STRUCTURE_TYPE; target application date and language | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_BURDEN_STRUCTURE_TYPE/child/lookupCodes through shared lookups; follow every page | LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive and pagination | One exact supported meaning, EnabledFlag Y, date within inclusive nonblank bounds; verify Additive maps A or Precedence maps P | Resolved current meaning/code and complete lookup receipt; CSV uses Meaning | Absence, ambiguity, inactive or failed/incomplete read blocks; do not create/enable lookup codes |
| resolve_burden_base_type | Before dependency readiness for every requested base | Fixed PJF_COST_BASE_TYPE; each independently matched base's stored CostBaseType, optional supplied business type meaning, and target application date | GET /fscmRestApi/resources/11.13.18.05/standardLookups/PJF_COST_BASE_TYPE/child/lookupCodes through shared lookups; follow every page | LookupCode,Meaning,EnabledFlag,StartDateActive,EndDateActive and pagination | One exact stored type code, enabled and effective on application date, including OTHER or a custom code. When a business type meaning was supplied, require one active exact meaning and the same code on the selected base. Preserve the verified native code irrespective of display meaning; do not infer INDIRECT COST | Verified per-base native type, business meaning and activity receipt; native assignment uses the exact matched code | Missing/inactive/ambiguous/failed reads or a conflicting supplied type block. Do not enable a type, change a base or substitute another code |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| ARTIFACTS | Inspect schema and current state; only a completed populated export may establish absence |
| REFERENCES | Resolve structure/base types through the shared read-only capability and all base/code/expenditure identities from their owning-task exports; gather all findings before returning |
| Freshness | All receipts must match selected target/run; obtain new evidence after prerequisite changes or target/date/language change. Recheck name absence before immutable preview; stop on drift |
| Pagination and errors | Follow all pages; classify auth/authz, transport/environment and Fusion API errors separately. No no-match conclusion from first-page or failed reads |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBS.ARTIFACTS | step | 20 | reference_lookup | verified->PJFBS.REFERENCES;issues->PJFBS.ERROR | PJFBS.INPUT | stop | Inspect native template/current export and prove create name absent |
| PJFBS.REFERENCES | step | 30 | reference_lookup | resolved->PJFBS.DEPENDENCIES;issues->PJFBS.ERROR | PJFBS.ARTIFACTS | stop | Resolve all four named reference resolvers; no passing subset may be packaged |
