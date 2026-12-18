# Hcm Groups Design Enforcement

## Mandatory Restrictions

Source: user-directed enforcement of existing update, field-clearing and deletion restrictions, 5 November 2026.

Apply these Design Rules at the skill's Mandatory Restriction Gate, before preparing a payload, DAT, CSV, ZIP, approval preview or provider handoff, and again on resume or changed intent. This is a pre-execution policy check, not a new execution route or permission. Keep existing release-first lookup order and stage-specific evidence requirements. Resolve conditional restrictions only through their already declared lookups; missing evidence blocks the affected preparation, not an otherwise permitted evidence read.

Cite the exact underlying operation or field rule by file, heading and rule/field label; this general policy alone is not the source of a product prohibition. Use the Restriction Sources below and the selected task's declared provider contract. Preserve explicitly supported exceptions, user choices, usage-review approvals and valid field clears. Do not turn a permitted conditional action into a blanket prohibition.

## Restriction Sources

| Source | Restriction Authority |
|---|---|
| ../SKILL.md#csv-export-import-and-validation-workflow | Existing task operation scope, route and execution limits; catalog flags alone do not grant CRUD permission |
| ../SKILL.md#setup-task-metadata | Generic routing metadata has no task-specific update, clear or delete contract; obtain the missing authority before affected preparation, without inventing a runnable workflow |

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 0 | Enforce mandatory restrictions | Apply the Mandatory Restrictions Design Rules at intake and before preparation; recheck when intent, target or evidence changes. Existing conditional evidence reads retain their declared stage and route. |

After mandatory restriction intake, enforce HGR.CHECK_RELEASE_SUPPORT (fixed minimum 27B), then HGR.FEATURE_AVAILABILITY (ORA_HWM_HCM_GROUP_REDWOOD_PAGE_ENABLED), before HGR.INPUT or any other task activity. Only the declared gate-provider reads may precede these checks. Unknown/uncomparable release or unverified enablement blocks preparation and execution, including resumed work. Passing these gates preserves every existing route, metadata check and provider approval.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| An update, field clear or deletion is requested | Blocker | | The requested business effect violates an existing supported-operation, immutable-field, editability, nullability, child-removal or deletion restriction | Block the affected operation before preparation or execution; cite its exact source restriction and offer only documented supported alternatives | No |
| A restricted change is accompanied by approval or a waiver | Blocker | | User approval, waive and proceed, risk acceptance, administrator authority, a Data Loader waiver, successful Business Object Validation or a readiness override is used to bypass an existing restriction | Reject the waiver; approval and readiness do not expand the task's operation or field permissions | No |
| A different encoding or operation is proposed for a restricted effect | Blocker | | Null, #NULL, blank input, upsert, child omission or collection replacement, delete-and-recreate, or an alternate skill, API, browser, loader or import route would accomplish the prohibited change | Evaluate the actual effect on the existing record and its children; reject the workaround without converting the operation, resetting identity or history, or silently dropping requested changes | No |
| Permission or conditional evidence is unresolved | Blocker | | The task or declared provider does not establish permission for the requested effect, or required current evidence cannot be verified | Report the specific capability or evidence gap; use only already declared evidence reads and resume affected preparation only after the existing checks pass | No |
| Resolver or preparation execution is selected | Blocker | | The proposed route creates a per-request Python coordinator for lookup resolution, data preparation, export retention or result recording, duplicates shared tools, or substitutes a generated runtime workaround for a missing core capability | Execute the declared resolver rules directly over shared-client responses and reuse existing Data Loader and project services through host tools. Report the exact reusable-tool capability gap if one remains; do not create a request-specific script to proceed | No |
| Complete Summary rendering or provider handoff is evaluated | Blocker | | At the rendering/handoff stage, Complete Summary is missing, generated from unverified/unstructured input, omits a user-provided business value or an actually applied business default, loses a populated child's business association, includes a blank/null/unused/metadata-only value, exposes technical values/names, or adds warnings/diagnostics/technical notes | Always generate the business-only Complete Summary from the verified structured projection and actual default ledger using the contract below; resolve incomplete display evidence before rendering. Earlier design validation checks projection readiness; a summary not yet generated is not an error before its rendering node. Keep execution values internally. No technical fallback, warning row or approval bypass | Yes, regenerate from verified structured fields |
| Create duplicate/equivalent candidate check | Blocker | search_hcm_groups_for_reuse | Ordered complete search is absent, a candidate or creation is silently selected, or any matches lack an explicit user reuse-or-create decision | Check case-insensitive exact name, then partial name, then all explicitly supplied non-name business criteria. Stop at the first successful phase, display every candidate and wait for the choice. Empty fallback criteria and incomplete evidence never prove equivalence or no match | No |
| Create chooses Reuse Existing | Blocker | load_hcm_group_context | The selected persisted identity is not verified, requested create values/defaults would be applied to it, or a Data Loader mutation/approval preview would be produced for reuse | Return the selected current group and persisted GroupId unchanged. Cancel any active create-load session before the read-only return. Requested changes are a separate normal update workflow with its existing checks and approval | No |
| Create continues as new | Blocker | check_hcm_group_name_unique | Candidate choice is unresolved, the name conflicts, or Create New is treated as authorization to bypass provider preparation, constraints or approval | Require a complete no-match or explicit Create New decision plus a unique name. A rename or changed criteria requires fresh search and any necessary fresh source/session. Apply existing creation and Data Loader approval gates | No |
| ID population is prepared for provider handoff | Blocker | review_hcm_groups_dataloader_metadata | Operation-specific ID validation has not passed, current key fields/actions or numeric format/precision are unresolved, a generated local key is missing, nonnumeric, duplicated across new records or inconsistent with its parent, or generated keys are presented as persisted identities | Require HGR.IDS and HGR.RESOLVED_INPUT to pass before preview. Apply the numeric local create-key and persisted update-ID rules owned by ora_defaulting_rules.md and ora_input_validation.md. The authored correlation strategy requires no separate server-side substitution proof; preserve live action/field/hierarchy validation, the existing-child identity rules and immutable pending loads | No |
| A request combines supported and prohibited changes | Blocker | | Preparation omits a rejected change, substitutes a default or retained value, or presents partial work as the complete request | Retain and disclose every requested change and blocker; propose a supported revised scope and wait for the user's explicit choice before preparing it, then apply the existing validation and single provider approval workflow | No |
| Editable group save is requested | Blocker | load_hcm_group_context | Existing group is legacy HXT with EvalSourceCode exactly null, non-HXT, archived, or current record loading has failed | Stop normal definition editing. Distinguish normal save from separately supported state actions; do not turn UI read-only into a blanket prohibition on restore/delete | No |
| New or edited group becomes Active | Blocker | | No verified saved rule ID and no applied Group/Value Set row is present | Supply a valid membership definition before Active status; Draft does not remove other required checks | No |
| Group row references the current group | Blocker | | Selected Group reference ID equals current GroupId | Reject self-reference | No |
| Group rows repeat a Group reference | Blocker | | More than one applied Group row references the same GroupId | Reject duplicate Group references. The supplied routine does not check duplicate Value Set references; do not claim it does | No |
| Group name is being saved | Blocker | check_hcm_group_name_unique | Another GroupId exists for the trimmed name | Request a unique name; exclude only current GroupId during edit | No |
| Editing a group with Group references | Blocker | read_hcm_group_backlinks | Any referenced Group directly references the current Group, or required dependency evidence is incomplete or unreadable | Reject a direct two-group loop or missing evidence. This source does not implement recursive detection of longer loops | No |
| Archive requested | Blocker |  | Standalone archive or a status update would implement the explicitly deferred archive effect | Return deferred-operation scope; do not encode archive as an ordinary create/update | No |
| Restore requested | Blocker |  | Standalone restore or an ordinary update would implement the explicitly deferred restore effect | Return deferred-operation scope; HXT/archive guards remain source facts, not a newly selected execution route | No |
| Entire-group deletion requested | Blocker | load_hcm_group_context | Exact persisted parent identity is unresolved, ApplicationUsageCode is not HXT, current parent loading fails, or a verified deletion-specific usage/dependency restriction forbids deletion | Permit parent deletion only after exact target resolution and current parent DELETE/provider review. The source's delete action requires HXT; legacy EvalSourceCode=null and archived status are normal-save guards, not automatic delete prohibitions. Preserve any backend dependency rejection; do not remove references or children automatically | No |
| Parent deletion Time Profile usage | Blocker | check_hcm_group_time_profile_usage | Any matching GroupId assignment, including future or ended assignments, or missing, failed, malformed, incomplete or stale evidence | Display every matching ProfileName with DateFrom and DateTo as business labels. Resolve references through the owning workflow before retrying; do not unlink automatically. Complete no-match covers Time Profiles only and permits remaining deletion checks, not automatic deletion | No |
| Parent deletion provider handoff | Blocker | review_hcm_groups_dataloader_metadata | Parent item DELETE is not advertised, exact hcmGroups Data Loader parent-delete representation is unsupported or ambiguous, persisted GroupId differs from the loaded target, or captured rows imply create/update/child removal instead of the approved parent deletion | Use the current Data Loader session and its single immutable preview/approval workflow. The verified REST target is hcmGroups/{GroupId}; a known endpoint alone grants no direct REST execution. No dummy IDs or synthetic cascade operations | No |
| Membership refresh or member action requested | Blocker |  | ESS membership refresh or member browsing outside core definition work is requested | ESS refresh is explicitly deferred. Explain that acceptance is not completion and that no ESS runner or automatic monitoring is selected by this task | No |
| Group/Value Set rows are changed | Blocker | read_current_hcm_group_rows | A pending row is treated as applied, an incomplete snapshot is used for update reconciliation, or omission is interpreted as a delete | Use explicit add/update/remove/reorder intent, verified returned child identity and the complete current snapshot. UI row changes are local until parent save; core.data-loader owns actual child processing. Never copy Time Profiles child keys | No |
| Evaluation Criteria authoring requested | Blocker |  | A request creates or edits evaluation criteria or assumes external rule-builder persistence | Return deferred-operation scope, as explicitly selected by the user. Keep existing saved-rule reference verification supported through verify_saved_hcm_group_rule; do not infer that referencing a saved rule creates criteria | No |
| Correct/end-date/history/change-detail or flexfield editing requested | Blocker | | A writable contract is inferred from membership date search filters, legacy displays or absence of inspected UI controls | No such local mutation path is documented in this source; report the task capability gap rather than a universal Fusion product prohibition | No |
| Field clear, ListId removal or collection replacement requested | Blocker | review_hcm_groups_dataloader_metadata | Requested field is required, read-only, non-nullable or not supported for clearing by the reviewed hcmGroups provider contract, or a collection replacement/deferred operation is being inferred | Apply Time Profiles' explicit-intent/omission distinction as workflow precedent. Preserve clear intent separately; permit only metadata-confirmed editable nullable fields and provider-supported clear representation. Unknown eligibility blocks that requested effect; never default, drop or silently preserve a rejected change | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| load_hcm_group_context | Existing-record policy/state checks | Exact current identity, usage, source and status | ora_reference_lookups.md |
| check_hcm_group_time_profile_usage | Entire-group deletion before preparation or resumed submission | Complete target-bound Time Profile usage and assignment dates; matches or unresolved coverage block deletion | ora_reference_lookups.md |
| resolve_hcm_group_delete_identity | Entire-group deletion | Exactly one persisted parent identity; supplied ID/name agreement | ora_reference_lookups.md |
| search_hcm_groups_for_reuse | Create before mutation preparation | Complete first matching phase and candidates, explicit decision or complete no-match | ora_reference_lookups.md |
| check_hcm_group_name_unique | Create or editable save | Unique-name result excluding only current record | ora_reference_lookups.md |
| read_hcm_group_backlinks | Edit with Group references | Complete direct backlink evidence | ora_reference_lookups.md |
| read_current_hcm_group_rows | Existing membership is changed or reviewed | Complete keyed includedGroups snapshot and explicit change mapping | ora_reference_lookups.md |
| review_hcm_groups_dataloader_metadata | Any mutation preparation or explicit clear | Current hcmGroups field, operation, key, relationship and nullable/clear eligibility evidence | ora_reference_lookups.md |

## Source Interpretation and Readiness

Sources: HCM Groups Technical Design Document for FSCR, version 3, updated 18 November 2026; static time-ui baseline 9a641bcef237c879bc03ca245c2c4e73972e4378. Hand-Authored-HCM-Groups.txt is the developer-supplied field/section brief. UI observations are source facts, not tenant-tested API contracts. The original design-source baseline supplied no current-release public Oracle documentation or live Fusion metadata; runtime must verify reconstructed paths and the operation-specific provider contract. Later authoring amendments are identified below.

The existing Mandatory Restrictions and Restriction Sources remain binding. The user expanded this phase to core group create/update/delete, membership rows and existing saved-rule references; archive/restore, criteria generation and ESS refresh remain deferred. Parent deletion is now supported conditionally through the existing Data Loader route, not a direct REST action from these resources.
The source supports ordered child additions/removals and normal editable saves; it does not establish a universal ban on updating children. Conversely, visible UI calls are not authorization to execute them through FSCR. Current SKILL.md selects core.data-loader, REST, hcmGroups; its provider contract owns registration, import preparation, approval and writes.

Source crosswalk: field optionality and row requirements come from the developer brief plus design sections 8 and 10; defaults from section 9; editability/status helpers, operation guards and direct-loop checks from sections 10-11 and section 13 source evidence; unresolved endpoints/external components from sections 5, 6 and 14. The brief's "Archived" is a display meaning: source recognizes ORA_HWM_GRP_STATUSES_INACTIVE and ORA_HWM_GRP_STATUSES_ARCHIVED as archived, while archive action sets INACTIVE. Do not infer unrestricted user selection of archive status from the brief.

## Complete Summary Contract

Always generate the Complete Summary for each validated create, update, parent deletion and selected reuse outcome after validation, lookup resolution, and defaulting or preservation. Generate it only from the verified structured projection defined in ora_input_validation.md, not from raw source text, model recollection, a previous summary or an error payload. Include every user-provided business value and every default that was actually applied. Parent user selections use Complete Summary; actual defaults use Defaults Applied, with business child names or display positions to distinguish child defaults. Add populated child selections/changes as business-named sections using business labels only. Do not show empty child sections. Meaningful false and zero values are populated selections, not blank values.

Never display IDs, codes, keys, internal identifiers, opaque links, request IDs or fingerprints; REST fields/names, API paths/methods, payload fields, DAT columns/directives/discriminators or database columns; resolver names, rule IDs, task-node names, internal statuses or technical file names in this summary. Translate IDs to resolved business display names, codes to verified business meanings, booleans to Selected/Not selected, Enabled/Disabled or Yes/No as appropriate, and internal statuses to verified business-friendly values such as Draft or Submitted. Use Submitted only when supported by the verified actual state. A raw true/false value or internal code is never a fallback for missing business display evidence. Technical-only generated identity values are kept internally, not reclassified as business defaults.

Omit blank, null, unused, and metadata-only values. Do not add warnings, diagnostics, technical notes, provenance markers, artifact links or additional approval questions. Do not silently drop a populated business value because its display label or meaning is unresolved: finish its existing declared verification path before the summary stage. Keep all technical values internally for validation and provider execution. Escape Markdown table separators and line breaks in verified business text without changing its displayed business meaning.

Use this exact populated-section format:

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

Always retain both main headings. When no business defaults were actually applied, replace the Defaults Applied table with the plain sentence No defaults applied. Do not invent a default row or render an empty table. Add each populated child section after the main sections using a verified business heading and Business Setting / Selected Value columns; do not show empty sections or an internal child discriminator. Child default rows belong in Defaults Applied with a business child qualifier rather than losing their association.

Display the Complete Summary, Defaults Applied and populated child sections in the same final user-facing response as the provider-owned approval preview, without changing provider execution or approval ownership. Do not place the summary only in a progress/commentary message, an earlier response, or a collapsed update. The final approval response contains the complete business summary first, followed immediately by the provider's own approval preview verbatim and its single approval question. Preserve the provider's later contextual affirmative and exact pending approval binding; do not add another confirmation or treat a reuse/create choice as submission approval. The business-only content restriction applies to the summary sections; the provider preview remains a separate, unchanged block below them. Summary display does not modify captured records, schemas, load options, target or immutable approval binding. A subsequent request change follows existing cancellation, validation and fresh-approval rules. Reuse gets the same business-only summary in its final read-only return and never enters provider approval or submission.

Presentation precedent: Time Device Event Mapping Sets, ora_design_enforcement.md, Gate provider approval and Approval Artifact Disclosure, places its business summary in the approval response. Apply that same-response behavior here. Do not copy its archive-link requirement into HCM Groups: the current Data Loader session creates DAT/ZIP only after approval, so this presentation change neither generates an archive early nor adds an alternate file-based approval route.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| HGR.REUSE_SUMMARY | step | 123 | design_enforcement | rendered->HGR.REUSED;blocked->HGR.ERROR | HGR.REUSE_CONTEXT | stop | For verified selected reuse, validate the structured business projection/provenance and always render Complete Summary with No defaults applied when appropriate; keep persisted IDs internal, then return read-only without provider approval |
| HGR.DESIGN | step | 140 | design_enforcement | allowed->HGR.COMPLETE_SUMMARY;blocked->HGR.ERROR | HGR.SUMMARY_INPUT | stop | Apply every applicable Design Rule and retained Mandatory Restriction Gate before preparation, summary, handoff and resume |
| HGR.COMPLETE_SUMMARY | step | 147 | design_enforcement | rendered->HGR.HANDOFF;blocked->HGR.ERROR | HGR.DESIGN | stop | Always render the exact business-only Complete Summary from the validated structured projection and actual default ledger after all applicable checks, then transition to the unchanged provider-owned approval process |

## Blocker Resolution Record

| Previous issue | Resolution | Evidence or retained boundary |
|---|---|---|
| Input authority | Selected-task captured records/native sources from the active core.data-loader session; explicitly supplied local normalized inputs only during preparation | core/data-loader/SKILL.md Host workflow and references/task-rule-registry-execution.md; no reread during the same approval session |
| Omission and clear intent | Adopt the reviewed Time Profiles distinction between explicit clear intent and omission; require current hcmGroups operation/field eligibility and supported provider representation | Time Profiles Field Validation is workflow precedent; no Time Profiles field nullability or child keys are inherited |
| Missing fixed tenant/backend | Resolve {FA_HOST} from the selected runtime environment; verify advertised describe contracts before source-reconstructed resource reads | Technical design sections 5 and 14 plus Time Profiles runtime {BASE} convention; no live tenant verification is claimed |
| Common lookup service alias | Delegate through Manage Common Lookups with exact task lookup types unchanged | Time Profiles Common lookup delegation and existing Time and Labor Common provider |
| Group and Value Set name resolution | Explicit ID validation or bounded candidate retrieval with explicit user selection | HCM Groups R14/R15 and Time Profiles HCM Group LOV pattern; no invented value-set text query |
| Provider operation/artifact uncertainty | Review current exact hcmGroups registration, sample/attribute metadata, operation, writable fields, key forms and relationships before preparation; use the provider's immutable preview and single approval | Time Profiles metadata-preflight pattern and current core.data-loader contract; missing runtime support blocks the requested effect |
| Criteria generation and refresh defaults | Deferred by explicit user scope decision; no refresh date default or criteria-generation node in core validation | Core group create/update, membership rows and existing saved-rule references remain executable through the selected provider when runtime checks pass |
| Parent deletion | User explicitly added entire-group deletion to scope; technical design R6 and state-action source require HXT and a persisted parent ID. Require complete no-match Time Profile usage evidence and verify live parent DELETE and Data Loader support before preparation and approval | Do not apply normal-save legacy/archive restrictions to delete or infer a comprehensive no-usage check. Backend dependency rejection is authoritative; no automatic reference removal |
| Archive/restore | Remain outside the confirmed scope; keep source guards documented and reject alternate encodings of those effects | Parent deletion support does not authorize archive/restore |
| Known source limitations | Retain direct-two-group loop coverage, no duplicate Value Set guarantee and non-atomic parent/child behavior; expose partial and uncertain results | Technical design sections 10-11; do not invent stronger product behavior |
| Time Profiles monitoring precedent | Do not copy its task-specific automatic-monitoring directive into HCM Groups | Current core.data-loader requires a later explicit status/results request; no automatic polling follows initiation |

## Deferred Capability Gaps

| Capability | Missing source contract | Effect on this phase |
|---|---|---|
| Evaluation Criteria generation/editing | External condition-builder fields, persistence, keys and execution route remain undocumented | Explicitly deferred; requesting it returns unsupported scope without running a substitute workflow |
| ESS membership refresh | UI submission contract is described but an FSCR task-authorized provider route and completion contract are not selected | Explicitly deferred; no refresh-date default is applied |
| Parent archive/restore | Source UI operations are described, but they are not selected core operations | Deferred; entire-group deletion is separately supported through its current provider checks and approval |

## Reviewed Authoring Sources

- User-directed Complete Summary contract, 20 November 2026: verified structured business values only, all verified user selections and actually applied defaults, populated business-labelled children, no technical leakage or diagnostic notes, and unchanged provider approval/execution ownership. User explicitly selected No defaults applied when no defaults were assigned. Explicitly requested offline contract tests are task-local tests, not per-request runtime coordinators.

- User-approved reuse-or-create authoring prompt, 20 November 2026: candidate reuse is read-only, Create New retains unique-name and provider approval gates, update/deletion rules and the shared-tool-only boundary remain in force.

- User-directed shared-tool execution amendment, 20 November 2026: resolver rules are evaluated through existing shared tools; no per-request Python coordinator or generated runtime workaround.

- HCM Groups technical design, version 3, static source baseline 9a641bcef237c879bc03ca245c2c4e73972e4378; source limitations are preserved.
- Hand-Authored-HCM-Groups.txt supplied in this chat.
- User-requested Time Profiles review: pillars/hcm/workforce-time-management/time-and-labor-foundation/time-profiles/ora-resource/ora_input_validation.md (explicit clear/omission and metadata preflight), ora_reference_lookups.md (runtime host, Common Lookup delegation and Group LOV), and ora_error_handling.md (provider ownership and uncertain results).
- Current core/data-loader/SKILL.md and references/task-rule-registry-execution.md are authoritative for captured-source Task Hook input, provider preparation, approval, submission and status boundaries.
- User's updated scope decision: core group create/update/delete, membership rows and existing saved-rule references; defer archive/restore, criteria generation and ESS refresh. Time Profiles' profile-specific field, effective-date, history and assignment contracts are not copied.
- User-authorized parent-deletion amendment, 20 November 2026: support entire HXT group deletion through core.data-loader after exact persisted identity and current DELETE/provider checks. User supplied hcmGroups/{GroupId}; existing technical design R6 and state-action evidence describe HXT delete, no body, no explicit concurrency header, and dependency-specific backend rejection. Captured deployed OpenAPI advertises parent item DELETE; runtime must recheck live metadata. This authoring change performs no Fusion operation.
