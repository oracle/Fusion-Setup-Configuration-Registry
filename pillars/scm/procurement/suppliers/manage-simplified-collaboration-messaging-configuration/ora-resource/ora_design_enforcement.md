# Design Enforcement

## Active Workflow and Historical Reference

Use the task's [Supported Execution Route](../SKILL.md#supported-execution-route)
and [FSM-Only Route Enforcement](ora_input_validation.md#fsm-only-route-enforcement)
for current setup work. Retained REST-write and operator-setup descriptions are
grouped in [Historical Setup Reference](#historical-setup-reference) below;
they are not selectable preparation, approval, dispatch, retry or browser-save
instructions. Missing native FSM coverage remains a specific blocker.
Declared read-only lookups and historical-result verification retain their
existing scopes. The separately selected Customer Acceptance workflow retains
its own execution and approval contract.

## Source

- Oracle readiness: Streamline the Import and Export of Messaging Setup Data, 26C, https://docs.oracle.com/en/cloud/saas/readiness/scm/26c/sccv26c/26C-sccv-wn-f46531.htm
- Oracle readiness: Redwood: Simplify Configuration and Processing for B2B Messaging, 25C, https://docs.oracle.com/en/cloud/saas/readiness/scm/25c/sccv25c/25C-sccv-wn-f39141.htm

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Confirm simplified feature state | Do not proceed unless the feature is enabled on the selected host |
| 2 | Confirm migration scope | Include the service-provider task when migrating all Collaboration Messaging configuration objects |
| 3 | Confirm supported simplified setup | Do not use unsupported documents, predefined providers, or override message definitions where the enabled release documents those limitations |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Migrating all Collaboration Messaging configuration data through a configuration package | Blocking | | Manage Collaboration Messaging Service Providers is not included with this task | Add both documented tasks to the implementation project | Yes |
| Simplified B2B Messaging is enabled | Blocking | resolve_simplified_feature_state | The required feature-state prerequisite has no passing result | Consume the existing same-operation prerequisite evidence; do not repeat its GET or enable the feature from this design gate | Yes |
| Simplified partner-property setup or migration | Blocking | resolve_simplified_feature_state | Live Gen2 feature evidence is absent/disabled, the template/schema conflicts with the declared source profile, or requested provider scope is outside the current user-defined create resolver | Require same-target Gen2 feature evidence and compatible profile. Keep Gen1 Redwood separate; preserve seeded provider flags for unchanged imports. Document and override-message eligibility belongs to its owning document/connection workflow; never infer it from this task or apply 25C restrictions to all later releases | Conditional |
| Preparing create/update task data | Blocking | | Duplicate create key, ambiguous update target, or undocumented changes to existing records | Review all added/changed/affected records; preserve unrelated data and require exact update scope | No |
| Add provider to customer/supplier properties | Blocking | | Request is silently converted into provider creation, connection assignment or document enablement | Limit the change to the requested partner property; use the existing provider | No |
| Connection followed by partner-property setup | Blocking | | Partner or account/site scope is unspecified, or a completed connection is treated as authorization to select a partner automatically | Ask only for missing partner scope and reuse known provider input; orchestration belongs to the invoking Run Book | Yes |
| Partner create intent with existing matching properties | Blocking | check_cmksc_partner_property_duplicate | A new-row request would overwrite an existing property or append an ambiguous duplicate, or the current complete collision result is missing | Show the existing-match outcome; require explicit update scope and a qualified update contract before any update. Do not relabel create as update | No |
| Partner create import matching | Blocking | | Preparation is blocked only because Fusion's internal FSM match key or insert/update algorithm is undocumented | Validate one unambiguous requested business scope and exactly one prepared partner-property row, then let the supported FSM import job perform record matching; retain the import result and verify terminal target state | No |
| Partner optional settings | Blocking | | Customer-supplied BU, Domain Value Map or Application Partner Code is dropped, or a value is invented to fill a mapping gap | Preserve the requested setting and qualify its representation before editing; explicit omission needs no invented default | No |
| Direct-provider derivation used for partner properties | Blocking | | A Partner ID is invented from the provider name, numeric ProviderId or provider's own partner identity | Preserve a supplied Partner ID exactly; leave the optional field blank when omitted. Use Partner ID Type only as a selected qualified code | No |
| Partner artifact isolation | Blocking | | Preparing partner properties changes another CSV, metadata or existing row | Keep the single new-row intent and validate the exact delta before review | No |
| Selected provider has ProviderType ORA_CMK_DIRECT, the declared provider-dependent design contract | Blocking | | Either PartnerId or PartnerIdTypeCode is blank at the final design gate | Preserve optional intake; before execution request the missing identifier pair for this selected provider or return a precise invalid-design result. Never derive identifiers from provider identity | No |
| Customer property with a non-direct provider, sources the qualified field contract | Blocking | | Both the complete PartnerId/PartnerIdTypeCode pair and a nonblank DvmGroup are absent | Require the identifier pair or a DVM group; DVM-only customer input remains valid under this predicate | No |
| Supplier property with a non-direct provider, the declared provider-dependent design contract | Blocking | | No complete identifier pair, DvmGroup or ApplPartnerCode is supplied | Preserve all explicit choices and require one source-supported identification/mapping alternative | No |
| Supplier ApplPartnerCode is supplied, the declared provider-dependent design contract | Blocking | | PartnerId, PartnerIdTypeCode or supplier site is missing | Require the complete identifier pair and selected site for this setting; do not treat APC as bypassing its separate validator | No |
| Preparing partner properties from a broad messaging request | Blocking | | Partner kind, selected supplier/site or customer/account scope is unresolved, or package includes unrequested BOs | Preserve known provider and business inputs; resolve only missing partner scope through this task's intake. A successful connection does not select a partner or complete its properties | No |
| Preparing another BO found in this task's CSV inventory | Blocking | | Inventory is treated as proof of a qualified business-input creation contract | Require that BO's source-backed input, mapping and preparation contract; return the exact authoring gap without borrowing another task's CSV members or execution route | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_simplified_feature_state | Before simplified configuration is accessed | Feature enabled state | ora_reference_lookups.md |
| check_cmksc_partner_property_duplicate | Partner-property create preparation and final preapproval validation | Scope-bound complete existing-property collision result from the declared live read | ora_reference_lookups.md |

The feature-state request is owned by CMKSC.RESOLVE_FEATURE_STATE in
ora_reference_lookups.md; ora_dependency_readiness.md owns prerequisite
readiness. This design gate consumes that result rather than introducing a
second verification operation. Collision and eligibility policy is owned by
this file; its resolver mechanics and missing authority are owned exclusively
by ora_reference_lookups.md. Input representation remains owned by
ora_input_validation.md and failure disclosure by ora_error_handling.md.

## Setup Reconciliation Policy

CMKSC.RECONCILE_SETUP owns these FSCR reconciliation decisions. It evaluates the applicable
provider-dependent Design Rules above against effective values, not blank
attachment cells. Lookup mechanics remain in ora_reference_lookups.md.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| ensure_partner_setup finds one matching scope and all supplied settings satisfied | Informational | check_cmksc_partner_property_duplicate | None when effective current values pass applicable provider/source-profile design checks | Return reuse with requested-state verification and preserved unspecified settings. No export, import or optional-field question is required for a no-op | No |
| ensure_partner_setup finds no existing property | Informational | check_cmksc_partner_property_duplicate | None only when the explicit/unspecified create inputs meet applicable provider-dependent design requirements and collision checks | Return create_needed to the invoking Run Book's existing create workflow; unspecified optional fields remain empty for a new row. Revalidate current absence and all package/approval checks before any import; this result is not create approval | No |
| Existing property requires an explicitly supplied change or clear | Blocking | check_cmksc_partner_property_duplicate | Desired state differs from the current property | Return review_required with current/requested business differences. Require exact update scope, a qualified field-specific update/clear contract and the normal immutable-artifact approval. Do not convert reuse or explicit create into an update, infer clearing support or submit a new duplicate row | No |
| Effective values fail provider-dependent rules or required scope is unresolved | Blocking | verify_cmksc_partner_id_type | The effective identifier/mapping alternatives or current code eligibility do not satisfy the applicable Design Rules | Group missing business decisions once with their concrete business effect. Preserving unspecified settings does not waive provider validators or reuse an invalid existing property; do not ask for irrelevant optional values | No |
| Explicit create sees an existing property | Blocking | check_cmksc_partner_property_duplicate | Existing matching scope or alternate-key collision | Retain the existing strict create rule; only ordinary ensure_partner_setup may classify a verified no-op as reuse | No |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.ENFORCE_DESIGN | decision | 40 | design_enforcement | passed->CMKSC.GATE_EXECUTION;blocked->CMKSC.RETURN_ISSUES | CMKSC.VERIFY_PARTNER_DEPENDENCIES | stop | Apply design rules for current operation and stage; package-delta checks apply only once a package is prepared |
| CMKSC.RECONCILE_SETUP | decision | 36 | design_enforcement | reuse->CMKSC.REUSE_DONE;create_needed->CMKSC.CREATE_NEEDED;review_required->CMKSC.REVIEW_REQUIRED;blocked->CMKSC.RETURN_ISSUES | CMKSC.CHECK_PROPERTY_COLLISION | stop | Only ensure_partner_setup: apply Setup Reconciliation Policy and the applicable effective-value provider design rules; no mutation or artifact approval |

The task-scope and CSV-inventory rules above preserve the former parent CMK
Business-Goal Journey policy in this owning design resource. Cross-task planning
remains with the invoking roadmap and Run Book, outside this task graph.


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.ASSISTED_DESIGN | decision | 15 | design_enforcement | passed->CMKSC.ASSISTED_GATE;blocked->CMKSC.RETURN_ISSUES | CMKSC.ASSISTED_CONTEXT | stop | Only selected assisted setup: apply Assisted Configuration Design and current effective business rules |

## All Object Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Creating or changing any object in the task inventory | Blocking | | Business-input/key/relationship/preparation contract is absent for that object or an internal ID is being invented | Record the specific skill gap. Preserve the business requirement, research customer-accessible public guidance and requalify before preparing rows. Do not tell the customer to supply undocumented importer internals | No |
| Unchanged populated exported objects | Blocking | | Protected parent/child IDs, structured decision data, parameter identity or template metadata was manually rewritten without a qualified rule | Preserve original package relationships and use its declared migration route; task flags do not authorize a hand-built replacement | No |
| Customer acceptance scope | Blocking | | A local header check, Oracle UI validation or one provider read is presented as all-object live success | Report actual execution level and per-object evidence. Keep blocked and not-run cases visible | No |

## Native Initial Settings Design

These rules own the effective-state and initial-settings change decision.
Input shapes and native representation belong to Native FSM Initial Settings
Inputs; lookup mechanics belong to qualify_cmksc_fsm_initial_settings.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Initial settings request | Blocking | qualify_cmksc_fsm_initial_settings | An existing target parameter/type/property row is replaced by a fabricated new identity, its semantic parent is unknown, or a requested field is dropped | Preserve requested business settings and target row identities. Return the precise missing contract; greenfield initial settings can change existing configuration rows | No |
| Large-PO settings | Blocking | qualify_cmksc_fsm_initial_settings | Effective delivery attempt interval is not less than delivery duration, either is nonpositive, or a selected count lacks its qualified range | Compare requested and current unspecified values together. Keep minute/count units separate; report the conflicting settings before preparation | No |
| Selected reprocessing or storage settings | Blocking | qualify_cmksc_fsm_initial_settings | Effective automatic reprocessing is enabled while effective outbound-source storage is disabled, or an effective reprocessing window/interval is not positive | Preserve the documented storage dependency and evaluate effective state. Never silently change an unspecified flag or drop the requested setting. Saved parameters alone do not establish scheduler activation or successful reprocessing | No |
| Document-property setting | Blocking | qualify_cmksc_fsm_initial_settings | Property is read-only, current document/property is ambiguous, value targets another document or MaxNumericValue/semantic identity metadata would change | Resolve the current mutable property under the intended document; preserve bounds and parent. An ID without a current business-label join is insufficient | No |
| Every selected initial setting already matches | Informational | qualify_cmksc_fsm_initial_settings | None after current complete native/API comparison and effective-state checks | Return already_satisfied with every supplied field verified and unspecified settings preserved. No import is needed; this is neither newly changed configuration nor a changed-value FSM test pass | No |
| At least one selected setting differs | Informational | qualify_cmksc_fsm_initial_settings | None only after every selected field and effective dependency qualifies | Return changed_required for preparation and immutable Core Data Loader approval. This decision does not approve or submit an import | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FSM_SETTINGS_DESIGN | decision | 162 | design_enforcement | changed_required->CMKSC.FSM_SETTINGS_PACKAGE;already_satisfied->CMKSC.FSM_SETTINGS_ALREADY_SATISFIED;blocked->CMKSC.FSM_SETTINGS_ISSUES | CMKSC.FSM_SETTINGS_REFERENCES | stop | Only configure_initial_settings_fsm: apply Native Initial Settings Design using qualified current rows, field states and effective values. Changed preparation and verified no-op have separate terminals; no external call, mutation or approval |

## Supported Same Package Account Relationship

This task contract supports construction of the bounded account/physical
relationship. It is not a claim that a new execution has succeeded. Historical
test artifacts remain implementation evidence, not required inputs for every
new project. Current lookup and source-profile mechanics belong only to
qualify_cmksc_combined_account_ship_to in ora_reference_lookups.md.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| One new B2B account and one physical ship-to assignment are requested together | Blocking | qualify_cmksc_combined_account_ship_to | Current reference qualification did not return supported_account_physical for the exact selected parent and child projection | Require the current supported release/model/schema, one intended account parent, exact native parent-key equality, eligible physical location and zero account/assignment collisions. A populated customer-location variant, multiple or ambiguous parents, mismatched scope or incomplete reference evidence does not qualify | No |
| The account/physical projection is supported_account_physical | Informational | | None for the same-package new-account relationship itself | Treat the package-local account dependency as satisfied for preparation without a historical project evidence link or experimental exception. Apply this in both the bounded two-row workflow and the full task composition; other components retain their own rules. A new project or Run Book does not invalidate this supported construction contract | No |
| A supported account/physical package is ready for execution | Blocking | | Current package validation, Task Hook preview or exact-package Core Data Loader approval is missing, or import success is being inferred from supported construction | Retain the normal immutable-package approval and actual terminal-result/saved-state verification gates. Supported construction does not activate routing or connections, guarantee rollback, or verify this execution | No |

## Customer Assignment Representation Boundary

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A customer/account document requirement is included in complete setup coverage | Blocking | resolve_cmksc_document_assignment_scope,assess_cmksc_customer_document_assignment,qualify_cmksc_customer_routing_scope | A logical assignment has no qualified native representation, a PARTNER_PROP association is being counted as document assignment, or customer-level product guidance is being promoted to account-specific native mapping, or unrelated account context is being promoted to a document-level restriction | Resolve document scope from original business authority and accepted clarification, not selected-master context or header availability. Preserve the original requirement and account/site granularity. Apply qualify_cmksc_customer_routing_scope and its exact current per-document context, field/identity, status, collision and read-back qualification. Only a resolved account assignment requires CUSTOMER_ACCOUNT on that document; a resolved customer assignment uses CUSTOMER without account fields; never borrow another document header or broaden to CUSTOMER. Retain scope_not_available when absent; preserve global defaults and do not manufacture routing JSON or use a classic UI fallback | No |
| An Inactive inbound connection is used to justify an inbound simplified routing assignment | Blocking | assess_cmksc_customer_document_assignment | Simplified Assign Connections is being applied to an inbound document or setup readiness is being confused with activation | Retain the inbound connection and its Inactive status. Assess classic customer/account document association separately when that is the actual requirement; do not invent an inbound routing row or activate the connection | No |

## Configuration Composition Design

These are FSCR package policy checks, not claims of Oracle importer behavior.
The invoking Run Book owns the accepted local business row vector and its
explicit task-rule exception decisions. Current Fusion facts remain owned by
the existing reference resolvers; a declared row is not proof of saved setup.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A requested package contains related rows | Blocking | | Build a dependency graph using exact typed native parent keys and field mappings. Each edge must resolve to exactly one verified existing parent or one intended parent in this same task package. Missing, duplicate, conflicting or cyclic parents block the complete package. Never equate customer location, physical location, B2B account and master-account identities or invent generated IDs | Retain per-edge parent source, native key/column mapping, exact target/task and evidence fingerprints; report the precise failing row/relationship | No |
| A parent outside Supported Same Package Account Relationship is intended in this package | Blocking | | Current same-target native relationship qualification or an explicit recorded task-rule waiver accepting this exact unqualified edge is missing. Example counts, graph readiness, metadata order and a broad package request do not qualify same-package parent resolution. Never borrow a cross-task or unfinished-import parent | First apply Supported Same Package Account Relationship when its exact component projection qualifies; otherwise apply Configuration Composition Qualification to this exact relationship and retain its evidence classification. General CSV documentation alone is not qualification. Keep an unqualified edge blocked unless the existing Task Hook exception path permits the exact experimental attempt; retain its original overridden status through preview and result | No |
| A component contract supports the requested scope | Blocking | | Another component's defaults, transport, direction or activation choices are copied into this row, or an unrelated row is added to satisfy an example | Apply defaults per component only; retain explicit field states. For ordinary composition keep all requested connections Inactive and routing Disabled. Apply Combined Enabled Supplier PO Design only to native_supplier_po_enabled_composition_fsm. Apply Combined Enabled Customer Invoice Design only to native_customer_invoice_enabled_composition_fsm | No |
| Any row or reference is blocked | Blocking | | The request is silently split, a row is omitted, or existing configuration is replayed/recreated to satisfy a package shape | Return complete row-level findings and one next action; changing scope requires an explicit user decision and a fresh immutable preview | No |


## Staged Supplier PO Design

This bounded task-local staging policy was explicitly authorized for cases
requiring saved-account verification before mapping. It does not alter default
one-package composition or qualify unknown native update/merge semantics.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A staged plan is selected | Blocking | qualify_cmksc_staged_supplier_po | Full request coverage, explicit stage selection, prior successful native result or required saved-state evidence is missing; current stage is not the first unverified stage | Keep all requirements visible; stop this stage and every dependent write. A plan is orchestration authority only. Resume the same stage after correction and fresh validation, never silently repartition, bypass or recreate a verified predecessor | No |
| Mapping follows new account creation | Blocking | qualify_cmksc_staged_supplier_po | Account import or all-field saved-account verification is missing, failed, uncertain or belongs to another account/site/BU/target | Require saved account verification before mapping preparation and refresh its current native identity. The combined intended-account profile is expressly inapplicable to this staged sequence | No |
| A separate provider association is requested | Blocking | qualify_cmksc_staged_supplier_po | Existing natural scope or alternate identifier tuple collides, or the requested effect requires changing the saved blank-provider row | Preserve the original site property and every identifier/type cell. Do not copy identifiers to create a duplicate, clear an existing value, or infer importer merge/update semantics. Return unsupported_existing_supplier_association_update when the create contract cannot represent the requested effect | No |
| An Enabled supplier PO rule is prepared | Blocking | qualify_cmksc_enabled_supplier_po | Current Enabled status/native witness, Active exact saved outbound connection, current provider-owned primary delivery (File Export or the exact qualified staged Email method and recipient), complete header/JSON schema, no-existing-site-rule proof or all required predecessor readbacks is missing | Retain explicit Enabled and Active intent and bind every current prerequisite to the stage. The scoped authored construction contract does not prove native acceptance, callback success or message delivery | No |
| Final routing payment gate | Blocking | read_cmksc_supplier_site_payment_state | PayOnReceiptFlag is not JSON false, PayOnUseFlag is not JSON false, InvoiceSummaryLevelCode or InvoiceSummaryLevel is missing or is neither JSON null nor the empty string, site Status is not current ACTIVE, or current site/BU binding differs | Require both Off flags and blank code/meaning from the final current read. Null booleans, zero, string false, whitespace and omitted fields do not pass. Stop without changing payments. Preserve current B2B method as before-state and disclose the native routing callback; a current NONE value is not itself a blocker to that declared callback | No |
| Routing stage has passed its final payment read | Blocking | | Another mutation, context change, changed artifact or resumed validation attempt intervenes before preview/submission, or old payment evidence is reused | Invalidate that stage preflight and restart normal validation with a fresh final payment read. Keep Core approval-bound validation rules: do not quietly refresh or change an already-approved artifact/envelope. Do not add a post-approval mutation or duplicate approval lifecycle | No |
| Explicit preservation of the selected site default ship-to is requested | Blocking | | The first stage lacks the bound complete before observation, or the final comparison is missing, inconclusive or differs | Use the assignment-level observations from the staged reference checks. Verify every in-scope client BU default against the original observation. The B2B mapping may change while these separate defaults stay unchanged. Do not rebaseline after a mutation | No |
| Stage or final result is reported | Blocking | verify_cmksc_configuration_stage | Intermediate stage success is called complete, old stages are only badge-checked, or final callback/payment/property preservation is unverified | Report stage_verified with remaining requirements. Only full final comparison can return complete. Retain actual native and saved-state results separately; a backend task status is an observation and cannot prove the entire plan complete | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.STAGED_DESIGN | decision | 602 | design_enforcement | passed->CMKSC.STAGED_PACKAGE;blocked->CMKSC.STAGED_ISSUES | CMKSC.STAGED_REFERENCES | stop | Apply Staged Supplier PO Design to the complete plan and current qualified stage; final routing payment checks occur at STAGED_PAYMENT after immutable artifact preparation. No payment predicate may be marked not_applicable for routing |

## Configuration Composition Qualification

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A relationship outside Supported Same Package Account Relationship is claimed as verified support | Blocking | | The evidence bundle lacks exact task, supported operation, parent/child BOs, native key and reference columns, parent source, target release/model/schema fingerprints, rule/source fingerprints, immutable package fingerprint, actual terminal native result, per-object diagnostics or complete saved-reference/preservation comparison | Classify each relationship separately. Verified requires compatible inspectable native acceptance and saved-state evidence. Experimental means a permitted exact-scope test lacks that evidence. Unsupported means source-backed rejection or absent mapping; preserve the reason. Keep absent evidence experimental or blocked, never verified from a historical statement or registry readiness | No |
| A child references an existing parent | Blocking | | The selected component lacks a supported native parent representation, its current parent identity/ownership is unresolved, or an unrequested parent row is copied from the baseline | Use the owning component profile and its current resolver to qualify exact parent keys, eligibility and any required context row. For an existing supported representation, do not require a previous project import receipt or a prior saved instance of the new child. Unsupported context-row variants still need their own contract; do not infer them from another task, metadata order or an upload acceptance | No |
| A governed experimental relationship is requested | Blocking | | An exact-edge exception is missing, deterministic checks fail, or an exception is being used to waive unsupported mapping, ambiguous identity, authorization, package integrity or immutable approval | Retain the original finding and explicit scope in the existing Task Hook exception workflow. A waiver permits the governed attempt only; it is not capability evidence, execution approval or authority to invent field mappings. Reconcile actual saved references after the attempt | No |
| Release, model, native mapping or rule source changes | Blocking | | Prior qualification is reused without confirming compatibility with the selected target and operation | Invalidate affected evidence only, retaining unaffected results. Resolve compatibility through existing declared lookup and artifact routes; do not infer release-wide support or issue an additional exploratory call | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.COMPOSITION_DESIGN | decision | 402 | design_enforcement | passed->CMKSC.COMPOSITION_PACKAGE;blocked->CMKSC.COMPOSITION_ISSUES | CMKSC.COMPOSITION_REFERENCES | stop | Only the selected composition: apply Customer Assignment Representation Boundary when applicable, then First Customer Account Property Design for its selected component, Supported Same Package Account Relationship, Configuration Composition Design and Configuration Composition Qualification to the complete requested row dependency graph. For native_supplier_po_enabled_composition_fsm also apply Combined Enabled Supplier PO Design. For native_customer_invoice_enabled_composition_fsm apply Combined Enabled Customer Invoice Design. A supported_account_physical edge needs no historical project bundle or exception; other edges retain per-edge qualification or explicit Task Hook exception evidence. Fixed example counts do not select or split the package; no mutation |

## Historical Setup Reference

The sections below retain earlier REST-write, operator-setup and diagnostic
contracts for interpreting existing evidence. They do not authorize a new
setup action, a new approval request, a compatibility retest or a fallback
from FSM. References to preparation, dispatch, Save or a future attempt in
these retained descriptions belong to the historical contract only.

The existing rule graph continues to reject new REST and assisted setup at
its entry gate. Historical verification may classify an already recorded
result only through its declared verification branch; it cannot replay the
action or count as native FSM acceptance. Field/reference evidence may support
an active native FSM profile only where that profile explicitly qualifies it.
Task Nodes remain in their existing owning files with unchanged identities,
conditions, transitions and approval boundaries.

## Assisted Configuration Design

Historical reference only; no new setup execution is authorized.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Any declared assisted configuration setup | Blocking | | Current configured context, feature/model availability, privileges or exact object/scope cannot be established | Retain supplied inputs and obtain current operator-confirmed page/scope; no opaque URL is a customer prerequisite | No |
| Assisted partner update/create | Blocking | | Create collides, selected site/account belongs to another partner, provider/BU scope conflicts or effective provider-dependent property rules fail | Apply the existing partner key and optional-field business rules to current screen selections before review; do not transfer supplier/customer key roles | No |
| Assisted document assignment | Blocking | | Direction is inbound, connection/document/direction disagree, connection is not eligible/active or assignment widens beyond approved partner/default scope | Preserve exact document and assignment scope, correct the explicit requested mismatch before Save; no hidden activation or default changes | No |

## Additional Assisted Object Design

Historical reference only; no new setup execution is authorized.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Account or ship-to setup | Blocking | | Supplier/site/BU or account/location relationship is unresolved, cross-scope, duplicated or already assigned under a strict-create request | Resolve current business identities and requested create/update intent before review; never silently widen ship-to assignment scope | No |
| Processing or delivery-size setting | Blocking | | Field/unit/range is unconfirmed, unrelated setting is changed, or request is being translated into an invented parameter/type primary key | Use current documented setting semantics and preserve every unrequested value; verify exact fields rather than a broad saved-success statement | No |

## Public Account and Location Design

Historical reference only; no new setup execution is authorized.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Public account/ship-to creation | Blocking | verify_cmksc_runbook_rest_preflight | Account exists in the same scope, supplier/site/BU or location relationship is unresolved, nested schema cannot represent requested assignments, or derived IDs are being allocated | Resolve exact current business scope and absence before review; block unsupported assignment representation rather than creating an incomplete account | No |
| Public location creation | Blocking | verify_cmksc_runbook_rest_preflight | Code/scope is duplicated or ambiguous, customer/site relationship is unverified, or payload includes derived address/flag/ID fields | Resolve current existing customer/site; submit only qualified business references and preserve the full current scope | No |

## First Customer Account Property Design

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Selected first-create customer/account association | Blocking | qualify_cmksc_first_customer_property | Any independent identity/provider/code/feature/complete-namespace conflict check failed, supplied scope was removed, a property witness/dummy row is demanded, or template/schema alone is treated as a qualified association | Accept the source-qualified fifteen-column first-create representation only after all checks pass. Keep current setup on FSM/Core Data Loader with normal Task Hook, immutable approval and actual native/readback evidence. Other project issues, provider saved-state differences, BU/site qualification and export approval remain separate unresolved checks; no whole-project readiness is implied | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSC.FIRST_PROPERTY_DESIGN | decision | 502 | design_enforcement | passed->CMKSC.FIRST_PROPERTY_PACKAGE;blocked->CMKSC.FIRST_PROPERTY_ISSUES | CMKSC.FIRST_PROPERTY_REFERENCES | stop | Apply First Customer Account Property Design and applicable existing partner design rules; zero prior association is not a defect. Preserve unsupported supplied fields and all other project blockers; no waiver or write |

## Combined Enabled Supplier PO Design

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|
| The exact supplier site and Procurement BU are resolved at business_intake | Blocking | read_cmksc_supplier_site_payment_state | Current exact-site observations fail any status, ownership, payment or invoice-summary predicate from the Final routing payment gate in Staged Supplier PO Design, or required observations are unavailable | Report the exact field state and site/BU before Configuration source exports or ZIP preparation. A passing observation does not satisfy the final freshness or immutable package binding | No |
| The combined Enabled supplier PO profile is selected | Blocking | qualify_cmksc_combined_account_ship_to,qualify_cmksc_enabled_supplier_po | The account and assignment do not resolve as supported_account_physical, the routing row does not match the same exact supplier/site/BU, the PO rule collides regardless of current rule status, or its native Enabled representation and saved provider-owned Active PO connection and its requested primary File Export or qualified Email delivery method and recipient are unqualified | Qualify the account/assignment edge in the package and the rule against its independently saved supplier site and connection. The routing Data has supplier/site/connection fields and no account or assignment key. Keep the shared site/BU binding without inventing a third package-local parent edge. Preserve existing rows and disclose that combined native acceptance is unverified until live processing and readback | No |
| The original scope includes a new supplier partner property | Blocking | check_cmksc_partner_property_duplicate | The exact fifteen-cell supplier property is unqualified, differs in supplier/site/BU or saved provider, has a native or importer-key collision, or would update or remove an existing property | Apply the existing supplier partner design and create-only collision contract. The property and routing rule independently reference saved supplier/site/BU and the same saved provider; the route uses that provider’s saved Active PO connection. The only package-local parent edge is the account and physical assignment. Keep every prior property outside the change set, including associations with a different provider. Compare every row and the coupled site effect after one actual native import | No |
| The immutable combined ZIP is ready for preview | Blocking | read_cmksc_supplier_site_payment_state | Fresh bound observations fail the final routing payment predicates or freshness rule in Staged Supplier PO Design | Apply the same payment predicates to the exact combined package immediately before its preview. Include the expected CMK callback in the preview. Follow the normal immutable Task Hook and Core Data Loader approval lifecycle | No |

## Combined Enabled Customer Invoice Design

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| The combined Enabled customer invoice profile is selected | Blocking | | The first-create association or Enabled outbound invoice rule is unqualified, the customer/account/provider bindings differ, the Active saved connection is missing or belongs to a different provider/document, or either component has a collision | Retain both qualified create intents for the same existing customer account and provider. Require the current customer-account invoice header, exact saved Active outbound connection, and complete native and public collision evidence. Neither row depends on a generated key from the other. Apply normal immutable Core approval. Record combined native acceptance only after one successful import and both saved-state comparisons | No |
