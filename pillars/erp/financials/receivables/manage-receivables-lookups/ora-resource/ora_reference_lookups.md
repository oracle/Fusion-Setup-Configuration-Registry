# Resolve parent, set and duplicate evidence

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- | --- | --- |
| resolve_receivables_parent | Initial target identity check when exact parent evidence is unavailable | Exact LookupType and optional ViewApplicationId | GET /fscmRestApi/resources/11.13.18.05/genericLookups | LookupType, ViewApplicationId, ApplicationId, ApplicationShortName, ModuleId, CustomizationLevel and links | Use the exact finder when view is known. Otherwise use documented queryable LookupType, then page and filter exact type locally. Verify Receivables taxonomy and current UI permissions. | Exact type, view, eligibility, parent link and provenance | Resolve available exact task export or current authorized task evidence. Stop on ambiguity or unresolved eligibility. |
| resolve_receivables_reference_set | For each selected parent view and requested data set | Set name or SetCode | GET /fscmRestApi/resources/11.13.18.05/setIdSets | SetId, SetCode and SetName | Page or use a documented exact SetCode finder. Verify the set is available in the current parent view. | Exact SetId, SetCode and set eligibility | Ask the user to select one exact eligible set or obtain authoritative target evidence. |
| find_receivables_code_adf | BOSS unavailable or infeasible before execution | Target, bound parent and canonical sets | GET /fscmRestApi/resources/11.13.18.05/genericLookups/{genericLookups_Id}/child/lookupCodes and the relevant service-returned lookupsDFF links | LookupType, LookupCode, ViewApplicationId, Meaning, SetId where exposed and returned links | Page every eligible row, without active or enabled filters. Resolve set identity and compare exact code and meaning within type, view and set. | Code and meaning collision or qualified absence per row | Failed, filtered, ambiguous or incomplete evidence selects current FSM data export. |

Use [Core Apps Common Lookups](../../../../../../core/fusion-api/apps-common/lookups/SKILL.md)
and its [shared REST client](../../../../../../core/fusion-api/rest-api-client/SKILL.md).
Bind the selected HTTPS origin, principal, task and language to every result.
For ADF, `LookupTypeFinder` accepts LookupType and ViewApplicationId on the
documented collection. Use the target describe when queryability or fields
differ. Follow service-returned opaque parent and child links on the same
validated origin and collection, and verify context on each response. Use
positive limits and advancing offsets until `hasMore` is false. The code child
can omit the set dimension. An authoritative child DFF identity can supply
SetId when exposed, even if there are no configured DFF values. Treat an
unqualified row, denied permission or incomplete page as a coverage gap. Retain
disabled, future, expired and seeded rows in the duplicate population. Compare
meaning in the language of the proposed source row. [Oracle Generic Lookups](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/api-generic-lookups.html) [Oracle Generic Lookups collection](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-servername-fscmrestapi-resources-11.13.18.05-genericlookups-get.html) [Oracle Reference Data Sets](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-http-servername-fscmrestapi-resources-11.13.18.05-setidsets-get.html)

## Duplicate source selection

1. Prefer a documented and authorized BOSS collection GET through the [Core BOSS REST route](../../../../../../core/fusion-api/rest-api-client/references/boss-rest-api.md), or a current extract from an eligible RODS-enabled BO or BV when GET is infeasible at selection. Perform either read during task preparation. Qualify the provider for the exact type, view, set, code, meaning and language, including inactive, disabled and seeded rows. Use its documented filtering and complete paging. Retain per-key outcomes with method, time, scope, target and actor. The Task Hook evaluates this evidence for the exact prepared rows.
2. ALM maintenance-2610 exposes a Receivables receipt-creation-method list extension on ERPLookupCode. It is restricted to one type, view 222 and enabled rows and cannot clear a general key. Consider the public Core Common Apps Infrastructure collection `GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/setEnabledLookupCodes` only where authorized metadata proves it covers the exact selected view and all required dimensions. Use the collection rather than its enabled-only LOV. A BOSS class, reference, exposed LOV or unverified RODS view alone cannot establish that contract. Select the public Generic Lookups ADF read when no qualified BOSS source exists. [Oracle Set-Enabled BOSS collection](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-setenabledlookupcodes-get.html)
3. A failure or incomplete result from the selected API routes unresolved rows to a fresh exact-task FSM data export. Keep any already confirmed conflicts. A completed export only establishes absence within its covered population. The task uses the Financials lookup migration service, whose export can omit seeded or unmodified records and filter by task setup scope. A missing parent or entry in such an export is inconclusive. Resolve gaps from a current authoritative complete target observation, such as an operator-provided task grid inspection of the exact type, view, set and language that includes seeded and inactive rows. If coverage cannot be proved, block creation. [Oracle CSV export and import](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
| --- | --- | --- | --- | --- | --- |
| find_receivables_code_export | Selected API failed, was unavailable or could not clear all proposed rows | Current task data export and its target and process receipt | Read the full code CSV and selected-language rows for the same LookupType, ViewApplicationId and SetCode. Compare both exact keys. Qualify coverage, including seeded and inactive rows. | Collision or qualified absence, coverage, digest and current target evidence | Positive match blocks. An inconclusive zero requires qualified additional target evidence or blocks creation. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
| --- | --- | --- | --- | --- | --- | --- | --- |
| ARLOOK.CONTEXT | decision | 30 | reference_lookup | resolved->ARLOOK.BOSS;blocked->ARLOOK.ERROR | ARLOOK.INPUT | stop | Resolve a unique existing Receivables parent and each eligible exact set |
| ARLOOK.BOSS | decision | 40 | evaluate_result | clear->ARLOOK.DESIGN;collision->ARLOOK.ERROR;unavailable->ARLOOK.ADF;inconclusive->ARLOOK.EXPORT | ARLOOK.CONTEXT | continue | Qualify BOSS GET or eligible RODS before selecting a duplicate provider |
| ARLOOK.ADF | decision | 50 | reference_lookup | clear->ARLOOK.DESIGN;collision->ARLOOK.ERROR;inconclusive->ARLOOK.EXPORT | ARLOOK.BOSS | continue | Evaluate the public ADF provider for all unresolved code and meaning keys |
| ARLOOK.EXPORT | decision | 60 | evaluate_result | clear->ARLOOK.DESIGN;collision->ARLOOK.ERROR;unknown->ARLOOK.ERROR | none | stop | Evaluate the fresh task data export and resolve any visibility gaps |
