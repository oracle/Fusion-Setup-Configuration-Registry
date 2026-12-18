# Learning Paths Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Group and definition integrity | Group rows by path and validate identity, explicit empty-Draft intent, sections, and unique activity membership |
| 2 | Graph integrity | Validate display and completion-access predecessors and reject dangling, self-referential, or cyclic edges |
| 3 | Validity and renewal | Validate begin, expiry, renewal, due, and reassignment combinations |
| 4 | Lifecycle and deletion safety | Require complete structure for activation, refresh usage for deletion, and freeze exact approved rows |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every new Learning Path creation | Blocker | resolve_learning_path_duplicate_title | The complete current-target exact-title check is missing/stale/incomplete, or matches have no explicit create-another decision | Show matches, select another title or retain the exact duplicate decision in final approval; check the immutable archive title and never change create to update automatically | Yes |
| Empty Draft create | Blocker | | Empty Draft intent is not explicit or required parent identity is incomplete | Confirm empty Draft intent and complete the parent definition | Yes |
| Learning Path creation proceeds from user selections | Blocker | | No editable selection workbook has been provided/reviewed, or a DAT has been manually changed instead of regenerated from validated spreadsheet selections | Provide the spreadsheet with section-dependent positioning and lookup-backed access dropdowns; validate returned selections and regenerate the derived loader artifact | Yes |
| A row supplies an existing activity learning-item title | Blocker | resolve_learning_path_activity_title | The title selection is unresolved, ambiguous, incomplete or not bound to the intended path and section | Resolve or explicitly select the candidate before artifact preparation; keep unresolved rows visible and individually blocked | Yes |
| A resolved learning item is added or replaces a section activity | Blocker | verify_learning_path_activity_selection | Availability to add the exact item is missing or unverified | Verify selection availability separately from owner existence; preserve the remaining eligibility, relationship, component and approval gates | Yes |
| New sections and nested activities are prepared in one DAT | Blocker | resolve_learning_path_loader_registration | The registered activity-to-section parent key or generated section-ID propagation is unverified | Resolve the loader linkage contract before artifact approval; do not infer a number-key alternative, invent IDs or flatten nested activities | Yes |
| A row adds or replaces an activity | Blocker | | Required eligibility, relationship or registered component evidence is unavailable even when title selection succeeds | Defer the row or provide the remaining approved contract; a title match never authorizes activity creation | Yes |
| Existing or proposed dependency graph | Blocker | resolve_learning_path_existing_graph | An edge is dangling, self-referential, duplicated, or creates a direct or indirect cycle | Correct the grouped graph before preview | Yes |
| Activity access rule is supplied or changed | Blocker | resolve_learning_path_activity_access_values | The selected label has no exact confirmed lookup code, or response/target/locale evidence is incomplete | Resolve ORA_WLF_ACT_SEQUENCE_TYPE through the declared lookup; do not guess specific/prior-activity codes from UI labels | Yes |
| Activity section, position or completion-access prerequisite is supplied or changed | Blocker | resolve_learning_path_loader_registration | Section binding, selected activity association, final ordering, generated predecessor keys or rule-specific serialization is unverified | Validate separate display/access graphs and show their effects in the preview; scope After choices to the selected section and confirm access-reference scope independently | Yes |
| Validity or renewal configuration | Blocker | | Required values are incomplete or incompatible | Correct the combined validity and renewal design | Yes |
| Activate | Blocker | resolve_learning_path_lifecycle_values | Structure is empty or incomplete, the graph is invalid, or the enabled target value and transition are unresolved | Complete and validate the structure, graph, and lifecycle transition | Yes |
| Retire | Blocker | resolve_learning_path_lifecycle_values | The enabled target value or transition is unresolved | Resolve the live value and transition | Yes |
| Parent delete | Blocker | resolve_learning_path_existing_graph | Current usage or learner-impact evidence does not prove deletion safe | Preserve the path or remove usage through its owning workflow | No |
| Copy | Blocker | | The raw Describe declares no copy action | Do not execute copy | No |
| Any approved row | Blocker | | Environment, grouping, row selection, manifest, or current-state fingerprint differs from preview | Rebuild the preview and obtain new approval | Yes |
| Applicable profile options | Blocker | read_learning_path_profile_options | Required current values or prerequisite evidence are absent; a proposed change lacks exact approval, supported level/value, or configured and effective readback | Evaluate only triggered options; record already-correct values as satisfied and omit them from the dialog. Preserve values unless the approved design requires change. Use only core.fusion-api.apps-common.profile-options and verify dependent surfaces before continuing | Yes |
| Profile ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD: Learning paths are managed through the unified Redwood catalog listing or CAP-based administration. | Conditional | read_learning_path_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Create or validate the applicable CAPs first, then set the Site value to Y; verify access with an intended catalog administrator. | Yes, through the profile-options owner |
| Profile ORA_WLF_ENABLE_REDWOOD_LEARNING_PATHS: Learning path creation or maintenance is in scope. | Conditional | read_learning_path_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Set to Yes or Y only after self-paced learning and Redwood assignment-management prerequisites are satisfied; verify the Learning Path flow for the intended role. | Yes, through the profile-options owner |
| Profile ORA_WLF_SS_CATALOG_SEARCH_MODE: Catalog search behavior is being designed or tuned for learning paths. | Conditional | read_learning_path_profile_options | The applicable prerequisite, agreed decision, supported configured value, or required verification is unresolved | Ask whether search should favor broader recall, balanced matching, or tighter precision; preserve the current value unless the user approves a change, then test representative searches. | Yes, through the profile-options owner |
| CAP-based administration or unified listing | Blocker | resolve_learning_path_cap | Applicable CAP is missing, unusable or unresolved, or intended-administrator access lacks independent evidence | Validate the CAP through its integrated read workflow before setting ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD Site Y; do not infer contributor privileges from CAP readability | Yes, through owning workflows |
| Private access | Blocker | resolve_learning_path_cap | A private audience is unresolved or its supported association and access evidence is absent | Validate CAP and learner audience separately; never substitute CAP visibility or a security profile for audience membership | Yes, with authoritative evidence |
| Learner-impacting update | Blocker |  | Affected active/completed assignment counts, before/after effects or explicit reconciliation decision are absent; reconciliation is required but its supported contract or exact approval is missing | Preview defaults and overrides, child/access/completion/renewal changes, preserve historical completions, and require the separate learner-assignment reconciliation plan before dependent mutation; otherwise return LC-RECONCILE | Yes, through a supported owning workflow |
| Section completion feasibility | Blocker |  | All, Any or specified-number rule contradicts its count or required flags, or completion/access dependencies make required completion impossible | Evaluate the full proposed graph including section and activity requirements; reject impossible completion even when predecessor edges are acyclic | Yes |
| Optional learning made effectively required | Warning |  | A completion count or dependency makes an optional activity effectively required without disclosure | Show the effective requirement and obtain an explicit correction or proceed choice only when the target supports that structure | Yes |
| Repeated learning in a path | Conditional |  | A repeated learning reference lacks target support or explicit user intent; duplicate section/activity identities are always invalid | Distinguish unique relationship identities from a repeated learning item; confirm intentional repetition only when supported | Yes |
| Path proposal | Blocker |  | The preview omits ordered sections/activities, types and identifiers, required/optional flags, completion counts/rules, predecessors or added/removed/moved changes | Present ordered text; for large paths show totals plus the full immutable manifest and bind approval to that manifest | Yes |
| Profile rollout prerequisite | Blocker |  | The applicable migration, assignment-management, synchronization or intended-role verification evidence is absent or inconsistent | Before enabling ORA_WLF_ENABLE_REDWOOD_LEARNING_PATHS, require evidence that self-paced learning and Redwood assignment-management prerequisites are satisfied, then verify the intended-role Learning Path flow. Do not invent a migration or assignment-management route (LC-PREREQUISITES). | Yes, through the prerequisite owner |

## Previous-section access

These rules are evaluated by LPT.ENFORCE_DESIGN for the complete proposed path.
The input and wire-field contract is in ora_input_validation.md; target metadata
is resolved through resolve_learning_path_loader_registration.

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| A section uses ORA_SECTION_PREVIOUS | Blocker | | The logical access dependency has been omitted because the explicit predecessor number is null | Sort sections by validated final display order and derive a validation-only dependency on the immediately preceding section. Keep this edge separate from serialized predecessor fields; never invent a section number | Yes |
| The first section uses ORA_SECTION_PREVIOUS | Blocker | resolve_learning_path_loader_registration | There is no previous section and current target behavior is unverified | Obtain verified target behavior or an explicit corrected access selection; do not silently change to Anytime or wrap to the last section | Yes |
| Sections are inserted, moved, removed or reordered | Blocker | | Previous-section dependencies were evaluated against old order, or their changed meaning is absent from preview | Recompute every implicit dependency from the final manifest. Show before/after prerequisites and invalidate an earlier approval when the meaning changes | Yes |
| Implicit and explicit access dependencies coexist | Blocker | | Combined dependencies are dangling, self-referential, cyclic, infeasible, or a non-null explicit reference conflicts with a previous-section rule without verified semantics | Include implied edges in the existing access-graph and completion-feasibility evaluation. Do not silently discard or overwrite a conflicting reference | Yes |
| Activities use ORA_ACTIVITY_ANYTIME inside a restricted section | Blocker | | Display ordering has been converted into an activity completion prerequisite, or Anytime has been interpreted as bypassing section access | Preview either-order activity access once the section is accessible. Preserve ALL and ORA_DEFINED_BY_SECTION completion requirements | Yes |

For example, synthetic sections A (order 1, Anytime) and B (order 2,
Previous section), each with two section-defined required activities using
Anytime, mean: complete both activities in A in either order before B becomes
accessible; then complete B's two activities in either order. Inserting C between
A and B changes B's immediate prerequisite to C. It does not imply that C itself
requires A unless C's own rule says so.

After loading, verify persisted section order and access codes, each activity's
section membership, order and completion/access settings. Reconstruct implicit
dependencies from readback order and compare them with the approved manifest.
A server-populated display predecessor is not automatically an access prerequisite;
check equivalent ordering without treating it as a completion dependency.
Configuration readback does not establish learner-runtime access enforcement.

### Focused review scenarios

| Scenario | Expected result |
|---|---|
| Full template has an unused optional column rejected by the import engine | Omit it from the derived workbook; preserve requested values, controls and linkage keys, then validate every captured header |
| An invalid header has blank values in every captured row | Block header validation; nonempty-value checks alone cannot pass the payload |
| A column is populated in only one of several component rows | Retain it in the component header union and validate its mapping and each supplied value |
| A user explicitly requests an unsupported field or an intentional clear | Block the affected field until mapping/clear serialization is supported; do not discard it as an unused blank |
| A corrected workbook follows an import failure | Reconcile the original outcome and use a new live session and fresh exact-load approval before retry |
| Two sections, two required Anytime activities each, second section Previous with null predecessors | Preserve two section rows and four correctly bound activity rows; derive one section access dependency and no activity access dependencies |
| Insert an Anytime section between the two sections | Second original section depends on the inserted section; disclose changed dependency before approval |
| Duplicate section orders or duplicate activity orders within one section | Input validation blocks ambiguous placement; equal activity orders in different sections are valid |
| First section Previous without verified target behavior | Block that access configuration rather than invent a prerequisite |
| Explicit A-depends-on-B edge plus implicit B-depends-on-A edge | Combined access graph blocks the cycle |
| Supplied completionWorkflowEnabled=N absent from writable loader fields | Block the requested field; never drop it to make an artifact pass |
| Supplied completionWorkflowEnabled=N has writable support and matching readback | Preserve and verify N; an omitted readback value remains unverified |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_learning_path_duplicate_title | Every new path creation | Complete bounded exact-title results, current request/artifact binding and explicit decision for any matches | ora_reference_lookups.md |
| resolve_learning_path_existing_graph | Existing graph validation, update, activation, deletion, or reconciliation | Membership, order, edges, statuses, usage, metrics, and fingerprint | ora_reference_lookups.md |
| resolve_learning_path_activity_title | An existing learning item is selected by title for a new or replacement section activity | Unique selected learning-item identity and complete target-bound title-selection evidence, bound to the intended path and section | ora_reference_lookups.md |
| verify_learning_path_activity_selection | A resolved existing item is proposed for addition or replacement | Target-bound availability evidence matching the exact resolved learning-item identity | ora_reference_lookups.md |
| resolve_learning_path_loader_registration | Creation workbook/template preparation or selected section/activity positioning, access prerequisites and nested DAT mapping | Current component ancestry, writable headers, parent/reference key metadata and confirmed generated section-ID/predecessor linkage | ora_reference_lookups.md |
| resolve_learning_path_activity_access_values | A creation workbook needs access dropdown options, or an activity access rule is supplied or changed | Exact ORA_WLF_ACT_SEQUENCE_TYPE lookupCode/meaning mapping with target/locale and complete response evidence | ora_reference_lookups.md |
| resolve_learning_path_lifecycle_values | Activation or retirement | Current status, enabled target status, and transition eligibility | ora_reference_lookups.md |
| resolve_learning_path_cap | CAP-based administration, private access, default CAP or unified listing | Exact CAP identity, active/processing state, visibility and timestamp; authorization remains separate | ora_reference_lookups.md |
| read_learning_path_profile_options | An documented profile trigger applies | Exact code, target, configured scope/value, effective value, prerequisite evidence and readback | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| LPT.ENFORCE_DESIGN | decision | 5 | design_enforcement | passed->LPT.EXECUTION_GATE;blocked->LPT.HANDLE_ERROR | LPT.APPLY_DEFAULTS | stop | Validated grouped rows have completed their applicable dependencies, lookups, and defaults |

## Preapproval readiness policy

The LPT-DEP-EARLY-PREFLIGHT dependency owns the executable access/foundation
assessment. Run its resolver before refinement and final exact-artifact approval;
do not duplicate its rules here. All existing subtype, manager-safety, graph,
date-effective, lifecycle and unsupported-operation gates remain necessary.
Optional activation-only findings do not block a valid Draft; requested optional
children stay visible and individually blocked until resolved or explicitly deselected.
