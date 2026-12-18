# Courses Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Definition integrity | Validate identity, explicit Draft status, ownership, visibility, validity, and renewal |
| 2 | Default-resource integrity | Resolve instructors, facilitator type, facilitator identity, and approved serialization |
| 3 | Membership and relationship integrity | Refresh current assignments and block only unresolved new-child rows |
| 4 | Lifecycle safety | Validate activation, copy readback, retirement, stale-state, and approval gates |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Create | Blocker | resolve_course_identity | A supplied number collides or the request does not explicitly send validated ORA_DRAFT | Choose a unique number and an enabled Draft value | Yes |
| Owner or coordinator label | Blocker | resolve_course_owner | The label does not resolve to exactly one target-visible person | Supply a technical person ID/number or exact work email | Yes |
| Default instructors | Blocker | resolve_course_default_instructors | Any instructor is missing, ambiguous, inactive, or the write lacks authoritative serialization | Select exact active instructors and preserve the approved representation | Yes |
| Default facilitator type | Blocker | resolve_course_facilitator_type | Type is missing, ambiguous, disabled, expired, or unsupported | Select one current enabled Instructor or Training Supplier type | Yes |
| Default facilitator | Blocker | resolve_course_default_facilitator | The number does not resolve to one active resource of the validated type | Supply one exact active reference | Yes |
| A row adds or replaces a child | Blocker | | Eligibility or course-versus-path exclusivity evidence is unavailable | Defer the row or provide an approved resolver | Yes |
| Activate | Conditional | resolve_course_lifecycle_values | Exact Draft identity, current status PATCH mapping, authorization, date or baseline is unresolved | Validate status-only activation; report unknown/unavailable learner readiness independently; preserve membership and child statuses | Yes, through the existing single Core approval |
| Copy | Blocker | resolve_course_identity | Required action parameters are incomplete or Draft readback is not verified | Correct the parameters and reconcile the returned copy | Yes |
| Copy proposal and effects | Blocker | resolve_course_identity | New distinct title, copied definition/default/access/relationship scope or no-assignment contract evidence is absent | Use course_copy_workflow with its source-qualified effects and live approval; verify Draft, copied visible settings and explicit zero learner metrics; never replay an uncertain action | Yes |
| Recommended discovery information | Warning | | Summary, description, format, expected effort, cover art or collaborators are absent | Offer editable summary/description grounded in supplied purpose or included learning; label generated text; allow valid Draft creation without optional discovery data and do not invent purpose | Yes |
| Offering defaults and overrides | Warning | read_course_memberships | A default change is presented as changing every linked offering | Explain new-offering inheritance; show explicit offering overrides and which values remain overridden; target mapping and reference gaps remain blockers | Yes |
| Relationship proposal | Blocker | read_course_memberships | Requested child changes lack exact identities and add/retain/remove/reorder intent | Show each child's type, title/number, dates, status and active/completed counts when available; mark unknown counts as unknown; retain eligibility/exclusivity blockers | Yes |
| Parent PATCH date policy | Blocker | resolve_course_loader_registration | Required date-effective instruction or mapping is absent, invalid or inconsistent with approved intent | Use current-date default without another question; preserve explicit dates and sparse changes; do not substitute publication dates or silently broaden range | Yes |
| Retire | Blocker | resolve_course_lifecycle_values | Assignment impact or enabled transition evidence is unresolved | Refresh impact and resolve the live transition | Yes |
| Parent or activity delete | Blocker | | DELETE is absent from the corresponding raw contract | Do not execute deletion | No |
| DFF attributes | Blocker | | Context is not target-confirmed WLF_LEARNING_ITEM or WLF_LI_COURSE, a segment is absent, or loader child serialization is unqualified | Resolve current segment metadata and retain CRS-DFF-MAPPING or CRS-DFF-ENCODING | Yes |
| Any approved row | Blocker | | Environment, row selection, course, resource, membership, assignment, or lifecycle fingerprint changed | Rebuild the preview and obtain new approval | Yes |
| Applicable profile options | Blocker | read_course_profile_options | Required current values or prerequisite evidence are absent; a proposed change lacks exact approval, supported level/value, or configured and effective readback | Evaluate only triggered options; record already-correct values as satisfied and omit them from the dialog. Preserve values unless the approved design requires change. Use only core.fusion-api.apps-common.profile-options and verify dependent surfaces before continuing | Yes |
| Profile ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD: Courses are managed through the unified Redwood catalog listing or CAP-based administration. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Create or validate the applicable CAPs first, then set the Site value to Y; verify access with an intended catalog administrator. | Yes, through the profile-options owner |
| Profile ORA_WLF_ENABLE_REDWOOD_COURSES: Course creation or maintenance is in scope. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set to Yes or Y at the applicable level after verifying release support; verify the course-management surface for the intended role. | Yes, through the profile-options owner |
| Profile ORA_WLF_SS_CATALOG_SEARCH_MODE: Catalog search behavior is being designed or tuned for courses. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Ask whether search should favor broader recall, balanced matching, or tighter precision; preserve the current value unless the user approves a change, then test representative searches. | Yes, through the profile-options owner |
| Profile ORA_WLF_ALLOW_RETAKE_REDWOOD_PAGES_ENABLED: The business requires learners to retake eligible completed course learning. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set only after the retake policy is agreed; keep this decision separate from renewal and assignment rules. | Yes, through the profile-options owner |
| Profile ORA_WLF_AUTO_LAUNCH_PDF_ACTIVITY: Course offerings use PDF activities. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set according to the approved content-player experience; this applies to offering activities, not standalone catalog metadata. | Yes, through the profile-options owner |
| Profile ORA_WLF_AUTO_LAUNCH_WEBLINK_ACTIVITY: Course offerings use web-link activities. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set according to the approved content-player experience and validate a representative activity. | Yes, through the profile-options owner |
| Profile ORA_WLF_ROLLUP_ON_COMPLETION: Course offerings use SCORM content. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Preserve the documented default unless Oracle Support or an approved content design requires an exception; validate completion with a representative package. | Yes, through the profile-options owner |
| Profile ORA_WLF_ELEARNING_AICC_ENABLE_EXTERNAL_PLAYER: An AICC activity requires external-player behavior. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the current/default value unless the approved AICC design or Oracle Support justifies a change. | Yes, through the profile-options owner |
| Profile ORA_WLF_ELEARNING_PLAYER_VERSION: Activity content compatibility requires a specific player version. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the current value unless documented compatibility evidence requires a change. | Yes, through the profile-options owner |
| Profile ORA_WLF_HACP_ENABLE_429: HACP/AICC activity traffic requires 429 handling. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: do not change proactively; apply only to the documented use case. | Yes, through the profile-options owner |
| Profile ORA_WLF_HACP_SET_CORS_HEADER: An approved HACP/AICC integration requires different cross-origin behavior. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: do not change without specific evidence and security review. | Yes, through the profile-options owner |
| Profile ORA_WLF_JWPLAYER_VERSION: Video activity compatibility requires a specific JW Player version. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the current value unless documented compatibility evidence requires a change. | Yes, through the profile-options owner |
| Profile WLF_SCORM_AUTO_COMMIT: A tested SCORM activity requires a non-default commit strategy. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the default unless content testing or Oracle Support provides evidence; retest progress and completion persistence. | Yes, through the profile-options owner |
| Profile WLF_SCORM_COMMIT_INTERVAL_CNT: A tested SCORM activity requires count-based commit tuning. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the default unless a measured and approved requirement exists; retest persistence and performance. | Yes, through the profile-options owner |
| Profile WLF_SCORM_COMMIT_INTERVAL_SEC: A tested SCORM activity requires time-based commit tuning. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Support-directed: preserve the default unless a measured and approved requirement exists; retest persistence and performance. | Yes, through the profile-options owner |
| Profile ORA_WLF_UPLOAD_PLAYER_LOGS: Oracle Support requests activity-player logs for troubleshooting. | Conditional | read_course_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Diagnostic only: enable for the approved bounded period, do not retain sensitive log content in FSCR artifacts, and restore the prior value afterward. | Yes, through the profile-options owner |
| CAP-based administration or unified listing | Blocker | resolve_course_cap | Applicable CAP is missing, unusable or unresolved, or intended-administrator access lacks independent evidence | Validate the CAP through its integrated read workflow before setting ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD Site Y; do not infer contributor privileges from CAP readability | Yes, through owning workflows |
| Private audience additions | Blocker | resolve_course_audiences | Exact Course, Person/User Group identity, independent audience-create access, registration or baseline membership is unresolved | Use the standalone audience-only Core session; preserve existing members; removal/replacement remain unsupported | Yes, through the separate audience load approval |
| Learner-impacting update | Blocker |  | Affected active/completed assignment counts, before/after effects or explicit reconciliation decision are absent; reconciliation is required but its supported contract or exact approval is missing | Preview defaults and overrides, child/access/completion/renewal changes, preserve historical completions, and require the separate learner-assignment reconciliation plan before dependent mutation; otherwise return LC-RECONCILE | Yes, through a supported owning workflow |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_course_audiences | Explicit Person/User Group or mixed audience additions | Exact Course and directory identities, existing learner membership, independent audience-create access, current standalone registration | ora_reference_lookups.md |
| resolve_course_identity | Duplicate check, existing course, copy readback, or reconciliation | Exact identity, item link, Draft readback, last-modified evidence, and fingerprint | ora_reference_lookups.md |
| read_course_memberships | Existing course defaults or relationship proposal | Current children, offering overrides, available counts and impact evidence | ora_reference_lookups.md |
| resolve_course_loader_registration | Parent date-effective update | Exact operation, identity and effectiveOf attribute/mapping evidence | ora_reference_lookups.md |
| resolve_course_owner | A person label must become a writable identity | Exact person ID/number, display evidence, and match count | ora_reference_lookups.md |
| resolve_course_default_instructors | Default instructors are supplied or changed | Exact identities, enabled statuses, links, and approved serialization evidence | ora_reference_lookups.md |
| resolve_course_facilitator_type | Facilitator type or number is supplied | Enabled code, meaning, and routing category | ora_reference_lookups.md |
| resolve_course_default_facilitator | Facilitator number is supplied | Type-routed identity, active status, and returned link | ora_reference_lookups.md |
| resolve_course_lifecycle_values | Draft create, activation, or retirement | Current status, enabled target status, and transition evidence | ora_reference_lookups.md |
| resolve_course_cap | CAP-based administration, private access, default CAP or unified listing | Exact CAP identity, active/processing state, visibility and timestamp; authorization remains separate | ora_reference_lookups.md |
| read_course_profile_options | An documented profile trigger applies | Exact code, target, configured scope/value, effective value, prerequisite evidence and readback | ora_reference_lookups.md |

Existing SPL/Event additions use [the selector contract](../references/spl-eligibility.md).
A complete exact selector match resolves only selection readiness. Current
membership is required for retain intent. The association gate additionally requires
verified existing Draft/Active state and applicable impact for child-only work, or explicit Draft creation with a persisted CourseImportKey for combined eligible Draft/Active SPL or single existing eligible Draft/Active Event work; both require current LOCAL/PARENT mapping and exact final bytes; unresolved
or unsupported changes retain LC-ASSOCIATION. Search-index lag and changes after
observation are not atomic concurrency protection.

Use [association and activation preparation](../references/association-and-activation.md)
for the bounded implementation. Activation derives identity, mapping, authorization
and date checks from retained intent, even when scope flags are false. Learner
readiness is reported independently; status-only activation does not require
assignment counts or manually asserted reconciliation findings.
Use the reviewed Course activation mapping and fresh exact-action access evidence;
an update-only audit or another resource's privilege cannot establish activation
access. The two delivered all-items roles are supported by the Course PATCH
security chain documented in course-access-evidence.md.

## Task Nodes

For the bounded parent-only create route, an existing exact title blocks creation
under the functional-owner uniqueness clarification. Require
resolve_course_parent_identity_recovery before approval; a duplicate warning or
explicit proceed choice cannot override this guard. Scope and result evaluation
are defined in [parent-only creation](../references/parent-only-create.md).


| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRS.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->CRS.EXECUTION_GATE;blocked->CRS.HANDLE_ERROR | CRS.APPLY_DEFAULTS | stop | Validated rows have completed applicable dependencies, lookups, and defaults |

## Preapproval readiness policy

The CRS-DEP-EARLY-PREFLIGHT dependency owns the executable access/foundation
assessment. Run its resolver before refinement and final live-session approval;
do not duplicate its rules here. All existing subtype, manager-safety, graph,
date-effective, lifecycle and unsupported-operation gates remain necessary.
Optional activation-only findings do not block a valid Draft; requested optional
children stay visible and individually blocked until resolved or explicitly deselected.

## Description and captured-input gate

Apply [the Courses write contract](../references/course-write-contract.md). Preserve
short/long intent separately and reject derived plain-description writes regardless
of Describe flags. The [Course session workflow](../references/session-workflow.md)
validates Core’s captured records/native sources against independently resolved intent
and all business checks before final readiness and Task Hook approval. Record actual
findings under this resource’s validation/dependency/design node. No dummy hash or
omitted final gate is permitted. Legacy archive checks are for investigation only.

## Bounded field updates

For Draft/Active field updates require `field_update_snapshot` and the exact sparse PATCH checker at final preapproval. Scope flags cannot suppress this gate. Learner-impacting fields require attributable impact findings bound to the baseline; CAP/visibility-only updates use the source-backed administrative effects contract.
See [the field update contract](../references/field-update.md).

Current Course extension behavior and remaining blockers are defined in the
[capability matrix](../references/capability-matrix.md) and
[field maintenance contract](../references/field-update.md). Apply these conditions
under this file's existing task nodes; no additional transport or approval owner is introduced.

## Course CAP replacement

Follow [CAP replacement](../references/cap-replacement.md) for the supported sparse Course CAP update. Evaluate current and destination scope separately, retain operation-specific impact checks, and display the bound before/after summary before Core’s unchanged single approval. A verified same-CAP-only request submits nothing.

## Private CAP-only preservation

A Private Course payload contains CAP and/or visibility plus Course number, PATCH and effectiveOf. Bind source-backed expected effects, metadata and exact current/destination identities to the existing Core preview and single approval. See [Private CAP replacement](../references/private-cap-replacement.md).


For multiple new Courses, follow [creation batches](../references/batch-and-monitoring.md):
complete all requested items before one combined preview, one Core approval and
one Data Loader submission. Keep independent validation, parent/activity links and
verification for each item. Unresolved members block the complete preview until
corrected or explicitly removed from scope; partial success never authorizes replay.

## Course Copy execution

For Copy, use the [source-qualified Copy workflow](../references/copy-course.md)
and its separate live approval session. Its copy snapshot owns exact action
parameters, source/destination scope, title baseline, current route qualification
and fixed copy effects; parent PATCH and Data Loader capture checks do not apply.
No source activities or learner assignments are copied. Preserve uncertain
attempts because the server can commit the Course before profile copying fails.

## Additive Course audience load

For Person, User Group or mixed additions, use `course_audience_load.py` and the
[Private Course audience contract](../references/private-audiences.md). This supersedes backlog-only guidance for additions.
Resolve the exact Private Course, Course update permission and current CAN_EDIT
hint separately from CAP scope. Use an exact audience-create allow audit or the
source-backed role mapping when available; otherwise disclose unverified write
privileges through the Course-only Fusion-enforcement assessment. Invalid audits,
explicit denials, failed reads and unresolved identities still block. Validate only the missing standalone audience rows through Core,
obtain its one live approval, retain the receipt and verify all preexisting and
selected memberships. Unsupported removals/replacements remain blocked.
