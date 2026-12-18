# Time Layout Sets Design Enforcement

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
| 0 | Verify feature availability | After the release gate, require verify_time_layout_sets_feature_enabled before capability metadata or any layout activity. Use current-user Enabled or the exact site-level fallback Y only when effective value is unavailable. |
| 1 | Validate selections | Confirm consumer and lookup dependencies. |
| 2 | Search and prevent silent duplicates | Search, update, and delete retain strict identity selection. Every create compares only original user-supplied business reuse criteria; the requested new Name is checked independently for conflicts and never hides differently named candidates. Generated and defaulted values never expand the criteria. Follow Create Reuse Comparison, including nonblocking inconclusive reads and explicit complete-match choices. |
| 3 | Validate layout | Enforce field, total, and Web Clock rules. |
| 4 | Present Complete Summary | Present the complete business-only summary from verified structured values in the user-visible response immediately before provider handoff. Include selections, applied defaults, and populated children. A progress-only message does not satisfy this gate. |
| 5 | Handoff readiness | Hand the validated configuration and the same complete business summary to core.data-loader after the user-visible summary is delivered. Data Loader retains ownership of approval capture and execution. |
| 6 | Gate side effects | Require preview and current approval before import. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Every request after the release gate permits continuation | Error | verify_time_layout_sets_feature_enabled | The exact option cannot be verified as Enabled for the current user, or as Y at the exact site level only when effective value is unavailable; an explicit Disabled effective value always blocks | Stop and show: “Time Layout Sets can’t continue because its administrator layout-set feature isn’t enabled or could not be verified. Ask your Time and Labor administrator to enable it for your user or verify its site-level value, then start a new session. This task doesn’t change profile options.” The incomplete-reuse exception does not apply to this feature gate. | No |
| Project Team Membership selected | Error |  | Project Costing is absent | Select Project Costing first | Yes |
| A default-eligible value is absent from the prepared Data Loader source or final archive | Error |  | An applicable documented default was not materialized before preview | Apply the documented default and regenerate the immutable archive | Yes |
| Create requested | Error | resolve_default_time_card_layout_totals | Any delivered default Time Card Layout Total is absent, replaced, or marked for deletion in the prepared source or final archive, including when custom totals are supplied | Preserve every delivered default total. Its Display Name and associated properties, including Show in Reported Time and Show in TimeCard, may be edited. Custom totals must not replace delivered defaults. Regenerate the immutable archive after correction | Yes |
| Existing Time Card Layout Totals are changed | Error | search_time_layout_sets_by_criteria | A proposed change replaces or deletes a delivered default total from the selected current aggregate snapshot | Preserve the delivered default totals as existing rows. Allow edits to their Display Name and associated properties, including Show in Reported Time and Show in TimeCard; retain unspecified properties. Block replacement or deletion before preview or import | Yes |
| Create requested with Time Consumer Sets | Error | resolve_default_time_card_fields | The generated default Time Card Fields are absent, are not linked to the new Time Entry Layout, or were generated for a different consumer selection | Retrieve the fields for the selected consumers and regenerate the immutable archive | Yes |
| Create through Data Loader | Error |  | A Time Layout Set, Time Entry Layout, Web Clock Layout, or Web Clock Button local correlation is missing, nonnumeric, reused across levels, or is not repeated in its documented child reference | Allocate unique numeric-only local correlations and repeat each only in its documented descendants | Yes |
| Create through Data Loader | Error |  | Code, LayoutCode, ButtonSetId, ButtonId, or TimeCardFieldTemplateId is used as a structural parent-child relationship key, or a loader-local correlation is treated as a persisted Fusion identifier | Use only the documented local correlation fields for a create; retain codes and lookup-selection IDs as business values and use persisted Fusion IDs only for updates or deletes | Yes |
| Web Clock Layout is configured | Error |  | A Web Clock Layout does not repeat its parent TimeLayoutSetId, a Web Clock Button does not repeat its parent WebClockLayoutId, or a Button Time Card Field does not repeat its parent WebClockButtonId | Correct each direct parent-reference ID before preview | Yes |
| Web Clock Layout is configured | Error |  | Button or Button Time Card Field DisplaySequence is missing, nonpositive, duplicated within its direct parent, or nondeterministic | Assign a positive sequence in deterministic row order within the direct parent | Yes |
| Web Clock Layout is configured | Error | resolve_web_clock_button | The resulting Buttons section of any configured Web Clock Layout lacks at least one In event button or at least one Out event button, or a button's event cannot be verified | Validate each Web Clock Layout separately using the resolved EventCode and EventMeaning. Require at least one In event button and one Out event button before submission, preview, or import. For updates, include unchanged buttons and apply proposed additions, edits, and removals before checking. Do not infer the event from DisplayLabel or combine buttons across layouts. Stop and request the missing button selection or event resolution when the check fails | Yes |
| Create or update configures time card fields | Error |  | Include in List View is enabled for more than three configured time card fields in the resulting Time Entry Layout, counting unchanged fields as well as added or edited fields | Allow Include in List View to be enabled for zero, one, two, or three configured time card fields. When the count exceeds three, stop before preview or import and ask the user which fields should remain enabled; do not silently disable selections | Yes |
| A criteria search or create duplicate check is prepared | Error | compare_create_time_layout_sets | A create skipped the comparison attempt, added defaulted or omitted criteria, ignored a supplied reuse criterion, used the proposed new name to hide candidates, withheld matching candidate names or matched values, fetched unrelated child details, or claimed full configuration equivalence from an input-only match, or continued past a complete match without a current explicit choice; or a search, update, or delete used incomplete identity data | For create follow Create Reuse Comparison and disclose inconclusive coverage without blocking preparation. For search, update, and delete complete the strict paginated identity lookup. Never convert incomplete comparison into no match. | Yes |
| Update or delete requested | Error | search_time_layout_sets_by_criteria | A candidate meeting every supplied condition was not selected completely, the persisted numeric TimeLayoutSetId, WebClockLayoutId, WebClockButtonId, or leaf TimeCardFieldInstanceId is unavailable, or a supplied value is a code, lookup-selection ID, random value, or Data Loader correlation | Resolve and use only Fusion-returned persisted numeric IDs for the selected target records | Yes |
| Update or delete requested | Error | search_time_layout_sets_by_criteria | A create-only local correlation is reused for an update or delete | Use the create correlation contract only for new records; use Fusion-returned persisted numeric IDs for updates and deletes | Yes |
| Update requested for any child section | Error | search_time_layout_sets_by_criteria | The final archive omits a `PATCH` context row for any ancestor in the changed child's live hierarchy | Add every ancestor `PATCH` row in root-to-child order and regenerate the immutable archive | Yes |
| A validated request is ready for provider-owned approval | Error | | Complete Summary is absent, truncated, replaced with a reference to an earlier message, shown only in progress commentary, or differs from the validated configuration; contains a blank, metadata-only, technical, identifier, code, key, opaque link, request detail, fingerprint, diagnostic, or warning; omits a verified user selection or actually applied default outside the totals presentation exclusion below; shows the excluded Time totals column or setting details; or uses a technical label where a verified business label is available | Present the exact complete business-only summary format below in the user-visible handoff response, then pass the validated configuration and that summary to the provider-owned approval process | Yes |
| Import requested | Error |  | Preview, identity, validation, or approval incomplete | Complete required workflow first | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| verify_time_layout_sets_feature_enabled | Every request after the release gate and before capability metadata or layout activity | Exact option availability through Time and Labor Common Manage Profile Options; effective current-user evidence or permitted site fallback | ora_reference_lookups.md |
| resolve_default_time_card_layout_totals | New layout is prepared, including when custom totals or default-total property edits are supplied | All generated default timeTotalsHoursCategories rows | ora_reference_lookups.md |
| resolve_default_time_card_fields | Create requested with Time Consumer Sets | Generated timeCardFields rows with returned TimeCardFieldTemplateId, Name, Label, Description, and row-order DisplaySequence | ora_reference_lookups.md |
| resolve_web_clock_button | Web Clock Layout is configured | Verified ButtonId, EventCode, and EventMeaning for the buttons in each resulting Web Clock Layout | ora_reference_lookups.md |
| search_time_layout_sets_by_criteria | Search, update, or delete | Complete matching aggregate, persisted IDs, and selection evidence | ora_reference_lookups.md |
| compare_create_time_layout_sets | Every create after required lookups and defaults | User-supplied comparison criteria, coverage, differences on those criteria, known name conflicts, and explicit complete-match choice | ora_reference_lookups.md |

## Required Complete Summary Format

Generate exactly this business-only structure after validation, lookup resolution,
and defaulting or preservation. Add a populated child section only when it has
business values; do not render empty child sections. The complete summary must
remain visible in the final task response preceding provider handoff; progress
commentary alone, a file link, or an earlier summary reference is insufficient.

```md
## Complete Summary
| Business Setting | Selected Value |
|---|---|
| <business label> | <verified business display value> |

## Defaults Applied
| Business Setting | Default Applied |
|---|---|
| <business label> | <verified default display value> |
```

The summary must include every verified user-provided business value and every
actually applied default within the totals presentation scope below. Display identifiers as resolved business display
names, codes as verified business meanings, and booleans as Selected or Not
selected, Enabled or Disabled, or Yes or No. Display internal statuses using a
verified business-friendly status such as Draft or Submitted. Keep technical
values internally for validation and provider execution.

For populated Time Entry Layouts, include the verified format, precision, date
format, blank rows, ordered field names and labels, placement and every other
populated supported business setting. For totals, show every retained total
with its display label and order. The totals table must show only Total,
Reported-time grid, and Scoreboard columns. Omit the Time totals column and
its setting details from Complete Summary and Defaults Applied. Preserve and
validate ShowInTimeTotalsFlag internally in the prepared source and provider
handoff; hiding this setting does not change its configured value or default.
Include populated Web Clock
settings and children only when configured. Use the exact verified business
labels; do not invent meanings for unresolved values.

## Data Loader Handoff Boundary

Handoff requires completed release, feature, capability, dependency, input,
defaulting and business-design gates; a resolved reuse choice when applicable;
no unresolved name conflict; and delivery of the complete business summary.
Pass the validated configuration, task context, reuse choice and unchanged
business summary to core.data-loader. Summary delivery belongs to this task;
approval capture, upload, initiation and execution-result reporting belong to
Data Loader. This task must not collect a second submission approval, fabricate
a provider preview, submit directly, or claim that handoff created the layout.
A reuse choice authorizes preparation only. Provider validation or source
changes that affect business values require a refreshed task summary before
provider approval.

## Create Choice Gate

For a complete match on supplied inputs, identify those inputs and ask whether to use it or create a new layout, with Cancel
also available. For multiple complete matches, require the selected existing
layout when Use existing is chosen. Awaiting a reply is not consent. An unchanged
pending choice resumes at TLS.CHOOSE_CREATE_OR_REUSE; changed supplied criteria or candidate values for those criteria restart the workflow with fresh comparison. Use existing is read-only and terminates
without a Data Loader submission. Create separately still requires the normal
summary, validation, and provider-owned load approval. A known exact-name conflict
requires a different user-approved name before preview; never invent a suffix or
overwrite the existing layout. A reuse comparison limitation is disclosed outside
the business-only summary and is not itself a blocker.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TLS.ENFORCE_DESIGN | step | 50 | design_enforcement | compliant->TLS.PROVIDER_APPROVAL;blocked->TLS.HANDLE_ERROR | TLS.APPLY_DEFAULTS | stop | Validate business design, reuse choice and readiness, then present the complete business summary in the final task response before provider handoff |
| TLS.CHOOSE_CREATE_OR_REUSE | decision | 46 | design_enforcement | awaiting_choice->TLS.AWAIT_DUPLICATE_CHOICE;use_existing->TLS.REUSE_SELECTED;create_separately->TLS.ENFORCE_DESIGN;cancelled->TLS.CANCELLED;blocked->TLS.HANDLE_ERROR | TLS.COMPARE_CREATE_REUSE | stop | A verified complete match or multiple complete matches requires a current explicit Use existing, Create separately, or Cancel choice; resume unchanged pending choices here |
