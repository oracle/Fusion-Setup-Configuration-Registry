# Event attendance outcome dropdowns

Use `event_attendance_choices.discover(reads)` for the dialogue fields
`learnerNotAttendStatus` (Didn't Join) and `learnerNoMinimumAttendanceStatus`
(Didn't Meet Minimum Attendance). It checks fresh activity Describe bindings and
returns each field's current choices and requiredness. Omission remains explicit;
discovery never selects a value or authorizes a load.

The UI uses **HCM learningLookupsLOV**, finder
`findByLookupTypeAndContext;lookupType=ORA_WLF_LI_ASSIGN_TASK_STATUS,context=(learningItemCategory=='ORA_EVENT')`,
with `fields=lookupCode,meaning` and `onlyData=true` for both fields. The full Apps
Common lookup is not the dropdown. `event_live_values.policy_choices` now routes
this status type through the Event context, so workbook dropdowns, returned-input
mapping and activity preflight all use the same restricted choices. Enabled and
effective-date evidence still comes from the existing Apps Common owner; its
broader values can never add a choice excluded by the Event context.

Missing/changed metadata, inaccessible endpoints, incomplete paging, duplicate
codes or labels, and zero enabled choices block discovery. There is no fallback
to the broad status list or historical/cached labels. No new write route exists.

## Source and target evidence

Inspected via Claw dev-codespace's VBS browser guidance, HCM CodeSearch project
Main-HCM-Learning, repository `learning-administration-ui`, branch `main`:

- EditLearningEvent/data-description.json, lines 608–656 (maintainer source evidence retained outside distribution),
  file revision `22c257ac05b7cc49a3819f5e8fb2ed58bd30ed7f`.
- Index reported November 6, 2026, 14:07:22 UTC. Source inspected November 7 IST.
  File revision/index freshness does not prove deployment correspondence.
- Fresh read-only previously observed target Describe confirmed the endpoint, GET, finder arguments
  and field bindings. The actual Event-context request returned **Not Passed**
  (`ORA_ASSN_TASK_INCOMPLETE`), **Didn't Attend** (`ORA_ASSN_TASK_NO_SHOW`), and
  **Incomplete** (`ORA_ASSIGN_TASK_INCOMPLETE`) for both dropdowns. These are
  observed values, not a seeded allowlist. The earlier seven-value common lookup
  listing was too broad for these fields.

Target evidence is retained in project `learning-catalog-events-baseline-previously observed target`,
`manage-events/create-20261107/attendance-lookup-metadata.json` and
`attendance-dropdown-choices.json`. This verifies read-only discovery, not policy
processing, automatic Teams attendance, or actual learner outcomes.
