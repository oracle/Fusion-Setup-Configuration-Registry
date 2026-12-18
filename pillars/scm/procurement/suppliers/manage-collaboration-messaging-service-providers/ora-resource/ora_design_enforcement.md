# Service Providers Create/Update Design Enforcement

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

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Review requested business effect | Confirm create versus update and the exact identity of the selected BO; for a connection create, preserve direction, selected provider/message references and append intent |
| 2 | Review package changes | Reject duplicate creates, ambiguous updates, and undocumented effects on existing or related rows |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Preparing create/update task data | Blocking | | Duplicate create key, ambiguous update target, or undocumented changes to existing records | Review all added/changed/affected records; preserve unrelated data and require exact update scope | No |
| Preparing a precisely scoped provider, delivery-method, message-definition or connection request | Blocking | | Package adds an unrequested BO or applies another object's defaults or mappings | Preserve the selected object and supplied values; a provider-only request does not authorize connection or partner-property setup. Return broader scope decisions to the invoking planner | No |
| Preparing a message outside the XSL Message Preparation profile or a connection whose mode fails current qualification | Blocking | | Required field mappings or the mode-specific lookup contract remain unresolved | Retain the requested definition or transformation mode and disclose the exact authoring gap; do not substitute XSLT, infer mappings from CSV inventory, or invent an API route | No |

## Setup Reconciliation Policy

CMKSP.RECONCILE_SETUP owns this FSCR reconciliation policy; read mechanics and coverage are
owned only by ora_reference_lookups.md.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| ensure_connection_setup finds one identity with every supplied setting satisfied | Informational | verify_cmk_connection_state | None; unspecified optional values are preserved and no independent documented design conflict is present | Return reuse with supplied fields verified and unspecified settings retained. Do not ask whether to clear a nonblank existing XPath merely because its attachment cell is blank; do not prepare/import an unchanged row | No |
| ensure_connection_setup finds no matching identity | Informational | verify_cmk_connection_state | None only after complete absence and reference checks | Return create_needed to the invoking Run Book for the existing explicit connection-create workflow. For a new row, unspecified optional inputs become empty under the existing creation contract, never inherited from an unrelated record; required or provider-dependent inputs still need validation. This terminal is not import approval | No |
| Existing connection differs on an explicitly set value or a requested clear | Blocking | verify_cmk_connection_state | The requested state requires changing an existing connection | Return review_required with a concise current/requested difference list. Require a qualified update/clear contract for the exact field and normal immutable-artifact approval before any change. If no route exists, report that specific change as unsupported; do not resubmit create or invent a direct PATCH | No |
| Preserved setting conflicts with a documented direction or business-design rule | Blocking | verify_cmk_connection_state | A documented rule is violated by the effective existing configuration | Explain the specific business impact and ask only for the required decision. Unspecified does not waive independent design rules or permit an unsafe relationship | No |
| Read evidence is incomplete or ambiguous | Blocking | verify_cmk_connection_state | Absence, identity or requested-state coverage cannot be established | Preserve inputs and return the actual lookup/schema failure; do not infer reuse or create | No |


## Delivery Method Reconciliation

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Explicit create-another intent finds an existing named method | Blocking | verify_cmk_delivery_method_state | Requested strict create conflicts with an existing identity | Return review_required; preserve strict create intent and ask for a different business name only when a new independent setup is required | No |
| One compatible method matches all supplied settings and intent permits reuse | Informational | verify_cmk_delivery_method_state | None after complete current comparison | Return reused_and_verified for the delivery-method scope and preserve unspecified settings; no import or approval for a no-op | No |
| Complete provider-scoped read proves method absent | Informational | verify_cmk_delivery_method_state | None only as an absent-state observation, not proof of global name availability or preparation readiness | Follow create_needed to the separate global name check and selected DM4/DM5 preparation-scope check. Only their passing results may hand off to assisted Run Book preparation; retain customer choices and report an actual blocked setting without substituting a channel | No |
| At prepared_import or after DELIVERY_NAME_CHECK for a new delivery method under the selected preparation profile | Blocking | check_cmk_delivery_method_name_duplicate | Global delivery-name collision evidence is absent or a conflicting name is found; absence in the selected provider-or-unassigned collection is insufficient | Public delivery guidance calls for a unique name. FSCR conservatively requires the existing complete name collision check before preparation; this is not a public claim about database keys. Do not treat a different provider as a separate name namespace, infer case normalization from the key, or silently convert create to update | No |
| Existing method differs on supplied recipient, type or flags | Blocking | verify_cmk_delivery_method_state | Requested state needs an unqualified update or clear | Return review_required with business differences; do not reuse merely because name matches, append a duplicate or overwrite a shared method | No |
| Strict post-import verification | Blocking | verify_cmk_delivery_method_state | Any required field is absent, different or unverified | Report operation processing separately from saved-state verification; no mutation replay | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSP.ENFORCE_CHANGES | decision | 19 | design_enforcement | passed->CMKSP.CHECK_CONNECTION_ACTIVATION;blocked->RETURN_ISSUES | CMKSP.CHECK_DEPENDENCIES | stop | Before task-CSV import approval: apply Design Rules to the exact requested BO and package; unchanged completed exports pass preparation-only policy as not applicable |
| CMKSP.RECONCILE_SETUP | decision | 25 | design_enforcement | reuse->CMKSP.REUSE_DONE;create_needed->CMKSP.CREATE_NEEDED;review_required->CMKSP.REVIEW_REQUIRED;blocked->RETURN_ISSUES | CMKSP.VERIFY_CONNECTION_STATE | stop | Only ensure_connection_setup: apply Setup Reconciliation Policy to current comparison evidence; no write or import approval |
| CMKSP.DELIVERY_RECONCILE | decision | 35 | design_enforcement | reuse->CMKSP.DELIVERY_REUSED;create_needed->CMKSP.DELIVERY_TRANSPORT_GATE;review_required->CMKSP.DELIVERY_REVIEW_REQUIRED;blocked->RETURN_ISSUES | CMKSP.DELIVERY_STATE | stop | Only ensure_delivery_method_setup or strict create_delivery_method business intake: apply Delivery Method Reconciliation, preserving strict create intent; no mutation or import approval |


## Source

User requirement: create records through FSM while preserving unrelated setup
and binding approval to the final reviewed artifact. This is FSCR policy, not
an assertion of undocumented Fusion merge behavior.

The task-scope and unresolved-contract rules above preserve the former parent
CMK Business-Goal Journey policy in this owning design resource. They are FSCR
scope safeguards, not new Oracle required fields or cross-task transitions.


## Delivery Transport Capabilities

The public guide describes supported product options; FSCR preparation coverage
is narrower where its current task template lacks a qualified representation.
An FSCR gap must not be reported as an Oracle product prohibition.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| DM4 Email or DM5 standard File Export create | Informational | | None when the source-compatible type and supported fields are selected | Continue to global name and transport-specific preparation checks; no import approval is implied | No |
| New user-defined Business Event method through the current FSM profile, including prepared_import | Blocking | | The attempted DM6 profile failed native FSM qualification with a predefined-type restriction; enabled lookup membership, a unique name and valid CSV columns do not prove create eligibility | Stop before preparation or approval. Retain the business requirement and failed native evidence. Do not return create_needed or ready_for_preparation, generate another candidate, change the provider flag, select another name or switch executor. This does not prohibit Oracle's Business Event option or establish predefined-method reuse | No |
| New inactive outbound-invoice XSLT connection with predefined Business Event primary under predefined_business_event_fsm | Blocking | resolve_cmk_connection_delivery_methods | The bounded input shape, same-provider native reference witness, independent current message eligibility, exact row/package binding or duplicate-association checks fail | Apply Predefined Business Event Connection References and Inputs through the existing connection graph. A verified predefined reference does not require a provider-owned delivery-method row. Do not create a method, broaden provider/document/mode/status or reuse the reference association as a new create; preserve normal Core approval and saved-state verification | No |
| B2B Adapter is explicitly requested through the FSM profile | Blocking | | The current FSCR profile has no qualified create representation for this request | Return the exact native preparation gap and retain the nonsecret business choices. Any external prerequisite remains separately scoped to its owning task; it does not authorize assisted delivery-method setup or another write route | No |
| SFTP, SOAP or REST method creation under the current twelve-column FSM profile | Blocking | | The full required transport/security representation is absent: SFTP host/port and credentials, SOAP endpoint/credentials, or REST ServiceUri/authentication settings are not all represented by this CSV | Identify the exact absent representation from the supplied request. Retain nonsecret choices, do not collect or persist secrets for a blocked route, and return an execution-contract gap. Existing unchanged migration is a different operation; an endpoint or populated transport label alone does not establish a create contract | No |
| An uncompressed-PDF option is requested within the selected FSM profile | Blocking | | PoPdfAtchUncmprsd has no member/column in the current FSM profile | Return the unsupported native-field preparation gap while retaining the requested PDF option. Do not select assisted setup or another write route. Never treat FileExtension pdf as an equivalent implementation or switch after a failed/uncertain write | No |
| Customer requests a custom repository account | Blocking | | The current template has no qualified writable account field | Explain the missing account-change contract; preserve the request and do not invent a universal account value | No |
| New method is requested for a predefined provider | Blocking | | Current preparation is user-defined-provider only, consistent with the documented restriction on adding methods to predefined providers | Preserve the business request and return the provider-specific restriction; do not widen the provider finder or change the provider to evade it | No |
| A requested-state reuse includes a field unavailable to the state resolver | Blocking | | The actual requested field was omitted or lacks confirmed response typing | Do not return reused_and_verified from a name-only match. Require current field-level evidence, or report exactly which requested setting remains unverified | No |

The public 26D delivery-method guide is the product source. Current FSCR
preparation limitations remain separate from product capabilities.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSP.DELIVERY_TRANSPORT_GATE | decision | 36 | design_enforcement | profile_supported->CMKSP.DELIVERY_NAME_CHECK;blocked->RETURN_ISSUES | CMKSP.DELIVERY_RECONCILE | stop | Before a new-method preparation handoff, apply Delivery Transport Capabilities for the selected model/type and supplied settings. Existing verified reuse and unchanged-package import do not enter this create-only gate |


## Public Connection Business Rules

Product guidance: [26D outbound messages](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facmm/define-outbound-collaboration-messages.html),
[26C inbound messages](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26c/facmm/define-inbound-collaboration-messages.html).
The 26D PDF also covers inbound messages on printed pages 426–427.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| At CHECK_CONNECTION_ACTIVATION after normal design checks for an Active create | Blocking | check_cmk_connection_activation | Another active definition exists for the selected provider/document/direction scope | Return a conflict and retain both identities privately; do not deactivate the existing definition or change scope implicitly | No |
| Requested status is Loopback | Informational | | None when the selected status is currently eligible | Describe processing without partner delivery; do not call it proof that a PO reached its destination or automatically switch to Active | No |
| A predefined provider needs customization | Blocking | | Proposed package adds or replaces provider messages without a qualified change contract | Preserve the request and follow the published provider-specific customization guidance; do not treat a duplicate definition as permission to overwrite provider setup | No |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSP.ASSISTED_DESIGN | decision | 68 | design_enforcement | passed->CMKSP.ASSISTED_GATE;blocked->RETURN_ISSUES | CMKSP.ASSISTED_CONTEXT | stop | Only the selected assisted setup operation: evaluate Assisted Delivery Design against the original immutable review. Existing FSM/REST design rules retain their own scope |


## Customer Acceptance Design

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Existing recipient | Use existing verified supplier/site/provider identities. Business documents express intent; neither a site name nor a test template establishes a current record | Before Process | |
| Isolated negative cases | Missing-field checks may exercise UI validation without dispatch. Message processing requires a known test fixture with existing Loopback or verified controlled destination. Never alter shared live settings, replace credentials or send invalid business content to an unverified endpoint | Before Process | |
| Completion evidence | Match the actual result to the case expectation and execution level. Negative input rejection is not proof of transport behavior, and sample-message processing is not a transactional PO event | Acceptance verification | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSP.ACCEPTANCE_DESIGN | step | 82 | design_enforcement | clear->CMKSP.ACCEPTANCE_GATE;blocked->CMKSP.ACCEPTANCE_BLOCKED | CMKSP.ACCEPTANCE_INPUT | stop | Enforce Customer Acceptance Design using actual current browser evidence; no configuration change or processing request |

## All Object Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Creating or changing any object in the task inventory | Blocking | | Business-input/key/relationship/preparation contract is absent for that object or an internal ID is being invented | Record the specific skill gap. Preserve the business requirement, research customer-accessible public guidance and requalify before preparing rows. Do not tell the customer to supply undocumented importer internals | No |
| Unchanged populated exported objects | Blocking | | Protected parent/child IDs, structured decision data, parameter identity or template metadata was manually rewritten without a qualified rule | Preserve original package relationships and use its declared migration route; task flags do not authorize a hand-built replacement | No |
| Customer acceptance scope | Blocking | | A local header check, Oracle UI validation or one provider read is presented as all-object live success | Report actual execution level and per-object evidence. Keep blocked and not-run cases visible | No |

## Assisted External Format Design

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| configure_external_message_definition | Blocking | | Current document/standard/version or unique saved-name scope is unresolved; shared XML roots need subtype identification but its path is absent | Confirm current choices and requested root/subtype paths through the documented screen before preview. Missing sender message ID path means no sender-ID logging, never a generated-ID substitute | No |

## Early Supplied-Value Design Checks

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Explicit Business Event selection for a new user-defined method under the current FSM profile | Blocking | | Business Event Native Qualification records the failed DM6 native create attempt; this request has no supported creation contract | Reject before reference reads, exports, preparation or import approval when the business type is already explicit. If the type is resolved later, apply the same Delivery Transport Capabilities restriction before create-needed handoff or prepared_import approval. Keep failed-import verification and unchanged native migration in their own scopes; do not retry or invent a predefined-method route | No |
| Explicit non-Email transport plus an Email-only uncompressed-PDF choice at intake | Blocking | | The existing Assisted PDF setting rule already rejects this combination from supplied values alone | Apply that owning rule before operator-context or reference requests; preserve both business choices and explain the incompatible combination. Do not silently change the channel or discard PDF | No |
| Explicit external-format request describes shared XML roots without subtype identification | Blocking | | The existing configure_external_message_definition design rule requires a distinguishing subtype/path; the requirement is already missing from the supplied business document | Request that documented distinction before any operator-context or reference step. Do not invent a discriminator or XPath | No |
| Other business inputs, dynamic dependencies and verification/import stages | Informational | | None at this early step | Continue to the existing input, context, lookup and design gates. Early clear never replaces current-reference, privilege, namespace, activation or approval checks | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSP.EARLY_DESIGN | decision | 1 | design_enforcement | clear->CMKSP.REQUEST_SHAPE;not_applicable->CMKSP.REQUEST_SHAPE;blocked->RETURN_ISSUES | none | stop | First apply FSM-Only Route Enforcement: runbook_rest_operation, unprofiled export_message_transformation_package, every other action export and assisted UI setup/execute return blocked locally without any external call. Only the explicitly profiled source export/verification in Transformation Source Acquisition may continue to its dedicated request branch; this does not permit setup REST writes. Then apply Early Supplied-Value Design Checks only to explicit invalid combinations already established by the customer inputs. No external call occurs. For customer_acceptance_prepare, customer_acceptance_execute, customer_acceptance_verify, assisted_delivery_setup with no explicit invalid combination, assisted verification and every unrelated/unchanged-import stage return not_applicable without GET. Dynamic design checks remain downstream. |

## Reusable Component Relationship Contracts

Supported construction is defined by the selected component contract, not by
another customer's project artifacts. It never establishes the current run's
native acceptance or saved-state result. Reference mechanics and supported
profile selection belong to ora_reference_lookups.md.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A component uses only verified existing parents | Blocking | qualify_cmk_provider_task_composition | The owning component contract or its current identity, native parent representation, transport fields or eligibility checks did not qualify | Accept supported_component_contract only for the selected existing-parent component after its own resolver passes. Apply this across qualified transports and message modes; do not substitute File Export for Email or another supplied transport. Preserve each profile's unsupported fields and transport restrictions. Historical project evidence and prior import receipts are not prerequisites for an already supported construction contract | No |
| A package-new provider and delivery method supply the bounded four-component projection | Blocking | qualify_cmk_combined_provider_references | Current reference qualification did not return supported_provider_delivery_connections for exactly the Combined Provider Creation Qualification projection | Use the existing bounded field/transport/document restrictions and exact native names and stored flags. Reject unsupported release/model/schema, collisions, ambiguous parents or extra relationships within the projection. This profile does not qualify another transport or a new message/external-definition parent | No |
| The four-component projection is supported_provider_delivery_connections | Informational | | None solely because its provider or delivery parent is new | Accept its package-local provider and primary-delivery dependencies without a previous project qualification link or experimental exception. The same projection may be part of the default composition; validate every other requested component separately without splitting the package | No |
| A supported component or projection reaches package preparation | Blocking | | Current field/reference checks, immutable package validation, Task Hook or Core Data Loader approval is missing, or construction support is being reported as execution success | Keep the selected transport, Inactive connection status for existing profiles or explicitly qualified Active only under Active File Export Provider Design, complete scope and normal approval/result/readback requirements. New projects and Run Books require fresh execution context, not repeated historical capability discovery | No |

## Supported Same Package Custom XSL Relationships

The native_custom_xsl_chain_fsm construction profile supports the bounded
six-component provider projection defined in ora_reference_lookups.md. Native
acceptance and complete saved-reference comparison qualified its natural-key
relationships. A new implementation uses current component checks and this
contract; a previous customer project or test receipt is not a prerequisite.
This supports preparation, not a prediction of this execution's result.
The separately selected native_existing_provider_custom_xsl_chain_fsm variant
is defined in Existing Provider Custom XSL Chain Construction Profile. It
retains the same native child-reference mappings while qualifying a saved
provider instead of creating one. That variant is authored construction
support; native acceptance and saved-state verification remain pending for
each actual run.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A new provider, File Export method, custom external definition, custom XSL message and two Inactive connections form the bounded projection | Blocking | qualify_cmk_custom_xsl_chain | Current qualification did not return supported_custom_xsl_chain for the exact release, six native schemas, component identities and natural-key edges | Apply each owning component contract and the bounded profile before classifying its package-new parents. Require one unambiguous intended parent per edge, filename and literal XML validation, complete collision checks and an acyclic graph. No generated parent ID or prior import receipt is needed | No |
| The selected projection is supported_custom_xsl_chain | Informational | | None solely because its provider, delivery, external definition or message parent is new | Accept the qualified package-local natural-key dependencies without an experimental exception. Keep the entire task composition and evaluate any additional components independently; the projection is a capability boundary, not a mandatory whole-task row count | No |
| An existing provider, new File Export method, external definition, custom XSL message and two Inactive connections form the existing-provider projection | Blocking | qualify_cmk_custom_xsl_chain | Current qualification did not return supported_existing_provider_custom_xsl_chain for the exact selected profile, unique saved provider, five intended creations, current native model and all three new-parent links | Apply Existing Provider Custom XSL Chain Construction Profile. Require the saved provider's public/native identity and stored flag to agree, keep its CSV header-only and preserve its complete before-row. Validate external-to-message, message-to-outbound and delivery-to-outbound keys exactly; do not force a new provider or a historical customer receipt | No |
| The selected projection is supported_existing_provider_custom_xsl_chain | Informational | | None solely because the provider already exists while the delivery, external definition and message are new | Accept only this bounded construction after every current check passes, without an experimental exception solely for provider reuse. Reuse is not a provider create, update or defaulting request. Extra Email methods or other components must independently pass their existing component contracts; this File Export chain does not qualify another transport on its new-parent links | No |
| The selected release, schema, transport or message mode is outside the custom XSL profile | Blocking | | A different profile is silently inferred from the bounded qualification | Retain the actual unsupported or unqualified edge finding under Provider Composition Qualification. Do not generalize this evidence to Email, Mapping file, activation, message execution or another release/model/schema | No |
| A supported custom chain reaches execution or verification | Blocking | | Immutable validation, Task Hook approval, actual native result or complete saved-state comparison is omitted | Keep Core Data Loader approval and all existing result and preservation gates. Observe unspecified importer defaults separately from requested values and explicit clears. A supported profile does not prove import success, rollback or message delivery | No |

## All-New Messaging Qualification Boundary

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| All-new messaging is requested outside an existing bounded profile | Blocking | assess_cmk_all_new_messaging_scope,resolve_cmk_composition_parent_references,match_cmk_composition_relationship_evidence | Any requested source/variant/component or exact package-new edge remains unqualified; authored native key coverage alone is being treated as a supported profile | Retain Email and all requested new definitions and Inactive connections. Report each provider-to-delivery, provider-to-connection, new-definition-to-inbound/outbound and delivery-to-outbound edge independently. Use Composition Parent Reference Dispatch and reuse applicable supported contracts or exact-edge qualification through match_cmk_composition_relationship_evidence. An intended parent is not a missing saved ID; its import edge still needs the current source-qualified construction contract. Do not expand File Export evidence, substitute saved definitions or use a row count as qualification. Native acceptance and saved-state verification remain separate pending evidence | No |

## Provider Composition Design

These are FSCR package policy checks, not claims of Oracle importer behavior.
The invoking Run Book owns the accepted local business row vector and its
explicit task-rule exception decisions. Current Fusion facts remain owned by
the existing reference resolvers; a declared row is not proof of saved setup.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A requested package contains related rows | Blocking | | Build a dependency graph using exact typed native parent keys and field mappings. Each edge must resolve to exactly one verified existing parent or one intended parent in this same task package. Missing, duplicate, conflicting or cyclic parents block the complete package. Never equate customer location, physical location, B2B account and master-account identities or invent generated IDs | Retain per-edge parent source, native key/column mapping, exact target/task and evidence fingerprints; report the precise failing row/relationship | No |
| A package-new parent outside Reusable Component Relationship Contracts is intended in this package | Blocking | | No applicable supported construction contract, including the explicitly selected existing-provider custom XSL variant, Existing Message New Provider Construction Profile or Active File Export Provider Construction Profile, applies, and neither current same-target native relationship qualification nor an explicit recorded task-rule waiver accepting this exact unqualified edge is present. Example counts, graph readiness, metadata order and a broad package request do not qualify same-package parent resolution. Never borrow a cross-task or unfinished-import parent | Apply Reusable Component Relationship Contracts and Supported Same Package Custom XSL Relationships first, including the exact existing-provider variant when requested; unsupported package-new edges retain Provider Composition Qualification and their exact evidence or exception requirements. General CSV documentation alone is not qualification. Keep an unqualified edge blocked unless the existing Task Hook exception path permits the exact experimental attempt; retain its original overridden status through preview and result | No |
| A component contract supports the requested scope | Blocking | | Another component's defaults, transport, direction or activation choices are copied into this row, or an unrelated row is added to satisfy an example | Apply defaults per component only; retain explicit field states and require all requested connections Inactive and routing Disabled within existing composition profiles; only native_new_provider_active_file_messages_fsm and native_new_provider_active_email_messages_fsm may retain explicitly requested Active after its dedicated eligibility/conflict gates | No |
| Any row or reference is blocked | Blocking | | The request is silently split, a row is omitted, or existing configuration is replayed/recreated to satisfy a package shape | Return complete row-level findings and one next action; changing scope requires an explicit user decision and a fresh immutable preview | No |


## Provider Composition Qualification

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A relationship outside the supported component and custom XSL construction contracts is claimed as verified support | Blocking | | The evidence bundle lacks exact task, supported operation, parent/child BOs, native key and reference columns, parent source, target release/model/schema fingerprints, rule/source fingerprints, immutable package fingerprint, actual terminal native result, per-object diagnostics or complete saved-reference/preservation comparison | Classify each relationship separately. Verified requires compatible inspectable native acceptance and saved-state evidence. Experimental means a permitted exact-scope test lacks that evidence. Unsupported means source-backed rejection or absent mapping; preserve the reason. Keep absent evidence experimental or blocked, never verified from a historical statement or registry readiness | No |
| A child references an existing parent | Blocking | | The selected component lacks a supported native parent representation, its current parent identity/ownership is unresolved, or an unrequested parent row is copied from the baseline | Use the owning component profile and its current resolver to qualify exact parent keys, eligibility and any required context row. For an existing supported representation, do not require a previous project import receipt or a prior saved instance of the new child. Unsupported context-row variants still need their own contract; do not infer them from another task, metadata order or an upload acceptance | No |
| A governed experimental relationship is requested | Blocking | | An exact-edge exception is missing, deterministic checks fail, or an exception is being used to waive unsupported mapping, ambiguous identity, authorization, package integrity or immutable approval | Retain the original finding and explicit scope in the existing Task Hook exception workflow. A waiver permits the governed attempt only; it is not capability evidence, execution approval or authority to invent field mappings. Reconcile actual saved references after the attempt | No |
| Release, model, native mapping or rule source changes | Blocking | | Prior qualification is reused without confirming compatibility with the selected target and operation | Invalidate affected evidence only, retaining unaffected results. Resolve compatibility through existing declared lookup and artifact routes; do not infer release-wide support or issue an additional exploratory call | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CMKSP.COMPOSITION_DESIGN | decision | 402 | design_enforcement | passed->CMKSP.COMPOSITION_PACKAGE;blocked->CMKSP.COMPOSITION_ISSUES | CMKSP.COMPOSITION_REFERENCES | stop | Only the selected composition: apply All-New Messaging Qualification Boundary when applicable, then Active File Export Provider Design or Existing Message New Provider Design for its explicitly selected profile, Reusable Component Relationship Contracts, Supported Same Package Custom XSL Relationships, Provider Composition Design and Provider Composition Qualification to the complete requested row dependency graph. Supported component/projection construction needs no historical customer bundle; other package-new edges retain qualification or explicit exact-edge exception requirements. Fixed example counts do not select or split the package; no mutation |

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

## Assisted Delivery Design

Historical reference only; no new setup execution is authorized.

Public product source: [Define Delivery Methods, Oracle 26D](https://docs.oracle.com/en/cloud/saas/supply-chain-and-manufacturing/26d/facmm/define-delivery-methods.html).
The historical task record retains the original operator instructions and
approval; these rules qualify that already declared route.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Assisted new method | Blocking | | Provider is predefined, current name absence is not established or identity is ambiguous | New methods require a user-defined provider and a unique selected name. Keep strict create intent; do not reuse/update a name collision silently | No |
| Assisted predefined-provider update | Blocking | | Request includes fields beyond the existing URL, username/password change documented for predefined providers | Permit only that documented existing-method update; do not change type, recipient, PDF flag, attachments or add a method | No |
| Assisted PDF setting | Blocking | | Requested setting is not Email, is not an explicit boolean, or another setting is being substituted | Preserve the exact Email option and its sole-attachment PO PDF condition; explicit false is valid. Do not turn FileExtension into PDF behavior or discard Attach Payload | No |
| Assisted credential setup | Blocking | | Raw credential supplied, operator cannot enter values directly in Fusion, or new authenticated delivery has no credential-entry action | Use direct operator entry in Fusion, without chat/DOM/screenshot capture; preserve existing credentials only when not replacing. Do not infer CSF semantics or lower the security choice | No |
| Assisted field update | Blocking | | Supplied nonsecret setting cannot be represented by the selected current documented screen or an update would change identity/type implicitly | Preserve every supplied choice, require the applicable current screen fields and include each intended result in private fieldExpectations. Stop only the unsupported field, never silently drop it | No |
| Assisted retry and verification | Blocking | | Prior attempted save is uncertain, the preview changed, or verification is being used to authorize another save | Reopen and reconcile through assisted_delivery_verify. Preserve action uncertainty separately; new review/approval is required for any later deliberate mutation | No |

## Assisted Provider, Connection and Integration Design

Historical reference only; no new setup execution is authorized.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| configure_service_provider | Blocking | | Current create name collides, user-defined requirement fails, mandatory screen fields are missing or changes exceed the selected provider's editable fields | Preserve exact current provider scope and use its actual eligible type/ID-type choices; no invented defaults or duplicate provider | No |
| configure_provider_connection | Blocking | | Direction/document/provider/message scope disagrees, primary outbound delivery is missing, inbound delivery is supplied, or an active-definition conflict exists | Reconcile exact current scope and apply existing direction/activation rules before preview; no implicit old-definition deactivation | No |
| configure_event_integration | Blocking | | External environment/event/target is ambiguous, a different event substitutes for CMK, or requested activation lacks exact review | Bind actual source/event/destination and mappings privately, test connections and review exact activation before operator action; never guess event identifiers | No |

## Transformation Source Export Gate

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Source-only package export | Blocking | qualify_cmk_transformation_source_export | Current source/descriptor/destination qualification is missing, intent changed, or exact-operation approval is absent or mismatched | Follow Qualification and approval in references/transformation-source-export.md. Without approval return the exact immutable preview only. With matching approval return a one-action Run Book/Core client handoff. Never dispatch from a lookup or treat prior export/import approvals as approval for this action; leave all setup writes on FSM/Data Loader | No |

## Existing Message New Provider Design

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Explicit existing-definition/Email construction profile | Blocking | qualify_cmk_existing_message_provider_composition | Any component, current existing-message ownership/eligibility, intended native key, native schema, collision or selected scope check fails | Accept supported_new_provider_existing_messages only for the complete Existing Message New Provider Construction Profile. For the Active Email variant additionally require check_cmk_new_provider_active_connections and the qualified Email-specific saved representation evidence. This independently authored profile supplies the new-provider/Email/existing-definition edge contract; it is not File Export evidence generalized to Email. Keep complete request, normal Task Hook/approval and native/readback gates. Record authored construction support separately from native acceptance and saved-state verification | No |

## Active File Export Provider Design

The selected profile applies the following canonical design rules and both
independently bound lookup requirements through CMKSP.COMPOSITION_DESIGN.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Explicit Active File Export new-provider composition | Blocking | qualify_cmk_active_file_provider_composition | Any current provider/definition/delivery/status eligibility, all-status collision, intended active-scope uniqueness, native field/edge or immutable coverage check failed; another profile's Inactive result is substituted | Accept supported_new_provider_active_file_messages only for the exact selected projection. Current canonical seeded-definition eligibility and exact Active-to-OverrideStatus evidence are independent of absence checks. Complete public/native provider absence and zero all-status child references qualify only the new-provider conflict boundary; never extend this evidence to existing providers or treat it as message eligibility. Keep Core Task Hook/approval, one submission and full six-object readback; no deactivation, status downgrade, routing change, transmission, scope split or new write route | No |
| Explicit Active File Export profile before immutable handoff | Blocking | check_cmk_new_provider_active_connections | Current exact Active code, complete all-status collision evidence or intended active-scope uniqueness is missing, stale or conflicting | Stop before package approval; retain the full intent and precise conflict. Provider absence does not waive independent definition eligibility and cannot replace complete child-reference coverage | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| qualify_cmk_active_file_provider_composition | Only native_new_provider_active_file_messages_fsm before composition design and immutable handoff | Exact current selected projection eligibility, native model/field/edge qualification and independent canonical seeded-definition evidence with request/target/source fingerprints | ora_reference_lookups.md |
| check_cmk_new_provider_active_connections | Only native_new_provider_active_file_messages_fsm or native_new_provider_active_email_messages_fsm before composition design and repeated final Task Hook | Current exact Active code, complete public/native namespace and all-status reference absence, unique intended provider/document/direction scopes and exact artifact binding | ora_reference_lookups.md |
