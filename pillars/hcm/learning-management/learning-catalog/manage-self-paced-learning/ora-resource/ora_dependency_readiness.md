# Self-Paced Learning Dependency Readiness

## Existing-item Evaluation addition

For the dedicated `existing_evaluation` request and standalone learnerFeedback
capture, use [existing-item Evaluation](../references/existing-item-evaluation.md).
Validate only one qualified learnerFeedback POST (empty collection) or PATCH
(single unconfigured ORA_NONE record) linked by the existing parent
number, with all unrelated sections empty. Parent-create defaults, main-content
creation rows and creation import keys do not apply. Require fresh same-user
access, complete protected-state/zero-usage and empty-feedback checks, current
registration/LOVs/questionnaire, exact captured rows, one Core approval, final
drift check and receipt-bound load/feedback/preservation readback. No direct REST,
write retry, automatic rollback, parent recreation or implicit indexing is selected.



## Repository source dependency

For repository-file creation, the declared preparatory step in
[repository content](../references/repository-content.md) requires the active
project/Run Book, verified target/principal and a current authorized repository
reader able to resolve/list the selected scope and download actual bytes.
An already accessible mounted share is also supported. Missing integration,
account mismatch, partial listing or denied download is a classified blocker;
neither a browser session nor Fusion authentication substitutes for it. This
dependency is not required for learner web links or existing local attachments.

## Standalone audience load

For a captured standalone `learningItemAudiences` section, follow
[catalog visibility and audiences](../references/catalog-visibility-and-audience.md).
Validate only the exact missing Person/User Group association rows with
`self_paced_audience_load.validate_capture`; do not require parent/content rows
or apply parent-creation defaults to this dependent load. Resolve current standalone
registration, Private receipt-bound parents, exact references and scoped access.
Active groups with ORA_NEEDS_PROCESSING produce a membership-readiness warning.
Absent manual audience audits and audience-only person-profile mappings use the
bounded Fusion-enforcement assessment; explicit denials or failed reads block.
Core owns the one retained approval and submission. No direct audience REST writes.
Other captures retain the parent/content rules below.


Current session behavior follows [current-execution.md](../references/current-execution.md):
accepted proposal conversion, exact Core capture, one final Core approval and
receipt-bound recovery. Archive-byte examples apply only to historical receipts.

Evaluate dependencies per operation and per row. A conditional dependency that
does not apply is Not Required and must not block an unrelated operation.
The order below governs execution preparation. Local preliminary proposals may
retain unresolved dependencies; missing target/context prevents live checks.
Once the declared route's required context is available, collect applicable
evidence early and require it before the final approval preview.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Applicable profile and CAP readiness | Resolve applicable effective/configured profile values through the shared owner, validate existing CAP through its integrated read workflow, and retain separate migration, assignment-management, intended-role and learner-audience gates |
| 2 | Data Loader BC REST registration | Resolve learningSelfPacedItems through core.data-loader and validate the current template, components, and selected operation |
| 2.1 | Parent write-contract evidence | Supply current target-bound loader columns/actions and description REST metadata through resolve_self_paced_loader_registration; record metadata blockers from the mandatory Self-Paced write checker before approval |
| 3 | Direct REST evidence | Use REST only for reads or an operation-specific exception named by the task skill |
| 4 | Exact current target | Resolve a duplicate check or existing item through an exact finder and returned opaque link |
| 5 | Requested references | Resolve only owner, language, lookup, profile, questionnaire, list, and DFF evidence used by this row |
| 6 | Fresh state | Re-read current state before Data Loader approval; retain immediate pre-write checks only for Direct REST exceptions and compare its fingerprint |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| SPL-DEP-EARLY-PREFLIGHT | Signed-in operation access and applicable foundations | Yes | After execution intent normalization with target and required route context; final artifact validation before exact approval | Lookup | task behavior contract and task-owned references/access-contract.json and foundation-contract.json | resolve_self_paced_preflight | Functional grants, object scope, learner audience, HCM person scope and loader access are independent | Proposals may retain unresolved evidence; missing, unverified or unsupported required checks block execution approval; only loader_access and the declared self-paced audience/person-only scoped assessments may continue with their warnings | Source, evidence time, affected row/scope, status and next action |
| SPL-DEP-TEXT-FIELDS | Objective and Ideal Learner target capability and final root mapping | Conditional | Supplied/generated text in create/update, regardless of optional scope flags | Lookup | Existing shared REST Describe and Data Loader registration/template/attribute readers | resolve_self_paced_text_fields | No release-number defaults; current metadata, exact values and approved omissions bind final artifact validation; capability never establishes provider-item edit permission | Resolve unverified metadata, correct invalid text or explicitly accept confirmed unsupported-field omissions | Per-field status, operation, length, request binding, timestamps and capability/decision/artifact fingerprints |
| SPL-DEP-LOADER | learningSelfPacedItems Data Loader registration and operation | Yes | Any create or update mutation | Lookup | Current target Data Loader business-object metadata, template, components, and operation contract through core.data-loader | resolve_self_paced_loader_registration | Taxonomy metadata and raw REST Describe do not prove that the business object or selected operation is registered | Correct the registration or select only a documented operation-specific exception | Exact discriminator, template, components, selected operation, and evidence fingerprint |
| SPL-DEP-PARENT-TYPE | Parent learning subtype and create-required metadata | Conditional | Parent POST | Lookup | Current root loader attribute details and the root learningItemType Describe LOV through existing read owners | resolve_self_paced_parent_type | Child content.type does not supply the required parent learning format; loader ORA_W applies even when REST mandatory is false | Resolve one enabled effective parent format and serialize it before final artifact validation; clarify ambiguity | Root learningItemType, complete loader attribute details and row-bound parent lookup evidence |
| SPL-DEP-REST-CONTRACT | learningSelfPacedItems wire contract | Conditional | Read-only REST or a named Direct REST exception | Satisfied | Oracle public REST documentation and sanitized raw target Describe with 20 resource nodes, 410 attributes, 77 LOV-decorated attributes, and 300 queryable attributes | | Parent and child reads, activation PATCH, publish, reprocess, delete, exact finders, and content routes are operation-specific evidence | Select a supported read or listed exception and follow returned links | Route, method or action, request fields, response fields, and child links |
| SPL-DEP-IDENTITY | Exact item identity and state | Conditional | Create collision check or any operation on an existing item | Lookup | Current target learningSelfPacedItems collection and returned links | resolve_self_paced_identity | A unique target and fresh state are required for correct planning and readback | Supply an exact number or technical ID | Identity, returned item link, current state, usage, content, processing state, and fingerprint |
| SPL-DEP-OWNER | Worker or PublicWorker owner identity | Conditional | Owner is supplied or the approved request requires owner validation | Lookup | Read-only Worker and PublicWorker resources available on the target | resolve_self_paced_owner | A display label alone is not a safe writable identity | Supply person number, username, work email, or sufficiently exact identity | Exact person evidence and writable target identifier |
| SPL-DEP-LANGUAGE | Enabled content languages | Conditional | Language is supplied | Lookup | Current target naturalLanguagesLOV with EnabledLanguageFinder | resolve_self_paced_language | A user-facing label is not necessarily the REST code or serialization | Choose one or more readable language names or existing codes | Language codes, names, enabled state, complete target-bound list and serialization evidence |
| SPL-DEP-LOOKUP | Enabled target lookup values | Conditional | Status, visibility, content type, reason, or another lookup-backed field is used | Lookup | Exact commonLookupsLOV route declared by current target metadata | resolve_self_paced_lookup_value | Describe identifies lookup types but not the target's current enabled values | Supply the intended business meaning | Lookup type, code, meaning, enabled state, and validity |
| SPL-DEP-CATALOG-PROFILE | Catalog Administration Profile and audience | Conditional | Private visibility, publish readiness, or demo default profile is needed | Lookup | Current target learningCatalogProfiles read contract | resolve_self_paced_catalog_profile | Publishing and demo defaults must not guess a target profile | Supply an exact profile or request the single verified default | Profile number, ID, name, status, visibility, default flag, processing state, and audience evidence |
| SPL-DEP-QUESTIONNAIRE | Questionnaire reference | Conditional | Content uses a questionnaire | Lookup | Current target questionnaire read contract | resolve_self_paced_questionnaire | A referenced questionnaire must exist and be compatible | Supply subscriber, code, and applicable version | Exact questionnaire identity, status, subscriber, purpose, and version |
| SPL-DEP-HCM-LIST | HCM list identity and active state | Conditional | A filtered list is selected | Lookup | Current target hcmLists read contract | resolve_self_paced_hcm_list | List lookup proves identity, not Learning association semantics | Supply ListId or exact name plus Subscriber and ObjectName | ListId, Name, Subscriber, ObjectName, ListScope, and active-state evidence |
| SPL-DEP-DFF | WLF_LEARNING_ITEM DFF definition | Conditional | Every proposed create or update, even without supplied custom values | Lookup | Current target returned DFF link or Describe metadata | resolve_self_paced_dff | Environment-specific segments are not portable | Supply the intended context and segment values | Context, exact segments, types, value rules, and target timestamp |
| SPL-DEP-CONTENT-STATE | Content and asynchronous processing state | Conditional | Publish, replace, reprocess, content delete, or readback depends on content readiness | Lookup | Current item content links and changeRequests | resolve_self_paced_identity | An accepted request is not proof that required content finished processing | Wait for bounded reconciliation or correct the content state | Content identity, status, binary state, processingStatus, process identifiers, and timestamps |
| SPL-DEP-PROFILE-OPTIONS | Applicable profile options | Conditional | A profile trigger in ora_design_enforcement.md applies during execution preparation | Lookup | Application Profile Option Foundation shared service | read_self_paced_profile_options | Each triggered effective/configured setting and prerequisite must be resolved before the final approval preview or dependent execution | Read applicable values once target/context is resolved; preliminary proposals may retain unresolved findings; omit satisfied options from the dialog and include exact changes in approval and readback | Code, trigger, scope, values, prerequisite status and evidence timestamp |
| SPL-DEP-CAP-READINESS | Applicable CAP readiness | Conditional | CAP reference, private access, default CAP or unified listing is requested | Lookup | hcm.learning-management.learning-catalog.manage-catalog-administration-profiles supported read workflow | resolve_self_paced_cap | The CAP identity and active state must be validated through its owner | Use the integrated CAP read workflow; verify intended-administrator access separately | Verified CAP identity, state, visibility, processing, timestamp and separate access evidence |

## Dependency Classification

| Result Category | When Used | Can Continue? |
|---|---|---|
| Ready | Every applicable mandatory dependency has one exact current result | Yes, but a mutation still requires fresh approval |
| Blocked | An applicable contract, exact identity, current value, or reference is missing or ambiguous | No for the affected operation or row |
| Not Required | The conditional dependency does not apply to this operation or row | Yes without running that lookup |

## Task Nodes

Apply the [Run Book handoff contract](../../references/runbook-handoff.md)
when evaluating this resource. For Data Loader, refresh dependencies and
current-state evidence before artifact approval, not on later submission.
Missing execution evidence is a task blocker, not a prohibition on planning
the Run Book. Accepted initiation is in progress; monitor automatically under
ora_error_handling.md unless stopped or submit-only was requested. Resume the
same retained receipt on a later status request. Direct REST exceptions retain
their own immediate pre-write checks and approval.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SPL.CHECK_DEPENDENCIES | decision | 20 | resolve_dependency | ready->SPL.RESOLVE_REFERENCES;not_required->SPL.RESOLVE_REFERENCES;blocked->SPL.HANDLE_ERROR | SPL.VALIDATE_INPUT | stop | After execution input validation and before references, defaults, or the final approval preview |
