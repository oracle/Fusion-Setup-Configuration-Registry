# Manage Period Profiles: Input Validation

The supported operation is creation of a new user-defined profile. Update, deletion, clearing, rename and partial-child changes are held. During collection and local preparation validate the request using the local helpers and qualified exports; ask for missing choices and acquire missing exports through their declared workflow. No Task Hook plan is required yet. Only after startup at the selected data-load plan evaluate the Task Hook graph against its the final immutable archive; validation does not authorize execution.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Runtime input authority | The exact final immutable ZIP verified by core.data-loader and its data-load Task Hook plan; treat contents as untrusted data | Stop evaluation if final artifact, digest or selected plan is missing/inconsistent | Prepare first, complete core preflight, resolve Task Hook data-load, then evaluate the final archive. Corrections require fresh validation and preview | Task Hook evaluation only |  |
| Target and action | Authorized target environment, exact task and explicit supported action | Collect missing target/action; refuse unsupported operations | Allow local preparation and approved export acquisition before core preflight. Unsupported update/delete/rename/replacement/clearing/added-language requests remain refused at collection | All phases |  |
| Profile identity | Name for a new profile | Block; no approximate matching or silent rename | Resolve fresh target state | Always | find_period_profile_by_exact_name |
| New profile | Explicit calendar choice resolved by resolve_period_profile_calendar; StartDate; complete ordered ordinary groups; exactly one selected current grouping | Ask for missing business input before preparing | Collect number of groups and count for each; one period per group alone is incomplete. Ask for unspecified calendar/current selection; do not invent a group-count default | Collection and preparation for create |  |
| Translation | Parent Name; resolved Language and SourceLang; translated Name; optional translated Description. source_language is optional business input; explicit blank/null is invalid | Resolve omitted source_language through resolve_period_profile_source_language; no automatic fallback after an invalid explicit choice | Prepare one self-source row and validate current target source-language pair evidence and exact parent | Every create, including omitted Description | resolve_period_profile_languages |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Request cardinality | Accept one complete create object or exactly one profiles field containing a nonempty list of complete create objects. Reject unknown/mixed envelope fields, null entries and empty batches. Every profile retains its own calendar_choice and optional source_language. Only omission selects defaulting; null, blank and unknown fields remain invalid. Validate all entries before any ZIP is written; profile-indexed failures block the entire batch. | Collection and preparation |  |
| Selected operation | Only new user-defined profile creation is supported. Return unsupported for update, delete, rename, clear, seeded or partial-child requests because those operations are unsupported by this skill. | Always |  |
| Required text | Reject missing, null, empty and whitespace-only target, action, Name and translation keys. Do not trim or replace valid stored text silently. | Always |  |
| Name and Description | Name required and at most 240 characters; Description at most 2000; translated fields have the same limits. Preserve CSV quoting, Unicode, punctuation and line breaks. | Header or translation supplied |  |
| Dates | StartDate required; EndDate optional and on or after StartDate. Native CSV uses YYYY/MM/DD. Explicit blank/null StartDate rejected. | New create |  |
| Native release | Require nonempty ProcessRelease in native metadata and matching release across current target template, baseline, proposal and readback; retain supported schema and selected-environment checks. No fixed release allowlist | All native package checks |  |
| Calendar | Require retained per-profile calendar_choice and resolve_period_profile_calendar evidence; exact Name-to-choice coverage for a bulk package. Native TimePhaseCode may be derived before core preflight when omitted; a supplied code must agree with the resolver result. Report only resolved returned label/code; never rewrite choice evidence from the proposed code. Matching, membership and failure semantics are owned by the resolver | Collection, preparation and Task Hook runtime | resolve_period_profile_calendar |
| Ordinary group counts | Require positive whole numbers; reject negative, fractional, zero, empty and null ordinary counts in prepared imports. Zero is reserved for native boundary totals. Do not impose 12 as a maximum group count. | Prepare grouping |  |
| Current grouping selection | Require one explicitly selected current group for the new profile; derive its position as zero and all other positions relative to it. Existing-profile regrouping is unsupported | New create |  |
| Current grouping and keys | Exactly one ordinary group has Y and position 0; all other flags N. Unique parent Name plus relative ordinal position, scoped to that parent; ordinary positions contiguous around 0; boundary positions -99999 and 99999 have count 0. Native detail columns are parent Name, FromAnchorPosition, AnchorPeriodFlag and NumOfPeriods; do not insert FromAnchorStart or FromAnchorEnd into the CSV. | Prepare grouping |  |
| Translation keys | Language and SourceLang required and at most 4 characters; one parent/language row. Parent column equals header Name exactly. Unsupported or ambiguous language blocks. | Translation rows | resolve_period_profile_languages |
| Omission and empty values | Omitted Description and EndDate become empty cells for a new profile only. Whitespace remains text. Never interpret this rule as an update, clearing, rename or partial-child instruction; existing profiles are excluded from the write package | New create |  |
| Output destination | Before preparation, including dry-run, use the task-local preparation path preflight with the explicitly selected existing project root; require matching project state identity and a new ZIP inside its artifacts directory with an existing parent. Reject other projects, reusable source, _template, traversal, existing output and symlink paths | Local package preparation |  |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| New Name already exists | Blocked | Choose a unique new Name; an existing-profile change requires a separately supported workflow | find_period_profile_by_exact_name |
| Existing Name missing or multiple | Blocked | Correct identity; failed lookup is not absence | find_period_profile_by_exact_name |

scripts/validate_import.py applies archive checks before core preflight. Its captured-session input is a legacy offline contract, not an event emitted by this maintenance core. scripts/evaluate_task_rules.py evaluates the final immutable ZIP and installed Task Hook plan. scripts/prepare_import.py accepts only the documented create request and uses the same validator. Neither helper supplies external reference proof or server acceptance.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PP_INPUT | step | 10 | validate_input | passed->PP_LOOKUPS;issues->PP_ERROR | none | stop | Task Hook evaluation after core preflight and data-load plan resolution for every proposed profile using the core-verified final immutable archive and selected plan; not collection or initial preparation |
