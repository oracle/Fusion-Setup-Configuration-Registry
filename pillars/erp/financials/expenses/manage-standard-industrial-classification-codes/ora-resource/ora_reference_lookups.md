# SIC Reference Lookups

Evidence: ../references/source-notes.md and ../references/field-contracts.json. Scope: code maintenance within the existing EXM_SIC_CODE type. Reference reads use core.fusion-api.rest-api-client; writes use the active Run Book and core.data-loader.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_sic_reference_context | Before candidate generation | Fresh complete selected-environment type, set and code GET results; input code/set and exact template/current hashes | One exact EXM_SIC_CODE type/view; one exact SetCode or unique SetName; complete pagination; bind embedded code DFF identities to type/code/view/set; require requested operation consistent with existence | Canonical ViewApplicationId and SetCode, verified SetId context, complete matching code population | Missing type/set or ambiguous matches block. Zero code matches qualifies create only after complete collection and identity verification; empty FSM export alone never proves absence. |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| find_sic_lookup_type | Reference gathering selected by active workflow | LookupType=EXM_SIC_CODE | GET /fscmRestApi/resources/11.13.18.05/genericLookups; q=LookupType='EXM_SIC_CODE'; paginate limit/offset | LookupType, ViewApplicationId, Meaning, Description, ModuleId, CustomizationLevel, returned links | Exact unique type; all pages; target origin only | Existing type/view/module context | Missing existing type blocks; multiple views require explicit context |
| find_sic_reference_sets | Reference gathering selected by active workflow | User SetCode or SetName | GET /fscmRestApi/resources/11.13.18.05/setIdSets; paginate limit/offset | SetCode, SetId, SetName | Exact code, otherwise exact unique display-name match; never infer COMMON or zero | Canonical set code and ID | Zero or multiple matches block; no dependency creation |
| find_sic_lookup_codes | Type identity resolved | Exact returned same-origin lookupCodes child link | GET returned genericLookups lookupCodes collection; expand=lookupsDFF; paginate limit/offset | LookupCode, Meaning, Description, EnabledFlag, dates, DisplaySequence, Tag, lookupsDFF identity | Complete collection; each DFF identity matches parent code/type/view, exactly one set ID; handle links or @context.links; reject missing/truncated identity expansions | Complete selected-type code population including seeded entries | Ambiguous identity or incomplete collection blocks; zero collection is valid only after all pages verified |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Transport | Core owns OAuth and GET transport. Use REST-Framework-Version=9, selected HTTPS origin only, returned links only, no dependency query parameter, no direct SQL. Separate unavailable service from successful zero/multiple matches. |
| Evidence freshness | Gather immediately before candidate preparation; bind selected environment and package hashes; invalidate evidence on context/input change. |
| Importer fallback | Source confirms exact SetCode to SetId mapping; missing match may skip a row with warning. This is not permission to submit unresolved identity. Inspect warnings and verify target state after accepted execution. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SIC.REFERENCES | step | 20 | reference_lookup | resolved->SIC.DEPENDENCIES;unresolved->SIC.ERROR | SIC.INPUT | stop | Before create/update preparation |

Sources: appsLookupServiceAMImpl importData, SetIdLookupVO, LookupGenericEO; Oracle Common Features REST 26D genericLookups collection/item and setIdSets GET. 26D was the latest accessible topic on 2026-11-10; 27A was not available. Verify returned runtime shape.
