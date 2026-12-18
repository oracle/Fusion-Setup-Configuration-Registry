# Time Rule Templates Dependency Readiness

Source: Supplied Time Rule Templates ASM_SETUP_CSV_METADATA.xml, the CSV template reports, the task metadata declaring CSV export and import support, and the user-required end-to-end FSM CSV import route through core.data-loader.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Current Time Rule Templates export | Refresh and read the parent, input, usage, and applicable translation CSV objects before matching |
| 2 | Candidate discovery and suitability | Extract distinct associated formulas from requirement-matching template graphs, verify their logic and retain explicit source constraints; if no suitable result, directly verify the supplied formula |
| 3 | Verified Fast Formula | Resolve one eligible, effective, compiled-valid formula and inspect its current source and applicable called dependencies through the owning Fast Formulas skill |
| 4 | Resolved template configuration | Resolve parameter/output/header semantics, provenance, control applicability and focused business choices before compatibility matching and package generation |
| 5 | Fresh package contract | Use the fresh export for exact object headers and `ASM_SETUP_CSV_METADATA.xml`; prepare create rows from normalized intent and update rows from the verified current graph plus the explicit change set |
| 6 | ORA_HWM_RULE_TMPLT parent | Prepare the parent before inputs, usages, or translations |
| 7 | ORA_HWM_RULE_TMPLT_INPUT children | Prepare ordered input rows for their exact template parent |
| 8 | ORA_HWM_RULE_TMPLT_USAGE children | Prepare ordered usage rows for their exact template parent |
| 9 | Translation children | Prepare only applicable translation rows after their parent path exists |
| 10 | Data Loader validation and preview | Build one minimal immutable FSM CSV ZIP, validate TaskCode ORA_HWM_MANAGE_RULE_TEMPLATES through core.data-loader, and display the exact archive SHA-256 and create or update operation |
| 11 | Complete Summary | Generate the business-only Complete Summary and Defaults Applied details from verified values and defaults actually applied; omit blank, null, unused, metadata-only, and technical package values |
| 12 | Validated package link | Display a clickable link to the exact validated FSM ZIP outside the business summary |
| 13 | Explicit import approval | Bind approval to the exact proposal, dependent Time Rule relationship when supplied, target environment, immutable archive SHA-256, and core.data-loader preview |
| 14 | Data Loader import | Route the approved archive through core.data-loader for upload, initiation, monitoring, and terminal-result retrieval; do not call a direct FSM import adapter or invent a direct REST write |
| 15 | Import verification | Refresh the authoritative export and verify the approved parent, inputs, usages, and applicable translations before releasing the template for Time Rule use |



## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TIMETMPLT.CURRENT_EXPORT | Current Time Rule Templates export with complete verified usable graphs under Export Usability with Isolated Omissions | Yes | Before every compatibility lookup | Lookup | User-authorized current setup-task export | find_compatible_time_rule_template | Matching must use authoritative current functional configuration | Obtain parent, child, and applicable translation CSV objects together; qualify diagnosed isolated omissions under ora_input_validation.md and disclose limited coverage | Match category, TemplateName, formula, inputs, outputs, behavior differences |
| TIMETMPLT.SCHEMA_CONTRACT | Current CSV schema and metadata contract | Yes | When preparing a package | Verify | Fresh Time Rule Templates export | read_template_schema_contract | A prepared package can omit supported fields or alter explicit blank, zero, or null literals without a current schema contract | Use current headers and unchanged metadata; prepare create rows from normalized intent and update rows from the verified graph and explicit change set, then validate row width and links | Fresh export identity; headers; metadata identity; field-state validation evidence |
| TIMETMPLT.BATCH_ORDER | Parent and child CSV processing order | Yes | When preparing a CSV package | Satisfied | Supplied ASM_SETUP_CSV_METADATA.xml |  | The metadata defines the parent and translation node at sequence 1, inputs at sequence 2, and usages at sequence 4 in the TimeRuleTemplate batch | Preserve parent-before-child order and exact alternate-key paths | ORA_HWM_RULE_TMPLT, ORA_HWM_RULE_TMPLT_INPUT, ORA_HWM_RULE_TMPLT_USAGE, applicable translations |
| TIMETMPLT.CREATE_OR_UPDATE | Approved Time Rule Template FSM import and refreshed-export verification | Conditional | A user-confirmed exact-match create, no fully compatible template, or an existing template update is requested | Import with Approval | Exact proposal, immutable BOM-free CSV ZIP, validated business-only Complete Summary and Defaults Applied details, task metadata declaring CSV import support, and core.data-loader |  | Creates and updates are setup-data CSV imports and must be verified before a dependent Time Rule can use the result | Validate the package through core.data-loader, generate the business-only summary, link the immutable archive, approve its preview, submit it once through Data Loader, and stop if import or verification fails | Verified TemplateName, RuleTmpltsId when exported, normalized template behavior, business summary, archive SHA-256, process result, verification evidence |
| TIMETMPLT.FINAL_COMPLETION | Task-authorized asynchronous status monitoring and read-back verification | Yes | An approved Time Rule Templates create, update, import, load, or documented dependent submission is accepted | Verify | Accepted request identity, approved immutable artifact, core.data-loader status route, authoritative Time Rule Templates export, and active workflow context | monitor_and_verify_approved_async_time_rule_template_request | Submission acceptance alone is not final success | Immediately issue the initial task-authorized status request; while the status is In progress or not yet available, issue follow-up status requests. On documented terminal success, read back and verify supported approved template values, label only defaults as Default, and present standalone results when no one active documented parent exists. When exactly one active documented parent establishes this task as a prerequisite, retain its identity and safe resume stage, state that the prerequisite is verified and ready to resume it, and ask “Would you like to resume {parent workflow}?” Return `resume_requested` only after confirmation. | Accepted request ID, terminal status, read-back evidence, verified values, defaulted values, parent identity and safe resume stage when applicable, mismatch or failure evidence |
| TIMETMPLT.FSM_IMPORT_ROUTE | Mandatory FSM CSV import route | Yes | Before every live create or update | Ready | core.data-loader, immutable validated Time Rule Templates CSV ZIP, and exact import approval |  | A direct REST create or update endpoint is not required when the supported FSM CSV route is available | Do not upload or initiate until the exact core.data-loader preview is approved; never invoke the FSM adapter directly | TaskCode=ORA_HWM_MANAGE_RULE_TEMPLATES, archive path, SHA-256, task-validation envelope, import result, verification evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Exact matches disclosed | One or more verified templates support every applicable requested characteristic | Show every candidate and ask whether the user still wants a new template |
| Confirmed exact-match create | The user confirms a new template after disclosure | Build the normalized requested configuration against the fresh schema, validate the immutable archive, then require exact import approval |
| Partial match | At least one applicable characteristic is missing, conflicting, or unverified | Lookup complete; automatic reuse blocked |
| No match | No fully compatible template exists | Proposal and FSM CSV package may be prepared; import waits for exact core.data-loader preview approval |
| Lookup failure | The authoritative export cannot be read or normalized | No selection, proposal import, or creation is allowed |
| Blocked | Data Loader route, package validation, immutable preview approval, import result, or refreshed-export verification is missing | No live create or update and no dependent Time Rule use is allowed |
| Final completion monitoring | An approved asynchronous request is In progress or not yet available | Continue task-authorized status requests until a documented terminal status; do not request separate user status authorization or submit again |
| Parent context required | Parent contexts are multiple, conflicting, stale, incomplete, or undocumented | Stop and ask the user to identify the intended workflow; do not infer a handoff |

## Discovery Before Direct Formula Resolution

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TIMETMPLT.DISCOVERY_BASELINE | Current verified usable template graphs and candidate formula associations | Yes | New template requests before creation validation | Lookup | Authoritative Time Rule Templates export through the existing shared task export workflow | find_template_formula_candidates | Business requirements can reveal existing formulas without a user knowing their names | Search supplied facts first; reuse a current baseline when valid, and stop on export failure | template_discovery_result, distinct formulas, evidence and fingerprints |
| TIMETMPLT.DISCOVERED_FORMULAS | Verified candidate formula suitability | Conditional | Export search finds candidates | Lookup | Owning Fast Formulas current identity/content contracts and supplied business requirement | verify_template_formula_candidates | Template associations suggest formulas but do not establish correct logic or saved-template fit | Verify candidate logic before recommendation; distinguish known mismatch, unknown and lookup failure | Per-formula suitability and source-template fit |

A verified formula discovered from a differently configured template can support a new template. A successful no-candidate/no-suitable result leads to direct verification of the supplied formula; it does not prove Fusion has no suitable formula. Without a supplied fallback, request a formula or offer the owning workflow. Keep these discovery checks in this task; do not add a second export client, evaluator service, approval or import path.

## Fast Formula Dependency and Resume Contract

The Fast Formula is a mandatory prerequisite of a Time Rule Template. The Time Rule task is not a prerequisite of standalone template creation. Use the owning Fast Formulas skill for identity/type/content reads and for any separately authorized creation, correction or compilation; do not build a FastFormula HDL package inside this template task.

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| TIMETMPLT.FAST_FORMULA | Eligible effective compiled-valid Fast Formula | Yes | Before every template create or update proposal | Lookup | Owning Fast Formulas current target and type resolution | resolve_template_fast_formula | Formula identity, type or scope cannot be inferred from a name or template association alone | Resolve the named formula; for a missing or invalid formula offer the owning workflow rather than silently substitute or stop without a recovery path | Verified identity, type, scope, effective dates, compilation and missing dependency evidence |
| TIMETMPLT.FORMULA_CONTRACT | Current source-backed formula field contract and called dependencies | Yes | Before configuration suggestions | Lookup | Owning persisted-content action and current authorized template schema and documentation | inspect_template_formula_contract | One formula can support differently configured templates; runtime inputs and optional choices must not be mistaken for mandatory rule parameters | Inspect current source, then resolve the template configuration with evidence and focused user choices | formula_field_contract and content/schema fingerprints |
| TIMETMPLT.RESOLVED_CONFIGURATION | Supported field-level template configuration | Yes | Before matching or package generation | Verify | Normalized local request, formula_field_contract, verified provider values, documented defaults and focused decisions | | Prevent silent Required flags, trigger choices, value sets and additional outputs | Resolve each relevant field and disclose proposed choices; preserve supported update values | template_configuration_resolution with values, provenance, reason, applicability and confirmation state |

| Dependency Result | Task Outcome | Required Action |
|---|---|---|
| One eligible effective compiled-valid formula | resolved | Read its current contract and continue |
| No exact accessible effective formula | missing | Preserve lookup evidence, explain scope/effective-date limitations and offer the owning Fast Formulas workflow; do not claim global nonexistence |
| Missing formula identity with no supported owning search | needs_identity | Ask for a source formula or distinguishing scope; do not manufacture a lookup or report nonexistent |
| Multiple effective identities or scopes | ambiguous | Show distinguishing type, scope and dates and ask for one focused selection; never select the first row |
| Unsupported formula type or effective coverage | incompatible | Explain incompatibility and offer selection or an explicitly requested owning-workflow correction; do not coerce formula type |
| Formula or called dependency not compiled-valid | uncompiled or dependency_not_ready | Offer owning-workflow diagnosis/compilation with its own exact-operation approval; template approval does not approve formula mutation |
| Auth, transport or failed lookup | lookup_failure | Classify and preserve the failure; do not convert it into missing or create a substitute |

At FORMULA_HANDOFF_REQUIRED, return a recovery offer and the owning skill path. Preserve the template name, normalized request, environment, formula intent/scope/effective context, missing reason, evidence refs, request fingerprint and safe resume stage TIMETMPLT.RESOLVE_FORMULA in the existing blueprint and skill-run record. A terminal does not execute another task. The project router handles a confirmed handoff; formula changes follow the owning skill's approval gates.

On user-requested continuation after the owning task returns verified completion, re-enter this task at SEARCH_CANDIDATES on a fresh run, retain current unchanged baseline/selection evidence, refresh the changed formula evidence and re-resolve the prerequisite before consuming it. The saved RESOLVE_FORMULA checkpoint identifies the pending dependency, not a bypass of the graph entrypoint. Preserve unchanged intent and confirmed choices, but invalidate formula-dependent bindings on changed fingerprints. A submitted or uncertain template import must be reconciled through its existing execution workflow before any new package or submission. Never treat a generated source file or accepted compile/import request as a verified dependency.

Framework validation, immutable preview approval, upload and initiation remain owned by core.data-loader and Task Hook. These dependency and field-resolution nodes contribute task checks, not a parallel approval or loader. Follow the provider's initiation-response and monitoring boundaries; retain pending verification context for a permitted continuation. Do not claim verified template completion from initiation alone.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TIMETMPLT.CREATE_DEPENDENCY | step | 14 | resolve_dependency | ready->TIMETMPLT.COMPLETE_SUMMARY;blocked->TIMETMPLT.DEPENDENCY_ERROR | TIMETMPLT.PROPOSAL_GATE | stop | A complete create or update proposal exists and its immutable FSM CSV ZIP must be validated and previewed through core.data-loader |
