# Time Rule Sets Design Enforcement

Source: User-provided Complete Summary requirements for Time Rule Sets approval and the user-provided task-request authorization policy for required read-only searches and setup exports.

Source: User-provided Member Type validation requirement for creation, member addition or replacement, import preparation, and parent Type changes.

Source: User requirement to reject direct and indirect circular references in every nested branch, block unresolved references, and permit acyclic reuse across separate branches.

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#csv-export-import-and-validation-workflow | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ora_design_enforcement.md#design-rules | Existing task-specific field and operation rules; identify the applicable original row |
| ora_input_validation.md#required-groups | Existing required groups for the selected operation and field |
| ora_input_validation.md#field-validation | Existing field validation for the selected operation and field |
| ora_dependency_readiness.md#dependency-rules | Existing dependency rules for the selected operation and field |
| ora_error_handling.md#refusal-rules | Existing refusal rules for the selected operation and field |
| ora_error_handling.md#error-situations | Existing error situations for the selected operation and field |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |
| 1 | Member Type validation | Run RULESET.VALIDATE_MEMBER_TYPES before preparation; require exact Type equality for every resulting member, including retained members on a parent-only Type change |
| 2 | Nested graph validation | Run RULESET.VALIDATE_NESTED_GRAPH for every reachable nested branch before creation, membership changes, or import; block circular or unresolved paths while allowing acyclic reuse across separate branches |
| 3 | Complete Summary | Generate the business-only Complete Summary from verified structured values after validation, lookup resolution, and defaulting |
| 4 | Validated package link | Display a clickable link to the exact validated FSM ZIP, outside the Complete Summary |
| 5 | Approval handoff | Transition the completed summary and linked package to the provider-owned approval process |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Before creation, any membership change, or any parent or member import | Error | resolve_rule_set_nested_graph | Any reachable nested branch has a self, direct, or indirect cycle, unresolved reference, or incomplete membership evidence | Validate every branch in the complete resulting graph, block the entire operation, and report circular or unresolved paths. Reuse of a Rule Set across separate branches is allowed when no cycle exists; preserve exact Type equality and all other gates | No automatic member removal, edge repair, or Type changes |
| Creating the set, adding or replacing members, preparing an import, or changing the parent Type | Error | resolve_rule_set_member_types | The parent Type or any member Type is missing or unresolved, the full resulting membership cannot be verified, or any member Type does not exactly match the proposed parent Type | Block the entire operation and report every affected member, expected Type, and actual Type. Use missing or unresolved explicitly when a Type cannot be determined. Require corrected explicit intent or authoritative evidence, then revalidate | No automatic changes to Types or removal of members |
| A read-only search or setup export is required by the routed Time Rule Sets workflow | Error | | A separate search or export approval is being requested despite an existing user task request authorizing the routed workflow | Proceed under the user task request through the declared lookup and setup-export routes. Preserve every required approval for imports and configuration changes | Yes, by removing only the redundant search or export approval prompt |
| Search results are available for a new-set request | Error | find_rule_set_candidates | Candidates or no-candidate result have not been explained, or the user has not chosen reuse or creation | Suggest suitable candidates with reasons, material differences, and unknowns, then ask whether to reuse a selected set or create a new one. A similar set does not prevent user-chosen creation | Yes, by presenting results and recording the choice |
| A create, update, or member-addition definition is being prepared | Error | | The applicable effective start date is absent, invalid, unconfirmed, or differs from the confirmed date | Obtain explicit confirmation of the exact date before preparation; never default it to the current date. Preserve unchanged confirmation across approved stages | Yes, by supplying and confirming the date |
| A validated Time Rule Sets archive is ready for approval | Error |  | A business-only Complete Summary has not been generated from verified structured values, resolved display values, and defaults actually applied | Generate the Complete Summary and Defaults Applied sections before transitioning to the provider-owned approval process | Yes, by regenerating the summary from the verified result set |
| A parent or member archive is ready for approval | Error |  | A clickable link does not identify the exact validated ZIP for this stage | Show the link after the business-only summary and before asking for `approve` | Yes, by rebuilding, validating, and linking the exact ZIP |

## Member Type Validation

RULESET.VALIDATE_MEMBER_TYPES owns the exact Type equality policy. Type means
the business RuleType of the parent and referenced Time Rule or child Time Rule
Set; MemberType is only the RULE or RULESET discriminator.

Validate when creating the set, adding or replacing members, preparing any
parent or member import, or changing the parent's Type. Evaluate the complete
resulting membership, including retained members, against the proposed parent
Type before preparing an archive or permitting any operation. Recheck after
an authoritative refresh and whenever parent Type or membership changes;
earlier evidence and archive approvals do not cover a changed definition.
For a new parent with requested members, resolve and check their Types before
the parent-only import; recheck against the committed parent before member
preparation. Parent identity defaulting does not establish Type validity.


Before comparison, resolve an explicitly requested parent business label to its
native CSV code using resolve_parent_rule_set_type. This local input mapping is
not a compatibility mapping between parent and member Types; preserve the
authoritative exported member codes without transformation.

Return matched only when every resulting member has a resolved Type exactly
equal to the resolved parent Type. Do not accept compatibility mappings, case
folding, aliases, coercion, inferred Types, or a TER-only exception. A verified
empty resulting collection may return not_applicable only with a resolved
parent Type. Missing or unresolved Types return missing or unresolved;
unequal Types return mismatched. Each blocking outcome stops at
RULESET.INPUT_ERROR before preparation, preview, approval, or import. Return
all affected members together; never silently drop a member or change its Type.

## Nested Rule Set Graph Validation

RULESET.VALIDATE_NESTED_GRAPH owns the circular-reference policy and uses only
resolve_rule_set_nested_graph for traversal and identity-resolution mechanics.
Validate every reachable nested branch, including unchanged branches and cycles
wholly inside a descendant subtree, before creation, any membership change,
or any parent-only or member-only import. Validate the complete resulting graph,
not just new edges or whether a child returns to the top-level parent. For a new
set, include all requested nested members before the parent-only import; refresh
and revalidate before the member stage. Rerun for changed membership or fresh
export evidence; prior validation cannot cover a different graph snapshot.

Return acyclic only when all reachable branches are completely resolved and
contain no cycle. A verified graph with no nested members may return
not_applicable. A circular path returns cycle; missing, ambiguous, uncommitted,
or otherwise unresolved references or incomplete branch evidence return
unresolved. Both blocking outcomes stop at RULESET.INPUT_ERROR before any
creation, membership change, package preparation, preview, approval, or import.
Graph success never bypasses RULESET.VALIDATE_MEMBER_TYPES or another gate.

A repeated identity on the current active path is a cycle. A repeated identity
only on a separate completed branch is permitted reuse. Duplicate immediate
membership, processing order, effective dates, and exact Type equality retain
their existing independent rules. Never automatically remove members or change
Types to make the graph pass. Disclose graph diagnostics outside Complete Summary.

| Example | Result | Required Disclosure |
|---|---|---|
| A → A | Block | A → A |
| A → B → A | Block | A → B → A |
| A → B → C → A | Block | A → B → C → A |
| A → B → C → B | Block even though the cycle excludes A | Affected root A; circular path B → C → B |
| A → B → D and A → C → D; D has no nested children | Allow graph validation | All branches resolved and acyclic; D is reusable across separate branches |
| A → B → C where C cannot be resolved, or its membership is unknown | Block | A → B → C; unresolved C identity or outgoing-membership evidence |
| One valid branch and another circular or unresolved branch | Block | The valid branch does not excuse the other branch; report every collected blocker |

## Task-Request Authorization Boundary

Source: User-provided instruction for Time Rule Sets.

Read-only searches and setup exports required by the routed workflow are
authorized by the user's task request. Do not ask for separate search or export
approval. Preserve all required approvals for imports and configuration changes.

This policy governs RULESET.SEARCH_CANDIDATES, RULESET.VERIFY_REUSE, and the
setup exports needed for those lookups, dependency resolution, schema-contract
refresh, and approved-request verification. Creating an export process for
these read-only setup exports does not introduce a separate business approval
prompt. Continue to use the declared shared.setup-export.task-level-export
route and its identity, privilege, catalog, persistence, monitoring, and error
checks; this policy does not authorize a substitute route or bypass a failure.

The reuse-or-create choice, effective-date confirmation, validated-package
preview, and separate approvals for prerequisite Time Rules imports, parent
imports, member imports, and other configuration changes remain required.
Task-request authorization for a search or export never approves an import
archive or a configuration change.

## Effective Date Confirmation

Source: User requirement to confirm the effective date and never default it to
the current date.

| Situation | Required Outcome | Action |
|---|---|---|
| Effective start date is missing | awaiting_confirmation | Ask for the intended effective start date; leave it unset and do not prepare an import |
| Date is supplied or selected from verified existing dates but not confirmed | awaiting_confirmation | Present the exact date and ask the user to confirm it before preparation |
| Date is valid and explicitly confirmed for the current intent | confirmed | Record the exact date and confirmation, then continue the existing preparation workflow |
| Date is invalid, ambiguous, or changed after confirmation | awaiting_confirmation | Resolve the date and obtain confirmation of the exact corrected value |
| Unchanged resumed request or approved parent/member continuation | confirmed | Retain the recorded date confirmation for the same request and effective period; do not ask again merely for a new import stage |

RULESET.CONFIRM_EFFECTIVE_DATE owns this gate for creation, explicit updates,
and member additions. For an existing-parent operation, present the verified
proposed effective date rather than automatically selecting the current date.
A reuse choice, a creation choice, or submission of a date alone is not date
confirmation. Confirmation must identify the exact date and applicable request;
retain it with existing task validation artifacts. Date changes invalidate it
and any approval bound to the prior definition. This gate does not replace the
separate exact Data Loader archive approvals. Read-only reuse returns the saved
effective dates without changing them.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_rule_set_nested_graph | Before creation, any membership change, and each parent or member import | Complete resulting reachable graph, all branch-resolution evidence, circular paths, unresolved paths, and affected roots | ora_reference_lookups.md |
| resolve_rule_set_member_types | Every creation, member addition or replacement, import preparation, and parent Type change | Complete resulting membership, expected parent Type, actual member Types, resolution status, and authoritative evidence | ora_reference_lookups.md |
| find_rule_set_candidates | New-set search and suggestion before user choice | candidates or no-candidate result, supplied criteria, match reasons, differences, unknowns, baseline evidence | ora_reference_lookups.md |

## Reuse or Create Choice

Source: User requirement to search with provided information, suggest reuse,
explain differences, and allow creation when the user chooses it.

| Situation | Outcome | Required Behavior |
|---|---|---|
| One or more candidates | awaiting_choice | Show candidate names and relevant settings, explain fit, differences, and unknowns; ask whether to reuse a selected set or create a new one |
| No candidates from supplied details | awaiting_choice | Explain the limited search result and ask whether to create; missing attributes do not block this choice |
| User chooses a specific existing set | reuse | Verify suitability through RULESET.VERIFY_REUSE without modifying the set |
| User chooses creation, including when similar sets exist | create_new | Record the choice and collect missing creation details; do not veto creation because a similar set exists |
| No clear choice or reuse without a specific selection | awaiting_choice | Ask only for the choice or selected candidate; do not prepare a new parent |
| Explicit update, existing-parent member association, or same approved continuation | not_applicable | Preserve the existing supported workflow and approved intent; do not ask for a new reuse/create choice |

RULESET.CHOOSE_REUSE_OR_CREATE owns only the suggestion and user-choice gate.
A recorded choice is reusable for the same unchanged requirement; do not ask
again solely because the request resumes or advances to the member stage.
Material changes to the requirement require refreshed suggestions and choice.
The choice to create is not approval to upload or initiate an import.

## Complete Summary Contract

Generate the Complete Summary only after validation, lookup resolution, and defaulting have produced verified structured values. Always generate it before the provider-owned approval process. Include every user-provided business value and every default actually applied. Omit blank, null, unused, and metadata-only values. Show populated child records only when they have values and use business labels only. Keep implementation-only values internally for validation and provider execution. Do not add warnings, diagnostics, or technical notes.

For Effective Start Date, show exactly the valid date explicitly confirmed by the user in Complete Summary. A missing or unconfirmed date blocks preparation and approval. Never default it to the current date or include it in Defaults Applied. Retain confirmation across unchanged approved stages; a changed date requires new confirmation.

Use this exact user-facing structure:

## Complete Summary

| Business Setting | Selected Value |
|---|---|
| <business label> | <verified business display value> |

## Defaults Applied

| Business Setting | Default Applied |
|---|---|
| <business label> | <verified default display value> |

## Display Value Rules

| Value Kind | Display Value |
|---|---|
| Resolved selection | Verified business display name |
| Verified business meaning | Business-friendly meaning |
| Selected setting | Selected, Not selected, Enabled, Disabled, Yes, or No as applicable |
| Lifecycle state | Business-friendly state such as Draft or Submitted |

## Package-Link Approval Gate

For each stage independently, first validate the immutable ZIP against the
fresh export. Then show the business-only Complete Summary. Outside that
summary, display one clickable link to the exact validated ZIP and state the
stage it represents: parent-only or member-only. Request the provider-owned
`approve` only after that link is visible.

The link must identify the same immutable file that Data Loader will upload.
If any row, literal field state, or ZIP member changes, rebuild, revalidate,
and show a new link before requesting approval. Parent approval never covers a
member ZIP.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| RULESET.VALIDATE_NESTED_GRAPH | decision | 11 | design_enforcement | acyclic->RULESET.DEPENDENCY;not_applicable->RULESET.DEPENDENCY;cycle->RULESET.INPUT_ERROR;unresolved->RULESET.INPUT_ERROR | RULESET.VALIDATE_MEMBER_TYPES | stop | Before creation, any membership change, or any parent or member import; validate every reachable nested branch of the complete resulting graph |
| RULESET.VALIDATE_MEMBER_TYPES | decision | 10 | design_enforcement | matched->RULESET.VALIDATE_NESTED_GRAPH;not_applicable->RULESET.VALIDATE_NESTED_GRAPH;missing->RULESET.INPUT_ERROR;unresolved->RULESET.INPUT_ERROR;mismatched->RULESET.INPUT_ERROR | RULESET.VALIDATE_INPUT | stop | Creating a set, adding or replacing members, preparing any import, or changing the parent Type, before package preparation; validate every resulting member including retained members |
| RULESET.CHOOSE_REUSE_OR_CREATE | decision | 2 | design_enforcement | reuse->RULESET.VERIFY_REUSE;create_new->RULESET.COLLECT_CREATION_DETAILS;awaiting_choice->RULESET.CHOICE_REQUIRED;not_applicable->RULESET.COLLECT_CREATION_DETAILS | RULESET.SEARCH_CANDIDATES | stop | Candidates or no-candidate result are available, or an unchanged choice or supported continuation is recorded |
| RULESET.CONFIRM_EFFECTIVE_DATE | decision | 5 | design_enforcement | confirmed->RULESET.APPLY_DEFAULTS;awaiting_confirmation->RULESET.INPUT_REQUIRED | RULESET.COLLECT_CREATION_DETAILS | stop | Creation, explicit update, or member addition needs an effective date; retain an unchanged confirmation across resumed or approved stages |
| RULESET.COMPLETE_SUMMARY | step | 13 | design_enforcement | summary_ready->RULESET.PRESENT_VALIDATED_PACKAGE;summary_incomplete->RULESET.DEPENDENCY_ERROR | RULESET.DEPENDENCY | stop | A validated immutable Time Rule Sets archive is ready for the provider-owned approval process |
| RULESET.PRESENT_VALIDATED_PACKAGE | step | 14 | design_enforcement | package_linked->RULESET.IMPORT_HANDOFF_READY;package_missing->RULESET.DEPENDENCY_ERROR | RULESET.COMPLETE_SUMMARY | stop | The exact stage ZIP has passed validation and must be linked before approval |
