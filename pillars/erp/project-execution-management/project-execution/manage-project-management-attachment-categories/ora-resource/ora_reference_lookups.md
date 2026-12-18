# Attachment category reference lookups

Use core.fusion-api.rest-api-client through its standard adapter for ApplCore reads and its BOSS adapter for taxonomy. Use a successful exact same-target pair read to qualify the anchor before interpreting a category-code error.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_project_management_module | Creation or module eligibility verification | Exact moduleType APPLICATION and moduleKey PJT | GET /api/boss/data/objects/ora/commonAppsInfra/objects/v1/taxonomyNodes; exact filter; exhaust pagination | moduleGUID,moduleName,userModuleName,moduleType,moduleKey,productLine,seedDataAllowedFlag,usageType,alternativeId | Exactly one; APPLICATION/PJT; productLine 1; seedDataAllowedFlag true; usageType INSTALLED | ModuleId from moduleGUID; use the same application row to verify_native_category_application | Zero, multiple, incomplete pages or failed read block |
| verify_category_entity_identity | Before create/update or explicit pair addition | Requested CategoryName and EntityName; independently verified anchor category/entity | GET /fscmRestApi/applcoreApi/v1/attachCategory/e/{entityName}/c/{categoryName}; URL-encode each segment | EntityName,CategoryId,CategoryName,UserName,ModuleId; exact HTTP/error detail | Anchor pair must return 200 exact keys. Probe requested category with verified entity; probe requested entity with verified category. 200 establishes pair. Sole FND:::FND_ATT_CATSVC_INPUT_ERR detail Invalid Category Name establishes only category absence with verified entity; sole Invalid Entity Name establishes entity absence with verified category. 404 empty object means absent pair only after both objects independently validated | Exact category/entity identities; target CategoryId if exposed; pair existence; qualified category absence | Entity absence, mixed/malformed errors, auth failures, wrong-route 404 and unreadable results block; no inference of global UserName uniqueness |

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_native_category_application | Before every category create | Exact target APPLICATION/PJT taxonomy row | Require one eligible APPLICATION/PJT row with moduleName PJT, productLine 1 and alternativeId 10042. Accept the integer or its exact decimal string; a supplied ApplicationId must agree | Registered ApplicationId 10042 and target registry evidence | Missing, ambiguous, invalid, wrong-target or conflicting registry evidence blocks preparation |
| inspect_native_category_baseline | Before preview and after terminal execution | Named fresh completed native category/mapping exports supplied by the owning task-export workflow, with target/task/process provenance | Exact CategoryName and CategoryName+EntityName; reject duplicates; inspect known UserName conflicts; compare requested fields and complete affected pair set; exports may omit seeded definitions | UserName,Description,ApplicationId,ModuleId,available audit protection; baseline and post-state; unrelated pair preservation | Missing definition of a known existing category blocks update as protection-unknown; export absence alone never proves global absence or UserName uniqueness |

## Registered category application and module

Resolve the eligible exact `APPLICATION/PJT` row on the current target.
Fusion's `FND_APPLICATION` and `FND_APPLICATION_VL` views map
`FND_APPL_TAXONOMY.ALTERNATIVE_ID` to `APPLICATION_ID` for application modules
in product line 1. The BOSS field is `alternativeId`. Verify the registered
`PJT` ID `10042` and write it explicitly in `FND_APP_ATTACHMENT_CATEGORY.csv`
for every create. Obtain `ModuleId` from the eligible module's `moduleGUID`.
Retain the target, application keys, application number and module GUID.
Category exports establish baseline and saved state; they can contain categories
with different stored application IDs.

## Category and association evidence

Keep a fresh completed unfiltered export and a native template for this task.
Verify the new category code and any requested entity or association through
the declared exact reader. If the task export lacks a usable anchor, a same-target
`FND_MANAGE_ATTACHMENT_CATEGORIES` export can supply a candidate pair. When
exports omit seed rows, `MISC` / `CE_STATEMENT_HEADERS` is a shipped candidate.
Qualify either candidate by an exact same-target pair read returning HTTP 200
with matching keys. Use the anchor for the identity check only. A definition-only
request adds no associations.

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Definition and exact-reader disagreement | Stop; do not overwrite an unseen category or infer absence from scoped exports |
| Pagination or access filtering | Exhaust declared required pages; collection offset >=0 and limit 1..100 default 25; action READ/UPDATE/DELETE is a security-filtered read, not mutation or global inventory |
| Freshness and concurrent revision | Re-read affected state before final source preparation; revise changed proposals; no atomic compare/write guarantee |
| Application selection | For each create serialize registered PJT ApplicationId 10042 after verifying the target application row. For a permitted existing-category update preserve its exact exported ApplicationId. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PCAC.LOOKUPS | step | 20 | reference_lookup | passed->PCAC.DEPENDENCIES;failed->RETURN_ISSUES | PCAC.INPUT | stop | Every request |
