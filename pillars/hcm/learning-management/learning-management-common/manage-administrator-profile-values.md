---
task_code: "FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES"
task_name: "Manage Administrator Profile Values"
parent_skill_id: "hcm.learning-management.learning-management-common"
pillar: "HCM"
offering: "Learning Management"
functional_area: "Learning Management Common"
functional_area_code: "ORA_LEARNING_MANAGEMENT_COMMON"
available_flag: "Y"
export_import_supported_flag: "Y"
csv_export_import_supported_flag: "Y"
dataloader_import_mode: "FSM"
businessObject: ""
source_catalog: "knowledge/setup-task-catalog/effective/setupTasksAll.json"
---

# Manage Administrator Profile Values

## Setup Task Metadata

- Task name: `Manage Administrator Profile Values`
- Task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`
- Available: `Y`
- Export/import supported: `Y`
- CSV export/import supported: `Y`
- CSV export/import routing: `supported`
- Data Loader import mode: `FSM`
- Business Object: ``

## Learning Scope and Execution Gate

Read [the Common skill](SKILL.md), its selected provider contract and the task's
compiled resource plan before using this metadata. Catalog availability and
CSV/export flags are not execution approval. Validate enabled/updatable level, exact allowed values and consumer impact; recommendations are not defaults; keep the seven Redwood flags separate from Grow and the release-dependent Communities row.

Readiness here is rule-contract readiness only; environment, privileges, current
state, exact values and approval still require the selected provider's gates.

## CSV Export, Import, and Validation Workflow

`CSVExportImportSupportedFlag` is `Y` for this task, so route task setup data work through the relevant skills:

1. Export task setup data with `shared.setup-export.task-level-export`.
2. Validate exported or prepared task setup data with `shared.validation.setup-data-validator`.
3. Import setup task data with `core.data-loader`.

Use this task metadata when invoking those skills:

- Offering: `Learning Management`
- Functional area / Setup Object: `Learning Management Common`
- Setup task name: `Manage Administrator Profile Values`
- Setup task code: `FND_MANAGE_ADMINISTRATOR_PROFILE_VALUES`




## Usage

Use this metadata file when planning, sequencing, exporting, importing, or validating setup data for `Manage Administrator Profile Values` under `Learning Management Common`.

Use the packaged decision guidance and [public Oracle sources](references/taxonomy-and-sources.md).
Implementation recommendations are distinct from product defaults and tenant evidence.
Use [Common workflow](references/workflow.md) for intake, proposal, approval and
reconciliation. This is task-specific guidance within the Common skill, not a
new nested skill or a new executor.

## Profile Options: Decide the Learning Experience

Customer navigation: **Setup and Maintenance > Tasks > Search > Manage
Administrator Profile Values**. Configure existing values; do not recreate
Oracle-delivered profile definitions. Before proposing a write, confirm the
definition, editability, allowed values, enabled levels, and any applicable
overrides through the profile provider. Do not assume all options are Boolean
or that every change belongs at Site level.

### Entry paths and baseline-aware questions

For a general explanation, use [setup guidance](references/setup-guidance.md)
without reading tenant settings. The paths below apply to a tenant-specific
assessment or change proposal, not an introductory setup question.
Choose the entry path from the information supplied:

| Input available | Next step |
| --- | --- |
| No usable business decisions | Read the selected, authorized baseline where supported, then group only applicable unanswered business questions. Show recommendations with their business reasons; do not select answers for the implementer. |
| Partial decisions or draft values | Acknowledge accepted choices and valid exceptions. Validate supplied values, retain their source, and ask only for the gaps. |
| Complete intended-value input | Validate the entire selected scope and compare with current settings. Return the delta and exceptions without repeating answered questions. Complete input is not execution approval. |

Before asking BQ-03 or BQ-09 solely to fill a prerequisite, check the actual
configured value. A valid populated Site language or governed BI folder needs
no replacement question. Check a supplied change or conflicting value even if
the prerequisite is populated; "only if blank" does not hide invalid input.
A failed read is `Not validated`, not blank. Keep planning useful, but do not
call its recommendations a tenant-validated delta.

Suppress Teams-specific enablement questions when the provider decision is
already known to be non-Teams or none; do not infer an N write. Ask join timing
only when virtual sessions are relevant or the implementer explicitly requests
it. Ask about template customization independently of Outlook. Retain the
scheduled-process language prerequisite described below when applicable.

### Review categories

Use these implementation review categories to keep the conversation focused.
They organize this skill's advice; they are not Oracle-mandated defaults:

Apply the input-mapping rules in [profile attachment interpretation](#profile-attachment-interpretation).
Never use a sample "Current tenant setting" column as a live baseline, submit
a placeholder, or copy a source's summary counts into a proposal.

| Category | Customer guidance |
| --- | --- |
| Required when applicable | Explain the prerequisite and propose a value only when the relevant condition is true and the verified setting is missing. A populated value still needs validity checks; a failed read is not a missing value. |
| Review recommended | Show the relevant recommendation, verified current setting, and business impact. Customer choices remain explicit. |
| Review on demand / already optimal | Summarize settings that need no action. Inspect individual settings when the customer requests them or a symptom makes them relevant. |
| Ignored by this guided scope | Exclude from the proposed execution delta; explain the exclusion. This classification does not mean Oracle has removed the option. |

### Questions and proposed decisions

The following starting points are this skill's implementation recommendations,
not unconditional Oracle defaults. Validate the actual value representation
before mapping a business answer to a provider request.

| Customer decision | Exact profile option code | Guideline |
| --- | --- | --- |
| BQ-01: Who needs calendar views: learners, administrators, both, or neither? | `ORA_WLF_ENABLE_SELF_SERVICE_LEARNING_CALENDAR`; `ORA_WLF_ENABLE_ADMIN_LEARNING_CATALOG_CALENDAR` | Propose Y for each selected audience, N for an explicit exclusion; defer an unresolved choice. |
| BQ-02: Will you use Teams, Zoom, Adobe Connect, or no virtual provider? | `ORA_WLF_ENABLE_ADVANCED_MEETING_OPTIONS` | Review advanced meeting features with the selected provider's current guidance. Recommend enablement only for an applicable supported feature; retain unrelated current settings. Provider integration is separate. |
| BQ-03: Will Outlook calendar synchronization be used, and what should the default language be? | `FND_LANGUAGE` | If applicable and blank, require a supported Site-level language chosen by the customer. Preserve a valid populated setting. This is application-wide, so assess other consumers before changing it. |
| BQ-04: Should learners receive observer-checklist completion notices? | `ORA_WLF_OBS_CHCKLST_LRNR_COMPL_NOTIFY` | Recommend Y; respect an explicit No. Defer when undecided. |
| BQ-05: Should learner and instructor invitations be customized? | `ORA_WLF_CUSTOMIZE_CALENDAR_TEMPLATES` | Recommend Y when customization is wanted; propose N only for an explicit decision. Configure the templates separately. Do not derive this decision solely from whether Outlook is used. |
| BQ-06: Which attendance confirmation experience is required? | `ORA_WLF_MARK_ATTENDANCE_REDWOOD_PAGES_ENABLED` | Inspect the supported choices first; explain them and validate the selected value. Do not assume a Boolean value, send Y, or infer an administrator/learner role mapping from a display label. |
| BQ-07: How early should the Join action become available for virtual sessions? | `ORA_WLF_LEARN_ILT_ALLOW_JOIN_CONFERENCE_MINUTES_PRIOR` | Offer 15 minutes as a discussion example, not an Oracle default. Require a non-negative number and validate the supported representation and range with current metadata. If unset, Join always appears; blank is not equivalent to zero. |
| BQ-08: Will Grow recommendations be used with Learning? | `ORA_WLF_ENABLE_GROW_RECOMMENDATIONS` | Propose Y or N from that decision; keep it separate from Redwood enablement. |
| BQ-09: Will analysis reports select learners for assignments? | `WLF_RBA_BI_FOLDER` | If needed and blank, agree a governed custom BI folder. Validate the existing path rather than replacing it with an example. |

The BQ IDs identify this task's questions, not a mandatory interview order. A skipped,
blank or "don't know" optional answer is Deferred, not No, zero or approval of
the recommendation. An explicit value of zero remains an actual value. If the
business condition makes a prerequisite required, ask for the missing value
and explain the affected feature; do not silently defer the dependency away.

For `FND_LANGUAGE`, the current
[scheduled-process guidance](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/scheduled-background-processes-for-oracle-learning.html)
also requires a Site-level value before Sync Instructor-Led Training for
Learning runs. Check that dependency when the process is in scope even if
Outlook is not used; otherwise omit the irrelevant language question.

The current [Microsoft integration guidance](https://docs.oracle.com/en/cloud/saas/talent-management/favcl/integrate-microsoft-outlook-calendar-and-teams-with-oracle-learning.html)
supports calendar-template customization for both Outlook events and ICS
files. No Outlook does not mean no template customization. For attendance, the
[historical 24D attendance feature reference](https://docs.oracle.com/en/cloud/saas/readiness/hcm/24d/lear-24d/24D-learning-wn-f34744.htm)
describes enrollment-details and attendance-form choices; use the current
tenant definition to verify their availability and exact stored values.

### Redwood recommendation

Discuss these seven documented management options as one experience decision.
Grouping them is this skill's implementation recommendation; it is not an
Oracle requirement to change all seven. Recommend Y for the selected experience
where supported and editable:

| Experience | Exact profile option code |
| --- | --- |
| Single catalog listing | `ORA_WLF_SINGLE_CATALOG_LISTING_REDWOOD` |
| Assignment management | `ORA_WLF_ASSIGNMENTS_REDWOOD_ENABLED` |
| Courses | `ORA_WLF_ENABLE_REDWOOD_COURSES` |
| Learning paths | `ORA_WLF_ENABLE_REDWOOD_LEARNING_PATHS` |
| Self-paced learning management | `ORA_WLF_ENABLE_DL_API` |
| Learning resources | `ORA_WLF_LEARN_ADMIN_RESOURCES_VBCS_ENABLED` |
| Categories and topics | `ORA_WLF_CATG_TOP_REDWOOD_ENABLED` |

If all seven are already enabled, give one summary. Otherwise present only
affected rows and any valid explicit exceptions. Explain the experience
affected by an exception without silently replacing it. Some delivered flags
can become noneditable; this is not a reason to recreate or force them.

If a customer separately supplies `ORA_WLF_COMMUNITIES_REDWOOD_ENABLED`,
verify it before recommending any value: the current public profile reference
does not list that code. Require current public documentation and provider
confirmation before including it in a change; do not add it to the grouping
or present it as a documented prerequisite.

### On-demand settings and operational cautions

Use the current [profile reference](https://docs.oracle.com/en/cloud/saas/talent-management/famlc/profile-options-for-oracle-learning.html)
when search, retakes, incident reporting, sync scheduling, analysis
timeouts, or content troubleshooting are explicitly in scope. Preserve
unrelated settings rather than presenting every Learning flag for review.
The [on-demand code map](#on-demand-profile-options)
distinguishes business-policy choices from Support-directed tuning.

- For `WLF_RBA_BI_FOLDER`, validate BI Consumer Role Open permission and the
  analysis Worker/Person ID requirements. Changing a populated folder path
  can break existing reports; require an impact review.
- Keep `ORA_WLF_ROLLUP_ON_COMPLETION` enabled; investigate content status
  reporting when completion fails.
- Player, HACP/CORS, JWPlayer, and SCORM commit tuning require Oracle Support
  direction. Do not use them as routine implementation optimization.
- The external AICC/HACP player option excludes LinkedIn Learning imports
  through external-provider support.
- `ORA_WLF_UPLOAD_PLAYER_LOGS` is learner-scoped troubleshooting. Confirm the
  diagnostic scope and when to restore the prior setting; avoid broad logging.
  Y logs all launched SCORM/HACP content, N (default) disables logging, and a
  content number targets one item. Retrieve diagnostics through the BI report.
- This guided review excludes `ORA_WLF_AUTO_LAUNCH_PDF_ACTIVITY` and
  `ORA_WLF_AUTO_LAUNCH_WEBLINK_ACTIVITY` from this guided setup. Current Oracle
  documentation still describes them for offering activities, not self-paced
  learning content; label them excluded from scope, not obsolete. A specific
  request needs a separate validated review.

## Profile attachment interpretation

Identify the supplied workbook's columns from its headers and the customer's
instructions. Map the option code, any sample/current value, recommendation
and intended value separately. Preserve file, sheet, row and field coordinates
for that actual input; no particular workbook or column position is required.

A prefilled `Current tenant setting` cell or "already optimal" label is not
verified tenant evidence. A recommendation is not a customer decision. A status
such as "reviewed" is not an intended value. For example, if an input explicitly
labels H as a sample, I as a recommendation and J as the decision, a blank J
does not inherit H or I. Another source may use `Profile Value` instead.

Use the review categories and code maps in this task, not source-summary totals.
Resolve display names from the provider, keeping exact codes visible. Reject
placeholders such as `REDWOOD COMMUNITY PLACEHOLDER`; they are not profile codes.
Group the Redwood recommendation and ask only applicable unanswered questions.

A blank value means no supplied decision, not a clear/reset instruction.
Zero, N and an explicit clear request are distinct. Clearing requires a
supported operation and explicit approval. Preserve valid out-of-guided-scope
codes for a scope decision, rather than labelling them obsolete or submitting
them silently.

Record raw identifiers before trimming surrounding whitespace, such as
`FND_LANGUAGE `. Do not silently normalize proposed values or BI paths. Confirm
the actual governed path if punctuation or whitespace is ambiguous. Unknown
codes and conflicts require correction, not fuzzy matching or a new definition.

### On-demand profile options

Read current product guidance and provider metadata only for the selected
topic. Keep unaffected values. An on-demand bucket does not mean every
option requires Oracle Support, and a documented default is not a readback.

| Review trigger | Exact code(s) | Decision rule |
| --- | --- | --- |
| Search results too broad or narrow | `ORA_WLF_SS_CATALOG_SEARCH_MODE` | Aggressive matches any term; Neutral requires all terms, in any order; Relaxed matches terms as entered or exactly. Verify stored choices; the workbook's sample N is not a Boolean contract. |
| Retraining or repeat access policy | `ORA_WLF_ALLOW_RETAKE_REDWOOD_PAGES_ENABLED` | Applies to completed self-paced offerings; confirm the repeat-training policy before proposing a change. |
| Incident reporting policy | `ORA_WLF_DISABLE_INCIDENT_REPORTING` | Explain the inverse meaning of the flag and confirm the support process. |
| Support-directed content-player change | `ORA_WLF_ELEARNING_AICC_ENABLE_EXTERNAL_PLAYER`, `ORA_WLF_ELEARNING_PLAYER_VERSION`, `ORA_WLF_HACP_ENABLE_429`, `ORA_WLF_HACP_SET_CORS_HEADER`, `ORA_WLF_JWPLAYER_VERSION` | Require a specific Support direction and target-valid values; never use the workbook's sample Y for a version field. |
| Targeted playback diagnosis | `ORA_WLF_UPLOAD_PLAYER_LOGS` | Confirm user/content scope, duration and restoration. Do not enable broad logging as a setup default. |
| Support-directed SCORM tuning | `WLF_SCORM_AUTO_COMMIT`, `WLF_SCORM_COMMIT_INTERVAL_CNT`, `WLF_SCORM_COMMIT_INTERVAL_SEC` | Review documented Y/50/60 defaults, current settings and the Support instruction; no blanket reset. |
| Analysis timeouts | `ORA_WLF_ANALYSIS_FETCH_TIMEOUT_MINS` | Investigate the symptom and workload before changing the documented 16-minute starting point. |
| Instructor-led synchronization schedule | `ORA_WLF_DISABLE_AUTO_SYNC_ILT` | Explain that disabling automatic submission requires an agreed scheduled-process plan. A sample value does not authorize a profile change or job submission. |

This task's `ORA_WLF_ROLLUP_ON_COMPLETION` caution comes from product
documentation, not an extra workbook review row. Communities is a separate
release-dependent verification item; do not substitute it silently for a placeholder.

## Source conflicts that affect decisions

| Evidence | Maintained handling |
| --- | --- |
| A sample supplies Y, Both or Administrator for attendance without value metadata. | No literal mapping until the current definition confirms supported values and behavior. An undecided answer is Deferred. |
| A source includes a community placeholder or an undocumented additional option. | Keep the seven-option grouping stable; verify additional codes independently. |
| A source equates no Outlook with no calendar customization. | Ask about customization independently; public guidance includes ICS. |
| A recommendation conflicts with "not sure" or an unanswered decision. | Retain current and mark Deferred; a recommendation is not consent. |
| A different virtual provider is selected. | Do not clear a configured advanced-meeting value implicitly. Validate an explicit requested disable and its impact. |
| A narrative change count disagrees with its rows. | Compute deltas from validated current/proposed values, including an explicit change from zero. |
| A workbook language is presented as an already satisfied prerequisite. | Validate the actual configured Site value; file input alone is insufficient. |
| Supplied input fails validation while a recommendation remains available. | Preserve the invalid input and correction needed. Do not silently execute the recommendation instead. |
| A source calls every operational setting Support-only. | Apply the per-option rules; ordinary business-policy choices remain separate. |
| Names, applicability or baseline values are unknown. | Resolve them before preparing a live delta; report unverified, excluded and invalid rows separately. |

Validate current provider metadata and applicable feature prerequisites before
converting a recommendation into an executable value. Release/build remains
optional context under the Common workflow, not a required user-supplied input.
Unresolved product conflicts affect only their dependent rows.

## Completion evidence

Confirm configured code, level, target and value against the approved proposal,
and validate the intended Learning experience. Preserve current valid exceptions;
a changed value alone does not prove that integrations or dependent templates work.
