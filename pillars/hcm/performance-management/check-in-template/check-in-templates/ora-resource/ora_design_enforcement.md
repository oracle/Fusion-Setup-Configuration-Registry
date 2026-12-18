# Check-In Templates Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Validate payload ownership | Reject generated, derived, and non-updateable fields from write payloads. |
| 2 | Enforce type and lifecycle state | Apply Team Sync, Touchpoints, Performance, and in-use template rules. |
| 3 | Enforce uniqueness | Enforce unique template names, one active Team Sync template, and one default Performance or Touchpoints template. |
| 4 | Enforce dependent-field invariants | Re-evaluate every applicable dependent-field rule after normalization. A contradictory supplied value, including one explicitly requested as a bypass, blocks the run. |
| 5 | Enforce child consistency | Apply review-period, manager-type, eligibility-profile, questionnaire, scoring, goal, topic, and transcript relationships. |
| 6 | Validate actual business-intent mapping | Run the offline semantic validator against the planned values or exact native FSM archive and current prerequisite evidence. |
| 7 | Gate mutation | Require authorization and an exact target identity before create, update, or delete. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Business request names a restricted population | Blocker | resolve_check_in_eligibility_profile | Activation or import would use all workers, an unrelated profile, or no profile instead of a profile that represents the requested population. | Resolve or create the appropriate restricted-population profile before activation or import. Allow a clearly marked, non-activated blueprint to retain all other safe configuration. | Yes |
| Business request names line, project, or other specific manager roles | Blocker | resolve_manager_type | The payload uses all manager types or omits a stated manager role. | Resolve and set the stated specific manager types; ask only if their permissions differ or the business wording is ambiguous. | Yes |
| Business request explicitly selects structured questions or an existing questionnaire | Blocker | resolve_role_questionnaire | The selected role is disabled, a supplied question set or existing selector is omitted, or exact active role/content evidence is absent before import. | Carry stated roles, existing selectors or questions/options, scoring, and visibility into the blueprint. Resolve existing references first and read their complete current content without asking the user to retype it; every supplied selector and any supplied questions must match. Prepare the declared HCM Tool Questionnaire HDL handoff only for content-based creation intent, then resume after approved creation and readback. Do not block an optional questionnaire that remains off. | Yes |
| Business request includes monthly or quarterly cadence | Blocker | resolve_check_in_template_type | The resolved type is not Touchpoints and the source does not explicitly state annual-performance-process-only intent or another conflicting purpose. | Resolve the Touchpoints type. Do not ask a cadence-only request to choose a template type. | Yes |
| Business request requires performance goals, development goals, or general discussion | Blocker |  | The corresponding discussion-topic flags are absent or disabled. | Enable the stated topic flags and, when active goals must be available, enable the applicable goal auto-population behavior. | Yes |
| Request does not explicitly require nudges | Blocker |  | NudgesFlag is enabled solely by a default. | Set NudgesFlag to N unless the requester explicitly requests nudges. | Yes |
| Request states current review period | Blocker | resolve_review_period | AllReviewPeriodsFlag is Y or the resolved period is not active on DateFrom. | Use specific-period mode and the active period on DateFrom. | Yes |
| Request explicitly requires automatic Outlook calendar behavior | Blocker | resolve_check_in_calendar_profile | Any applicable template omits or disables CalendarInviteFlag, silently chooses ICS, or calendar-enabled import lacks current effective Microsoft 365 Calendar or Microsoft Office Calendar evidence. | Set CalendarInviteFlag Y for every applicable template and preserve global scope unless an explicit template exception applies. Resolve the effective profile and offer its owning core workflow's supported approved update when needed. Ask about automated-versus-ICS intent only if the source has not decided it. | Yes |
| Functional automatic Outlook readiness is claimed | Blocker | resolve_check_in_calendar_external_readiness | External AI Agent Studio, Entra, Office365 authorization, profile, role, or requested end-to-end behavior verification is incomplete. | Report template-import success separately from functional readiness and hand off each unresolved Oracle-documented integration step to its owner. | Yes |
| Creating or updating | Blocker |  | Name isn't unique, exceeds 400 characters, or Comments exceeds 4000 characters. | Use a unique valid name and compliant text lengths. | Yes |
| A new template has no explicit user name | Blocker |  | A generic label hides the stated population/purpose or the suggested name does not reflect the reviewed intent. | Propose and disclose a unique population-and-purpose name. Preserve explicit user names and manager roles; do not rename an existing template unless requested. | Yes |
| Creating Team Sync | Blocker | find_check_in_template_by_id | More than one active Team Sync template would exist. | Retain only one active Team Sync template. | Yes |
| Setting a default template | Blocker |  | More than one default Performance or Touchpoints template would exist. | Retain one default template for each applicable type. | Yes |
| Updating an in-use template | Blocker | find_check_in_template_by_id | The change affects questionnaire ID/display, DateFrom, Status, or Performance goal flags prohibited by entity validation. | Limit the change to fields allowed for the current in-use type and state. | Yes |
| Team Sync | Blocker |  | Payload retains fields that are not applicable to Team Sync. | Remove or normalize non-Team-Sync fields and apply maximumEndDate. | Yes |
| Touchpoints | Blocker |  | DisplayGeneralTopicFlag is changed, or TopicsPriorCheckInsFlag is enabled without OpenTopicsNoOfMonths. | Remove the irrelevant change or provide the required month value. | Yes |
| Questionnaire configuration | Blocker | resolve_role_questionnaire | QuestionnaireFlag is Y with neither questionnaire, an association differs from the exact verified role/selector/content match, or its scoring is incompatible. | Resolve exact active questionnaires with complete current content and compatible scoring. Match every supplied selector and any supplied questions, then freeze the verified identity and readback; default the separate completion-action and reciprocal-visibility fields according to their own rules. | Yes |
| Enabled questionnaire role with omitted control preferences | Blocker |  | The applicable ShowMarkAsDoneForWkrQstnrFlag or ShowMarkAsDoneForMgrQstnrFlag is disabled by generic CSV fallback, reciprocal visibility ignores its documented default or explicit privacy, or Hide-until-done is substituted for the completion action. | Apply the enabled-role completion-action default and explicit/disclosed visibility intent. Keep hide-until-done and scoring separate; respect explicit privacy and normalize disabled-role dependencies. | Yes |
| Skills discussion is selected | Blocker | resolve_check_in_skill_subscriber_intersection | The selected developed/developing flags are disabled, subscriber evidence joins different Skill sections, or the actual CSV mapping is unverified or invents includeSkillFlag. | Resolve the same active Person Skill section and both semantic subscriber assignments through the owning provider. Use verified DevelopedSkillFlag/DevelopingSkillFlag headers and disclose the both-categories default only when the source does not narrow it. | Yes |
| Any dependent-field rule applies | Blocker |  | A normalized payload violates a required dependent value, or the request asks to retain a contradictory value by bypassing the rule. | Apply the required reset and re-evaluate all dependent-field rules. If any invariant remains unsatisfied, stop before preview, approval, import, or mutation; no request or approval can waive the rule. | Yes, only by making the payload compliant |
| Review periods | Blocker | resolve_review_period | Specific periods have no valid child or AllReviewPeriodsFlag is true with stale child rows. | Supply valid distinct children only for specific-period mode. | Yes |
| Manager types | Blocker | resolve_manager_type | AllManagerTypesCode is null or unsupported; ORA_HRA_ALL_MANAGER_TYPES broadens unconfirmed/ambiguous scope or has populated ManagerTypes; ORA_HRA_SPECIFIC_MANAGER_TYPES has null, empty, malformed, duplicate, or invalid ManagerTypes; or the selection conflicts with stated business participants. | Use all-manager-types only when reviewed intent explicitly accepts that scope, with ManagerTypes null. Resolve named relationships to a specific comma-delimited list of valid PER_SUPERVISOR_TYPE codes; unresolved material scope remains pending, never broadened. | Yes |
| Eligibility | Blocker | resolve_check_in_eligibility_profile | Performance template has no eligibility profile, profiles are duplicate/non-CHECKIN scoped, or eligibility conflicts with a stated restricted workforce. | Supply at least one valid distinct CHECKIN profile that represents the requested population. | Yes |
| Delete | Blocker | find_check_in_template_by_id | Template is in use or caller lacks manage permission. | Do not delete; resolve lifecycle state or authorization first. | No |
| A Check-In blueprint, preview, import, or functional verification is prepared | Blocker |  | The offline semantic report contains an error, versioned context is missing, or the exact archive rows/digest do not match reviewed requirements. | Run scripts/validate_check_in_configuration.py for planning and functional checks, and use scripts/check_in_import.py --interactive-session to enforce the semantic gate against captured native bytes before core preview and approval. Correct the specific fields/evidence before preview. Planning dependency warnings retain a safe blueprint; import errors block the archive and functional errors block the completed outcome claim. | Yes |
| A Check-In external operation is prepared | Blocker |  | The active central catalog cannot uniquely resolve the task or its required availability and CSV capability. | Retain safe offline planning from the nested manifest and direct resources, record a catalog blocker, and stop the affected external route. Local metadata and receipts cannot supply a missing catalog authorization; use the established catalog-owner correction process. | Yes, through catalog correction |
| Full requirements completion is claimed | Blocker |  | The semantic subset passes but routed type, eligibility, status/date/review-period checks or delegated attachment, editing, locking, security, retention, or runtime behavior verification remains unresolved. | Report the verified template/semantic result and each remaining owner/gate separately. Complete source-backed capability mapping and functional checks; do not invent CSV flags or equate script/import success with full business completion. | Yes |
| Applicable feature profile dependency | Blocker | resolve_check_in_feature_profiles | The current effective option is unavailable, ambiguous, disabled, stale, wrong-target, configured-only, or incompatible with selected managers | Retain safe planning intent, but hold affected import/functional readiness. Use the owning profile task for an explicit change request and recheck effective-session state; never auto-enable | Only through the owner's approved workflow |
| Requested prerequisite creation | Blocker | resolve_check_in_eligibility_profile | Requested new eligibility profile lacks provider completion and one exact compatible target reference | Retain creation pending. Complete the owning provider's intake/approval and consume verified results; preserve partial success without replay | Only through the owner's workflow |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_check_in_feature_profiles | Selected type/topics or specific Touchpoints managers require feature availability | Current effective applicable profile values, resolved type and selected manager codes | ora_reference_lookups.md |
| resolve_check_in_template_type | Creating a template or cadence requires a process-type decision | TemplateTypeCode and the confirmed recurring or annual-process intent | ora_reference_lookups.md |
| find_check_in_template_by_id | Updating, deleting, or checking in-use state | CheckInTemplateId, InUseFlag, TemplateTypeCode, current values | ora_reference_lookups.md |
| resolve_role_questionnaire | An existing questionnaire reference, supplied questions, questionnaire display, or scoring is configured | Exact identity/name/subscriber, all supplied selectors, intended Worker/Manager assignment, configured scoring, and complete current questions readback | ora_reference_lookups.md |
| resolve_review_period | Specific review periods are configured | ReviewPeriodId, ReviewPeriodName | ora_reference_lookups.md |
| resolve_manager_type | TeamSyncFlag is false | AllManagerTypesCode, ManagerTypes | ora_reference_lookups.md |
| resolve_check_in_eligibility_profile | Eligibility profiles are configured | Profile ID, TalentObjectType, RequiredFlag | ora_reference_lookups.md |
| resolve_check_in_calendar_profile | Automatic Outlook intent is selected or CalendarInviteFlag is Y | Exact effective profile value and authoritative Microsoft 365 Calendar or Microsoft Office Calendar meaning, environment, scope, and current verification | ora_reference_lookups.md |
| resolve_check_in_calendar_external_readiness | Functional automatic Outlook readiness is evaluated | Verified external setup steps, integration-owner evidence, and requested behavior results | ora_reference_lookups.md |
| resolve_check_in_skill_subscriber_intersection | Skills discussion is selected | Same active Person Skill section identity, both resolved semantic subscriber assignments, and verified CSV mapping | ora_reference_lookups.md |

## Semantic Validation Contract

The local source of authority is the reviewed structured requirements and
explicitly supplied current target evidence in the versioned validation context.
This is a semantic gate for the existing export-derived FSM route, not a new
Oracle creation schema or authority to invent exported fields. The offline
validator does not parse user prose or documents, discover target metadata, or call Fusion;
the orchestrator and conditional provider workflows supply those facts first.

Run the task's script with --input pointing to the context JSON and --stage
planning, import, or functional. It exports normalize_requirements(requirements)
and validate_final_data(context), returning field/dependency findings. Bind the
same context through --check-in-configuration to the pillar-owned
scripts/check_in_import.py --interactive-session entry point. It extends the
existing core LoadSession with semantic validation and binds the context into
its execution plan; it does not create a separate receipt or approval service.
No Check-In registration or business-rule change is required in core/shared.
The generic loader cannot enforce this local gate when called directly, so the
selected Check-In task must use its declared local entry point.

| Context component | Required contract |
|---|---|
| Feature applicability | Create requires TemplateTypeCode in actual fields. For update, a missing immutable type can be supplied by one fresh evidence.template_states record containing template_key and template_type; no type default or update write is inferred. Resolve missing/unsupported type before deciding topic or specific-manager profile applicability. Metadata-only updates without type-sensitive fields need no new type lookup |
| Feature profile evidence | evidence.profile_options is an array of unique profile_option records with effective_value, value_source effective, and shared verified target/time/source evidence. Apply only resolve_check_in_feature_profiles conditions. Configured site values, duplicate entries, stale evidence and UI display flags do not satisfy this proof. PROFILE_OPTION_NOT_READY actions request an effective read from the PM profile owner, not an automatic change |
| Eligibility intent and evidence | requirements.templates[].eligibility_profiles optionally selects exact name and/or positive id for reference, or exact name for creation, with mode reference (default) or explicitly requested create, required Boolean (default false), source_ref and optional create-only fusion_elpro_setup_xlsx. evidence.eligibility_profiles supplies template_key, exact name/id, match_count 1, stat_cd A, asmt_to_use_cd APS, profile_type PRTP, and shared evidence. Create mode additionally requires creation_result_ref from the verified owning workflow. Preserve Required on the CHECKIN child association; this reference-readiness check does not replace the routed native child/archive validation |
| Envelope | contract_version 1; stage planning/import/functional; target_environment; requirements; evidence; and planned templates or the immutable archive as applicable. For live import, target_environment must equal the canonical selected RunBook runbookBinding.serverUrl identifying the selected Fusion REST base URL; the pillar-owned import gate enforces it. An explicit offline-planning sentinel cannot prove live readiness |
| Requirements | operation create/update; optional global calendar_intent automated_outlook/ics/none; nonempty templates with unique key, source_ref, optional explicit name, population, purpose, and per-template calendar_intent. Accept user prompt, conversation, or document requirements without a BRD label or attachment; the agent assigns trace references such as conversation:user-message rather than asking the user for technical source_ref values |
| Additional native template intent | requirements.templates[].template_fields maps each supported native field to its own value and source_ref. Use NATIVE_INTENT_FIELDS in the validator for supported permission, topic/goal/auto-population, manager, transcript, and score-display fields. Flags accept Boolean or Y/N; AllManagerTypesCode uses the documented enum; ManagerTypes is a unique uppercase comma-delimited code list or native null; OpenTopicsNoOfMonths is positive integer/null; Comments is text up to 4000 characters. Each field must trace to its source or disclosed task default; unknown columns, aliases, invalid types, or unbound values fail |
| Role questionnaire intent | questionnaires.worker and questionnaires.manager when applicable: enabled Boolean; enabled roles require agent-owned source_ref and either complete ordered questions or existing_questionnaire. Questions contain text, type TEXT/1CHOICE/MULTCHOICE/NONE, explicit choices for choice types, and optional required Boolean. existing_questionnaire requires nonempty name and/or positive numeric id, with optional nonempty subscriber_code; every supplied selector must match the same candidate. When both selector and questions are supplied, both constrain the match. Optional show_mark_as_done, visible_to_other_role, hide_until_done, and scoring Booleans preserve explicit completion-action, privacy, delayed-disclosure, and scoring choices; selector-only intent retains the same role defaults |
| Skills intent | include_skills Boolean; optional skill_categories developed/developing. The disclosed undifferentiated include_skills true default selects both categories; an explicit narrowed list takes precedence |
| Planned data | templates array of unique key and fields objects for planning. normalize_requirements returns each template's expected_fields; missing dependencies are warnings only when the safe planned fields remain valid |
| Exact archived data | archive.path and sha256; templates_member identifying the sole native ORA_HRA_CHECK_IN_TEMPLATE.csv root; key_field Name; template_keys mapping every reviewed template key to its exact native Name row identity; field_mapping allows native identity mappings and the known canonical WorkerQuestionnaireId to native QuestionnaireId alias only. Preserve exact name-plus-subscriber foreign keys where the native ID is blank, and #null as a native null. The imported root rows must match reviewed scope exactly and override shadow templates |
| Archive preview binding | At import, archive.sha256 must match the native ZIP bytes captured by core. Validate those bytes in memory, never reopen the source. Malformed rows, duplicate/shadow roots, wrong members, missing fields or incorrect mappings block preview. Core binds the captured source and load digests in its execution plan |
| In-memory semantic binding | CheckInSession includes checkInConfiguration and checkInEvaluatedAt in the core execution plan. It checks semantic errors before rules/preview and retains warnings in the design rule result. The full plan, evidence, native bytes and ordered rule results are bound by core approval; no local receipt or file approval is generated |
| Approval and submission binding | Core owns preview, approval and submission in one live session. Approval requires the current pending previewId and unchanged complete execution plan/preview. Disk edits cannot change the captured load. Changed intent requires cancellation, corrected inputs and a fresh session/approval. Lost handles, expiry and legacy receipts cannot authorize submission. No target rereads or provider workflow calls occur during approval |
| Functional archive source | After import, archive.provenance must identify kind target_export or target_readback, bind sha256 to that same current archive, and carry common verified/source_ref/target_environment/verified_at evidence. Validate the fresh actual resulting rows and new digest; the original import payload is not post-import state evidence |
| Shared prerequisite evidence | verified true, target_environment equal to the target, source_ref identifying its authoritative read/export or owner verification, and verified_at with timezone no more than one hour old and not in the future relative to the evaluation time. The live session captures checkInEvaluatedAt and retains that assessment time within core expiry; it does not refresh prerequisite evidence during approval |
| Specific manager evidence | evidence.manager_types contains one fresh target-bound verified match for each selected code, with code, lookup_type PER_SUPERVISOR_TYPE, source_ref, verified_at, and target_environment. Missing authoritative code evidence is a planning warning and import blocker; a structurally valid uppercase code is not proof that the target supports it |
| Calendar evidence | evidence.calendar adds profile_option ORA_HRA_REAL_TIME_CALENDAR_INTEGRATION_OPTION, effective_value, and authoritative value_meanings resolving the value to Microsoft 365 Calendar or Microsoft Office Calendar. Functional readiness additionally requires external_steps_complete true and a nonempty external_steps list whose keyed steps have verified true and source_ref |
| Questionnaire evidence | evidence.questionnaires array requires template_key, intended role worker/manager, active true, match_count 1, positive numeric id, exact name and subscriber_code, scored Boolean, and complete ordered questions returned by current target readback, with shared current environment/time/source evidence. The role identifies the template assignment; legacy role_valid is neither required nor a decision input. Match every supplied selector and compatible scoring using the declared resolver's exact current identity/subscriber/state checks. Compare the recomputed question digest to supplied questions when present; for selector-only intent the verified readback supplies the complete content. An optional content_sha256 must agree with that readback and a bare asserted hash is insufficient. Freeze the identity and complete content in the preview context. Verify either the native identity alias or its exact identity-bound name-plus-subscriber association; blank native IDs are not a reason to invent identifiers |
| Skills evidence | evidence.skills adds unique subscriber_mappings for Performance Management and Skill Center to live resolved codes. Each section_subscriptions row has a unique positive numeric section_id, content_type Skill, profile_type PERSON, active true, and complete subscriber_codes; both required subscribers must occur on one row. For source_type profile_types_rest, require the owner, content-type, capability, and complete parent-bound collection evidence described in SKILL.md. Preserve export_mapping with field_names DevelopedSkillFlag and DevelopingSkillFlag, source verified_export, current archive_sha256, and exact member |
| Readiness stages | Planning retains unresolved provider work as explicit warnings. Selector-only intent without exact current questionnaire readback yields QUESTIONNAIRE_NOT_RESOLVED while retaining the enabled role and safe defaults; import and functional stages treat that unresolved dependency as an error. Import also blocks missing calendar profile, same-section subscriber, mapping, or archive evidence. Unfinished external Office365 work is an import warning and a functional blocker; import success alone does not establish synchronization |
| Update scope | An update checks only explicitly selected roles/features and existing non-bypassable dependencies; it does not apply create defaults to unrelated existing fields or rename an existing template by suggestion |

Validator action.operation values are diagnostic handoff instructions, not
provider CLI commands or new requested_operation values. Map them to the
owning SKILL.md inputs and workflow, including its actual intake and approval
gates. A validator finding never executes or approves prerequisite work.

The optional evaluated_at argument is a timezone-aware datetime supplied by the
pillar import gate, not a user-provided context field. For a standalone check without
that argument, validation uses the current UTC evaluation time. The validator
also checks non-bypassable scoring/display, goal auto-population, prior-topic,
hide-until-done, transcript, and manager dependencies against the actual rows,
including fields outside the newly selected intent. A semantic pass still does
not replace the other routed setup/reference and runtime capability checks.

After a successful import, obtain current target readback for the requested
template values and associations. Reconcile it to the same source-backed intent,
refresh prerequisite evidence, and record field mismatches. Build the
functional-stage archive from that current target export/readback, not from the
original submitted payload. Run functional-stage validation only when the
integration owner has supplied actual end-to-end verification; do not claim
that offline validation tests Outlook itself. Persist sanitized summaries,
hashes, statuses, and safe source references in the project workspace; keep raw
customer content, detailed evidence, and sensitive environment values in
approved external storage or permitted temporary locations under AGENTS.md.

## Source Basis

Dependency ownership is defined in [Dependency Ownership](#dependency-ownership)
below and [Dependency Readiness](ora_dependency_readiness.md); provider handoffs
follow the task's [workflow](../SKILL.md). Feature applicability comes from the
supplied PerformanceUI `flows/checkin-templates` source: the
`populateTouchpointsProfileOptionChain`, `populateRedwoodCheckInProfileOptionChain`,
`populateManagerTypesTouchpointsChain`, `createTouchpointsSpecificManagerTypes`,
and detail-page rendering. UI endpoints/flags are evidence of behavior, not
authorization to substitute UI execution for a declared FSCR provider route.

Native developed/developing skill and calendar invitation fields are described
in Oracle's [Check-In Template table](https://docs.oracle.com/en/cloud/saas/human-resources/oedmh/hracheckintmplsb-22436.html).
Calendar profile, AI Agent Studio, Entra, Office365 tool authorization, required
profiles and roles follow the supplied
[Oracle real-time Office365 setup](https://docs.oracle.com/en/cloud/saas/readiness/hcm/26c/tama-26c/26C-talent-mgmt-wn-f49536.htm#Steps-to-enable-and-configure).
The same Skill section subscriber intersection comes from the supplied product
validation logic; no public REST endpoint is inferred from that logic.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHECKIN.ENFORCE_DEPENDENT_FIELD_INVARIANTS | step | 50 | design_enforcement | compliant->CHECKIN.ENFORCE_DESIGN;blocked->CHECKIN.HANDLE_DESIGN_ERROR | CHECKIN.APPLY_DEFAULTS | stop | Any Check-In Templates request for which a documented dependent-field rule applies |
| CHECKIN.ENFORCE_DESIGN | step | 60 | design_enforcement | compliant->CHECKIN.VALIDATE_SEMANTIC_CONFIGURATION;blocked->CHECKIN.HANDLE_DESIGN_ERROR | CHECKIN.ENFORCE_DEPENDENT_FIELD_INVARIANTS | stop | Any Check-In Templates request covered by the supplied contract |
| CHECKIN.VALIDATE_SEMANTIC_CONFIGURATION | step | 65 | design_enforcement | compliant->CHECKIN.SUCCESS;blocked->CHECKIN.HANDLE_DESIGN_ERROR | CHECKIN.ENFORCE_DESIGN | stop | A blueprint, preview, immutable FSM import archive, or functional-readiness outcome is evaluated against reviewed local requirements and explicitly supplied provider evidence |

## Dependency Ownership

The dependency principles used by this task are stated here; no separate
internal document is required to apply them. Reference, creation,
configuration, and profile-option dependencies describe workflow behavior,
not new FSCR schema types:

- Reference dependencies resolve existing objects in the selected target and
  verify compatibility before association. Questionnaire and eligibility
  profile references must resolve uniquely; a missing or ambiguous reference
  does not authorize creation or substitution.
- Creation dependencies apply when the user requests a new prerequisite.
  Questionnaire creation belongs to the HCM Tool Questionnaire workflow;
  eligibility profile creation belongs to the Benefits Eligibility Profiles
  workflow. Use the owning provider's intake, approvals, execution, and
  verification, then resume the Check-In association with its verified result.
  Do not create prerequisites inside the Check-In import or treat an accepted
  job as completed creation.
- Configuration dependencies remain with their owning provider. Skills section
  subscriber changes follow the declared Profile Types provider workflow;
  Check-In verifies that both required subscribers belong to the same active
  Person Skill section before consuming the result.
- Profile-option dependencies apply only to the selected type and features.
  Use Performance Management's Manage Administrator Profile Values workflow
  for effective-value resolution and explicitly requested changes. Preserve
  its approval gates and recheck effective state after a change; a template
  flag or configured site value alone does not establish readiness.
- Unresolved prerequisites may remain explicit warnings in a safe planning
  blueprint, but block the affected import or functional-readiness claim as
  specified by the task. Preserve partial successes and pending owner actions;
  do not replay completed creation or bypass a missing provider route.

The detailed dependency conditions and classifications are maintained in
[Dependency Readiness](ora_dependency_readiness.md), lookup mechanics in
[Reference Lookups](ora_reference_lookups.md), and provider handoffs and
approval gates in the task's [workflow](../SKILL.md).
