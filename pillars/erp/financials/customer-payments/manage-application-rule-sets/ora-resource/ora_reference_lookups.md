# Duplicate detection by rule set name

The header alternate key is RuleSetName across this task. An unfrozen header with no ordinary allocations is still an existing set. Use the same exact names in the request, duplicate receipts and candidate, including punctuation. A positive match stops CREATE even if another field differs.

## Live Lookups

| Rule ID | Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|---|
| ARS.READ_NAMES | find_application_rule_set_names | Before each CREATE preview | Qualified target and candidate names | GET /api/boss/data/objects/ora/erpCore/receivablesSetup/v1/receivablesApplicationRuleSetsView | $fields=ruleSetId,name | Enumerate the complete visible collection with stable ID ordering and compare names locally. A single scan can cover a batch. | Per-key count, ID for a match, source, target, as-of and coverage evidence | Qualified zero clears the key. Any match blocks. An access, freshness, paging, contract or transport failure selects FSM for unresolved keys. |

Use the BOSS adapter in `core.fusion-api.rest-api-client` with the selected target's BOSS scope. Pass raw system query names to the adapter as separate arguments. Use `--query '$fields=ruleSetId,name'`, `--query '$sortBy=ruleSetId:asc'`, `--query '$limit=100'` and `--query '$offset=0'` with a target-supported page size. The public view marks the ID sortable and does not document Name as searchable. Client-side matching avoids interpolating user input or relying on a name predicate. Verify the collection and sorting option on the selected deployment. If it rejects the request, record REST failure and select FSM.

Require a successful JSON collection with an items array and a nonblank name and unique ruleSetId per item. Accept a positive hit immediately. Follow verified continuation metadata, or advance the offset by the actual number of rows until a successful empty page when the target supports offset paging. Require monotonically increasing IDs. Repeated pages, contradictions, limits reached, errors normalized to an empty array, a visibility restriction or a replica behind known writes leave absence unknown. Validate the target, identity, read scope, pagination and freshness before accepting a negative result. Treat ambiguous case or whitespace variants as conflicts for review. A conclusive REST result ends duplicate checking for that key.

The BOSS GET uses the RODS-backed `receivablesApplicationRuleSetsExtract` view. If no feasible BOSS BO/BV read or approved equivalent extract exists on a later release, a documented public ADF collection covering the same identity is the next eligible REST source. Register its exact contract before use. The reviewed 26D Financials ADF inventory has no dedicated application-rule-set setup collection. The published setup BO is distinct from transactional receipt resources. A failed selected REST call goes directly to the declared FSM fallback. [26D setup BO](https://docs.oracle.com/en/cloud/saas/financials/26d/fabof/bo_oraErpCoreReceivablesSetup_ReceivablesApplicationRuleSet.html) · [26D ADF endpoint catalog](https://docs.oracle.com/en/cloud/saas/financials/26d/farfa/toc.htm)

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| verify_application_rule_set_export | Failed or unavailable REST stage for unresolved keys, or post-import reconciliation | Fresh successful current-target task DATA export, process receipt, ZIP fingerprint and scope evidence | Verify task and all three BOs. Count exact RuleSetName on the header. For reconciliation also match both child keys and compare business fields. | Per-key cardinality and selected source, or row differences on readback | One or more matches blocks CREATE. Accept zero only with complete relevant visibility including potential seeded conflicts. Unknown, ambiguous or partial coverage blocks. |
| verify_application_rule_set_package | Before preview | Normalized request, current template, prepared candidate and duplicate receipts | Match task/BO identities, parent links, expected keys, row counts and field values to the package contract in the dependency resource | Target, template and candidate fingerprints and field-level findings | Stop on drift, extra rows, unresolved links, unapproved fields or missing evidence |

The caller delegates a full task export through `shared.setup-export.task-level-export` with `--task-code AR_MANAGE_APPLICATION_RULE_SETS --data` and the selected project. Use no criteria for this contract. This avoids proving a miss from an unverified filter. Process all unresolved names from the same snapshot. Default template mode cannot answer the duplicate question. Retain the process ID, completion status, target/build, scope, visibility and file digest. Scope restrictions and seed-data exclusions can make a valid export incomplete for a proposed name. Positive hits still block. Separate the automatic backup lookup from approval for the immutable CREATE ZIP. [Oracle FSM CSV guidance](https://docs.oracle.com/en/cloud/saas/applications-common/26d/oafsm/export-and-import-csv-file-packages.html)

## Source verification

The reviewed v1 API registration maps receivablesApplicationRuleSetsView to ReceivablesApplicationRuleSet and its extract view. The module registration declares the ora/erpCore/receivablesSetup path segments. The view declares list operations over RODS and exposes ruleSetId and name. The BOSS collection contract defines the dollar-prefixed pagination, projection and sorting options. [Oracle collection parameters](https://docs.oracle.com/en/cloud/saas/applications-common/26d/farca/op-https-servername-api-boss-data-objects-ora-commonappsinfra-objects-v1-setidsets-get.html)

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ARS.READ_NAMES | decision | 40 | reference_lookup | empty->ARS.PACKAGE;existing->ARS.ERROR;failure->ARS.FSM_NAMES | ARS.DESIGN | continue | Execute find_application_rule_set_names and preserve all per-key decisions |
| ARS.FSM_NAMES | decision | 50 | evaluate_result | empty->ARS.PACKAGE;existing->ARS.ERROR;unknown->ARS.ERROR | none | stop | After the primary failure outcome evaluate verify_application_rule_set_export on the caller's current data export |
