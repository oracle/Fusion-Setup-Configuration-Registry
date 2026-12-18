# Journal Reversal Criteria Sets Reference Lookups

Lookup authority is the selected target. Use core.fusion-api.rest-api-client and its approved BOSS OAuth context. These are read-only GET contracts; they never authorize a write. Relative paths resolve against the selected environment, not a fixed tenant. Keep private metadata, responses, identities and request receipts in the active project.

## Local Lookups

| Resolver | Runs When | Source Values | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|
| resolve_criteria_set | Create duplicate check; every update/check; post-import comparison | Complete current native task export delivered through shared.setup-export.task-level-export for the selected target/task, plus exact requested CriteriaSetName; completed exact Name Query By Example receipt when supplied | Verify export provenance, completed scope, metadata/header compatibility and exact name equality. A partial UI page or the authoring reference ZIP is not a current baseline. Require absence for create or exactly one parent and every linked child for update. Match children by resolved category identity; reject duplicates/orphans | Present/absent/ambiguous identity, exact parent and complete children; retained editable values and opaque DFF. Numeric IDs remain FSM-owned | Missing update, create collision, ambiguous name or incomplete/failed retrieval blocks. Zero proves absence only with complete successful scope-appropriate evidence |

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_journal_category_key | Category input/default initialization, child comparison or exact name/key revalidation | Explicit native category key and/or displayed Category name; current target metadata | /api/boss/data/objects/ora/erpCore/accountingSetup/v1/journalCategories | jeCategoryName,jeCategoryKey,userJeCategoryName | GET with explicit $fields for all three; $filter=jeCategoryKey='<escaped key>' or userJeCategoryName='<escaped name>'. If both supplied, AND both and require one exact coherent match. Escape embedded single quotes by doubling, then let the core client encode query values once. Preserve exact strings/case/whitespace. Full inventory uses $sortBy=jeCategoryName:asc, $limit=100 and $offset=0,100,... until hasMore=false; detect duplicate/missing identities and unstable pages | jeCategoryKey -> FSM JeCategoryKey; jeCategoryName -> internal GL_JE_CATEGORIES_B.JE_CATEGORY_NAME and resolved GL_AUTOREVERSE_OPTIONS.JE_CATEGORY_NAME; userJeCategoryName -> displayed Category | Zero/many matches, conflicting selectors, absent identity fields, incomplete pages or unavailable metadata block. Never infer key from display/internal name or convert numeric-looking names |
| resolve_reversal_method | Supplied or defaulted method | Exact approved code or unique business meaning; AUTOREVERSE_METHOD_CODE | /api/boss/data/objects/ora/erpCore/commonObjects/v1/lookupLists?lookupType=AUTOREVERSE_METHOD_CODE | lookupType,lookupCode,meaning,enabledFlag,startDateActive,endDateActive,lookupCategoryId | Apply ERP code protocol below; expected source codes S and C | Exact native MethodCode and meaning | Unknown/ambiguous/disabled or wrong type/category blocks |
| resolve_reversal_period | Supplied or defaulted period | Exact approved code or unique business meaning; AUTOREVERSE_REVERSAL_PERIOD | /api/boss/data/objects/ora/erpCore/commonObjects/v1/lookupLists?lookupType=AUTOREVERSE_REVERSAL_PERIOD | lookupType,lookupCode,meaning,enabledFlag,startDateActive,endDateActive,lookupCategoryId | Apply ERP code protocol below; NO_DEFAULT,SAME_PERIOD,NEXT_PERIOD,NEXT_NON_ADJ_PERIOD,NEXT_DAY,SAME_DAY | Exact native ReversalPeriodCode and meaning | Unknown/ambiguous/disabled or wrong type/category blocks |
| resolve_reversal_date | Nonblank requested or derived date rule | Exact approved code or unique business meaning; AUTOREVERSE_DATE_RULE | /api/boss/data/objects/ora/erpCore/commonObjects/v1/lookupLists?lookupType=AUTOREVERSE_DATE_RULE | lookupType,lookupCode,meaning,enabledFlag,startDateActive,endDateActive,lookupCategoryId | Apply ERP code protocol below; FIRST_DAY,NEXT_DAY,LAST_DAY. Lookup eligibility alone does not establish period/date compatibility | Exact native ReversalDateCode and meaning | Unknown/ambiguous/disabled or wrong type/category blocks; blank native date does not need an invented code |
| resolve_automatic_reversal | Supplied or defaulted Automatic Reversal Option | Exact approved code or unique meaning; GL_AUTOREV_REV_OPTIONS | /api/boss/data/objects/ora/erpCore/commonObjects/v1/lookupLists?lookupType=GL_AUTOREV_REV_OPTIONS | lookupType,lookupCode,meaning,enabledFlag,startDateActive,endDateActive,lookupCategoryId | Apply ERP code protocol below; N=None,R=Reverse Automatically,P=Reverse and Post Automatically | AutorevUIFlag; native derivation of the two stored flags remains in defaulting rules | Unknown/ambiguous/disabled or wrong type/category blocks |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Target/schema readiness | Requalify the module/resource $openapi contract and actual GET authorization when the target changes. The direct category resource was live-verified but metadata publishFlag=false: this is no public quarterly compatibility guarantee. Missing access/schema blocks the dependent operation, not a reason to guess another BOSS path |
| ERP code protocol | Send the exact lookupType query through the core client. Follow returned pagination to hasMore=false, require lookupType plus lookupCategoryId=101 plus lookupCode, one exact match and enabledFlag=true. Retain returned date bounds exactly and apply explicit active bounds when relevant; do not repair unusual returned dates. A successful empty response is not permission to substitute another namespace or hardcode eligibility |
| Identity and locale | Codes and native keys remain exact; a supplied meaning/display label must match uniquely in the selected response language. Revalidate an explicit choice. ADF journalCategoriesLOV exposes display/internal identities but omits the separate native key and is not a key derivation fallback |
| Bounded failures | Core owns transport, timeouts and credential refresh. One permitted cached-token refresh is not an unbounded retry. No authentication/token relay is implemented here; OAuth success does not establish another named account's identity |
| Complete evidence | Retain method, relative path, projection, query, response coverage, counts, hasMore, capture time, source digest and selected identities in project evidence. Failed/incomplete retrieval is inconclusive, never absence |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JRC.LOOKUPS | decision | 20 | reference_lookup | valid->JRC.DEPENDENCIES;invalid->JRC.RETURN_ISSUES | JRC.INPUT | stop | Resolve only applicable rows; use the current export artifact for definition identity and BOSS GETs for category/code authority |

## Evidence Boundary

REST-only category-key inventory, complete pagination, exact-key/display selection, missing/conflicting selectors and reconciliation to the reference export passed in development. Those tests establish the three-identity mapping, not create/update import behavior. Code inventory GETs also passed. Fresh runtime evidence remains mandatory; tenant inventories and tested values are not reusable defaults. Reversal-options view expansion of native category key/display fields was rejected with HTTP 400 and is not a fallback.
