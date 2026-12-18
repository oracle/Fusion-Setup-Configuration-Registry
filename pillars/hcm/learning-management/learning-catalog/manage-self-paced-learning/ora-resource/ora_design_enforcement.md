# Self-Paced Learning Design Enforcement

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



## Immediate deactivation

Apply [deactivation](../references/deactivation.md) for operation `deactivate`:
single Active non-provider item, current CAN_DEACTIVATE, enabled reason,
today in the discovered Fusion administrator timezone, qualified date transport,
and exact Core capture/approval. Send inactive date/reason and optional comment;
never send ORA_INACTIVE directly. Preserve all content and attachment identity.
Disclose complete usage metrics and visible dependencies in the Core preview;
nonzero counts do not block eligibility. For used/dependent items require a
receipt-correlated successful inactivation change request at completion.
Pending/failed or uncorrelated background changes cannot count as completed.
Future scheduling, provider items, reactivation and deletion stay blocked.

## New URL publication

Follow [URL publication and recovery](../references/url-publication-lifecycle.md)
using current target, content, access, identity and captured-input checks before
Core approval. Missing local history, prior successful loads or historical
publication proof do not block ordinary supported creation. The URL intent
checker preserves accepted status and staged phase integrity. Include the
publication notice in the preview; independently verify the resulting item.
Optional Draft/activation staging requires explicit selection and separate
approvals. Current target denials and same-item uncertainty still block. Retain
Pending Processing receipts and use their recovery contract; unrelated historical
failures must not disable new independent creates.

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

Current execution is bounded by [state and verification](../references/state-and-verification.md).
Rows describing standalone children, content actions or destructive lifecycle
retain source requirements for qualification; they do not enable a Direct REST
mutation exception or bypass the current SPL snapshot gate.


These gates apply before the final approval preview for each operation and row,
after validation, dependency classification, lookups and defaults. A preliminary
proposal may retain unresolved findings under ora_input_validation.md; it never
passes these gates or authorizes a write.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Route readiness | Confirm exact Data Loader registration, template, components, and operation or one named Direct REST exception |
| 2 | Content integrity | Confirm content intent, source, type, processing state, and required references agree |
| 3 | Identity and freshness | Resolve one exact target or duplicate check, follow returned links, and freeze a fresh fingerprint |
| 4 | Reference readiness | Confirm only the owner, language, lookup, profile, questionnaire, list, and DFF dependencies this row uses |
| 5 | Lifecycle and history safety | Apply the supported state transition, assignment, transcript, prerequisite, and where-used rules |
| 6 | Row isolation | Exclude invalid rows; accepted or unverified independent items do not block later creates, including generated numbers. Honor an explicit batch stop_on_uncertainty policy for uncertain submissions; same-item uncertainty and dependent prerequisites still block |
| 7 | Approval | Show exact effects and omission choices and require approval for the immutable fingerprint |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Parent deep insert with content | Blocker | resolve_self_paced_loader_registration | The artifact sends status or autoCommit, or final readback does not show Active content and the format-specific commit mode: P for imported SCORM 1.2/2004, cmi5, uploaded AICC and AICC URL; Y for Web URL, PDF, video and presentation | Omit both fields; verify derived values using references/file-content-dataloader-procedure.md and references/web-url-create-contract.md. Exact-metadata pending ZIP reconciliation permits processing only, never final settlement or indexing | Yes |
| Parent POST/PATCH final artifact | Blocker | resolve_self_paced_loader_registration | Current captured-input validation (or historical archive checker) is blocked, missing, stale, or bound to different captured values, metadata, target or intent; catalog readiness alone is insufficient | Complete references/write-contract.md checks and existing foundation/text-field/lifecycle gates before the single loader approval; record the exact passing checker result under SPL.ENFORCE_DESIGN; no direct REST fallback | Yes |
| Parent create subtype | Blocker | resolve_self_paced_parent_type | A parent POST lacks required values or current row-bound parent subtype evidence, or the final artifact differs from the resolved parent type | Resolve and serialize learningItemType separately from child content.type, include root create-required metadata, then rerun the final artifact checker before approval | Yes |
| Standalone child create exception | Blocker | resolve_self_paced_lookup_value | Current child Describe requires status or autoCommit and the exception payload omits or misstates them | Correct the exception payload using the current child contract | Yes |
| Create or add content | Blocker | resolve_self_paced_lookup_value | Content type, source, URL, binary metadata, provider, language, scoring, questionnaire, or completion configuration is missing or inconsistent | Correct the content definition before the final approval preview; retain unresolved fields in a preliminary proposal | Yes |
| URL content readiness | Blocker | | Learner URL format is invalid or target content mapping is unresolved | Validate syntax locally under references/url-reachability.md. Do not access the destination or require reachability/learner-access evidence; licensed content is allowed. Retain applicable Fusion processing checks. | Yes |
| Activate | Blocker | resolve_self_paced_identity | Current Draft identity, writable loader status/effectiveOf mapping, complete content/impact evidence or independent processing is unresolved | Use the separate Data Loader activation contract; verify Active/N/Y, exact parent/content preservation and processing independently | Yes |
| Publish content | Blocker | resolve_self_paced_identity | Required item metadata or content is missing, unsupported, failed, or still processing, or the request treats publish as UI activation | Keep the item in draft until readiness is verified and keep publishing distinct from activation | Yes |
| Private publish | Blocker | resolve_self_paced_catalog_profile | No exact active compatible catalog profile or audience evidence is available | Resolve the profile and audience before a separate publish preview | Yes |
| Replace content | Blocker | resolve_self_paced_identity | Active or completed assignments and the replacement's learner impact are unknown or not disclosed | Read usage and preserve completion/history semantics before approval | Yes |
| Reprocess | Blocker | resolve_self_paced_identity | The content type or current processing state is ineligible, or exact action parameters are unresolved | Correct eligibility and use only the documented returned-item action | Yes |
| Lifecycle transition | Blocker | resolve_self_paced_lookup_value | The target status or reason is not an exact enabled target value or the task behavior contract disallows the transition from current state | Select an eligible state and required reason | Yes |
| Delete content | Blocker | resolve_self_paced_identity | The parent is not in the supported inactive state, or assignment and completion effects are unresolved | Inactivate first when eligible and preserve required history | Yes |
| Delete parent | Blocker | resolve_self_paced_identity | Assignments, transcripts, prerequisites, communities, topics, other where-used relationships, or completion-preservation behavior remain unresolved | Use a safe lifecycle action or obtain an authoritative deletion contract | No |
| Owner supplied | Blocker | resolve_self_paced_owner | Owner identity is missing, ambiguous, inactive, inaccessible, or incompatible with the writable field | Supply one exact current person identifier | Yes |
| Language supplied | Blocker | resolve_self_paced_language | A required language is missing, ambiguous, disabled, or cannot be serialized as the target schema expects | Choose one or more enabled content-language names | Yes |
| Questionnaire supplied | Blocker | resolve_self_paced_questionnaire | Questionnaire is missing, ambiguous, inactive, or incompatible by subscriber, purpose, or version | Select one compatible active questionnaire | Yes |
| Extensible attributes supplied | Blocker | resolve_self_paced_dff | Context differs from WLF_LEARNING_ITEM or a segment is not current, writable, or value-valid on the target | Refresh target metadata and correct the segments | Yes |
| Filtered list selected | Blocker | resolve_self_paced_hcm_list | List identity, active state, subscriber, object, name, or scope is missing or incompatible | Supply one exact active compatible list | Yes |
| Filtered-list association write | Blocker | | The association is not exposed by the confirmed learningSelfPacedItems schema | Do not execute without an authoritative write contract | No |
| Demo preview | Blocker | | Generated provenance is absent, selected content is incompatible, or verified target limits and any batch split are undisclosed | Review source-derived format suggestions or collect the unresolved format choice; validate the selected format and source; preserve the full requested count and approve exact batch manifests | Yes |
| Objective and Ideal Learner persistence | Blocker | resolve_self_paced_text_fields | Target capability is unverified, text is invalid, an unsupported-field omission is unaccepted, or final root DAT values differ from the preview | Resolve per-field capability and length, show persisted versus omitted text, and validate exact Core captured input before its single approval; archive bytes apply only to historical contracts | Yes |
| Any mutation | Blocker | resolve_self_paced_identity | Current fingerprint differs from the approved fingerprint or the opaque returned link is unavailable | Re-read, rebuild the delta and preview, and obtain new approval | Yes |
| Multi-row mutation | Blocker | | A row lacks independent validation, evidence, fingerprint, approval state, or planned result handling | Complete or exclude the row before aggregate approval | Yes |
| Mutation route | Blocker | resolve_self_paced_loader_registration | A create or update bypasses core.data-loader, a Direct REST mutation is not a named exception, unsupported-operation evidence is absent, or the request relies on user-facing upsert, a manufactured item hash, an undocumented field, or inferred concurrency protection | Use the bounded Data Loader contract; retain unqualified operations as blockers | No |
| Applicable profile options | Blocker | read_self_paced_profile_options | Required current values or prerequisite evidence are absent; a proposed change lacks exact approval, supported level/value, or configured and effective readback | Evaluate only triggered options; record already-correct values as satisfied and omit them from the dialog. Preserve values unless the approved design requires change. Use only core.fusion-api.apps-common.profile-options and verify dependent surfaces before continuing | Yes |
| Profile ORA_WLF_ENABLE_DL_API: Self-paced learning is created or managed through the unified catalog experience. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set the Site value to Y. On first enablement, block catalog creation until the one-time Digital Learning Migration prerequisite is complete. | Yes, through the profile-options owner |
| Profile ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD: The unified Redwood catalog listing or CAP-based administration is used. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Create or validate the applicable CAPs first, then set the Site value to Y; verify access with an intended catalog administrator. | Yes, through the profile-options owner |
| Profile ORA_WLF_SS_CATALOG_SEARCH_MODE: Catalog search behavior is being designed or tuned for self-paced learning. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Ask whether search should favor broader recall, balanced matching, or tighter precision; preserve the current value unless the user approves a change, then test representative searches. | Yes, through the profile-options owner |
| Profile ORA_WLF_ALLOW_RETAKE_REDWOOD_PAGES_ENABLED: The business requires learners to retake eligible completed self-paced learning. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set only after the retake policy is agreed; keep this decision separate from renewal and assignment rules. | Yes, through the profile-options owner |
| Profile ORA_WLF_DISABLE_INCIDENT_REPORTING: Self-paced or content-based learning is in scope. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Align the value with the support operating model. Warn before disabling learner incident reporting when no alternate support route is defined. | Yes, through the profile-options owner |
| Profile ORA_WLF_ROLLUP_ON_COMPLETION: SCORM or cmi5 content is used. | Completion policy | read_self_paced_profile_options | Profile definition or complete value reads fail, are ambiguous, or return unsupported values | For uploaded-file creation, preserve Y, N or a confirmed unset configuration. Completion timing is not an upload prerequisite; never infer a runtime default or require Site Y. Follow references/cmi5-content.md completion-policy contract and validate learner completion separately. Requested profile changes retain the profile-options owner and separate approval. | Yes, through the profile-options owner |
| Profile ORA_WLF_ELEARNING_AICC_ENABLE_EXTERNAL_PLAYER: An AICC package requires external-player behavior. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the current/default value unless the approved AICC design or Oracle Support justifies a change. | Yes, through the profile-options owner |
| Profile ORA_WLF_ELEARNING_PLAYER_VERSION: Content compatibility requires a specific player version. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the current value unless documented compatibility evidence requires a change. | Yes, through the profile-options owner |
| Profile ORA_WLF_HACP_ENABLE_429: HACP/AICC traffic requires 429 handling. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: do not change proactively; apply only to the documented use case. | Yes, through the profile-options owner |
| Profile ORA_WLF_HACP_SET_CORS_HEADER: An approved HACP/AICC integration requires different cross-origin behavior. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: do not change without specific evidence and security review. | Yes, through the profile-options owner |
| Profile ORA_WLF_JWPLAYER_VERSION: Video compatibility requires a specific JW Player version. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the current value unless documented compatibility evidence requires a change. | Yes, through the profile-options owner |
| Profile WLF_SCORM_AUTO_COMMIT: A tested SCORM package requires a non-default commit strategy. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the default unless content testing or Oracle Support provides evidence; retest progress and completion persistence. | Yes, through the profile-options owner |
| Profile WLF_SCORM_COMMIT_INTERVAL_CNT: A tested SCORM package requires count-based commit tuning. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the default unless a measured and approved requirement exists; retest persistence and performance. | Yes, through the profile-options owner |
| Profile WLF_SCORM_COMMIT_INTERVAL_SEC: A tested SCORM package requires time-based commit tuning. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the default unless a measured and approved requirement exists; retest persistence and performance. | Yes, through the profile-options owner |
| Profile ORA_WLF_UPLOAD_PLAYER_LOGS: Oracle Support requests player logs for troubleshooting. | Conditional | read_self_paced_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Diagnostic only: enable for the approved bounded period, do not retain sensitive log content in FSCR artifacts, and restore the prior value afterward. | Yes, through the profile-options owner |
| CAP-based administration or unified listing | Blocker | resolve_self_paced_cap | Applicable CAP is missing, unusable or unresolved, or intended-administrator access lacks independent evidence | Validate the CAP through its integrated read workflow before setting ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD Site Y; do not infer contributor privileges from CAP readability | Yes, through owning workflows |
| Profile rollout prerequisite | Conditional blocker |  | A live content create, activation or processing request depends on digital-learning runtime behavior and the applicable migration, synchronization or intended-role evidence is absent or inconsistent | Digital Learning Migration state does not block REST Business Object registration, template generation, read-only assessment or draft planning. Before the first dependent live content operation, verify the target's runtime gate when applicable; Site Y value alone does not prove completion. Preserve an endpoint HTTP 400 as environment evidence and continue independent registration work. The migration execution contract is outside this task (LC-PREREQUISITES). | Yes, through the prerequisite owner |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_self_paced_parent_type | Every parent POST | Exact parent code, requested format, current enabled/effective lookup match, row binding and source evidence | ora_reference_lookups.md |
| resolve_self_paced_text_fields | Supplied or generated Objective and Ideal Learner in create/update | Per-field capability, exact text, target length, accepted omissions and final artifact mapping proof | ora_reference_lookups.md |
| resolve_self_paced_loader_registration | Any create or update mutation | Exact registration, template, components, selected operation support, and metadata fingerprint | ora_reference_lookups.md |
| resolve_self_paced_identity | Existing-item operation, collision check, lifecycle or usage decision, content processing, and mutation freshness | Exact identity, returned links, current state, usage, processing state, and fingerprint | ora_reference_lookups.md |
| resolve_self_paced_owner | Owner is supplied | Exact active accessible person and writable identifier evidence | ora_reference_lookups.md |
| resolve_self_paced_language | Language is supplied | Exact enabled natural-language codes, names, and serialization evidence | ora_reference_lookups.md |
| resolve_self_paced_lookup_value | A lookup-backed field or lifecycle transition is used | Lookup type, exact enabled code, meaning, validity, and transition evidence | ora_reference_lookups.md |
| resolve_self_paced_catalog_profile | Private publish or demo default profile is used | Exact active usable profile, default flag when applicable, processing state, and audience evidence | ora_reference_lookups.md |
| resolve_self_paced_questionnaire | Content references a questionnaire | Exact active compatible identity, subscriber, purpose, and version | ora_reference_lookups.md |
| resolve_self_paced_hcm_list | A filtered list is selected | Exact active compatible list identity and scope evidence | ora_reference_lookups.md |
| resolve_self_paced_dff | DFF values are supplied | WLF_LEARNING_ITEM context and exact current writable segment definitions | ora_reference_lookups.md |
| resolve_self_paced_cap | CAP-based administration, private access, default CAP or unified listing | Exact CAP identity, active/processing state, visibility and timestamp; authorization remains separate | ora_reference_lookups.md |
| read_self_paced_profile_options | An documented profile trigger applies | Exact code, target, configured scope/value, effective value, prerequisite evidence and readback | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SPL.ENFORCE_DESIGN | decision | 50 | design_enforcement | passed->SPL.AUTHORIZE_EXECUTION;blocked->SPL.HANDLE_ERROR | SPL.APPLY_DEFAULTS | stop | Inputs, dependencies, references, and defaults are ready for a final design gate |

## Preapproval readiness policy

The SPL-DEP-EARLY-PREFLIGHT dependency owns the executable access/foundation
assessment. Run its resolver before refinement and final exact-artifact approval;
do not duplicate its rules here. All existing subtype, manager-safety, graph,
date-effective, lifecycle and unsupported-operation gates remain necessary.
Optional activation-only findings do not block a valid Draft; requested optional
children stay visible and individually blocked until resolved or explicitly deselected.

AICC URL creation follows [the URL contract](../references/web-url-create-contract.md): resolve HACP from current enabled metadata, retain the exact launch URL and external-player behavior, and verify its own content association. Do not apply Web-link evidence to AICC or change player profiles implicitly.

Multiple requested creates follow [batch creation](../references/batch-creation.md). Validate every item before one complete Core preview and one approval. Keep per-item import keys, generated identity recovery, content checks and results under the shared load receipt; never replay a partially successful batch.
