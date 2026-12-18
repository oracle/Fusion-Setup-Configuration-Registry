# Live preview, approval and Plan Copy import

Read `core/data-loader/SKILL.md` and its session protocol first. Their live
approval and memory-only requirements are authoritative. The Communicate route uses
`scripts/plan_copy_session.py`, launched by the skill-owned entry point. It calls
the unchanged parent native importer after live session approval, without invoking the
retired parent file-preview CLI or the Benefits-only wrapper.

For plain-language sources, begin with [Prompt intake](prompt-profile-workflow.md)
and send its first JSON intake line before normal rules/preview/approval commands.

The adapter is isolated to this skill. It supplies a `LoadSession` subclass to
Core's existing `load_session.run_session` factory argument without modifying
Core files. Core retains source capture, rule/preview handling, locking, expiry,
cancellation and the JSON-lines runner. The Communicate subclass owns native approval
dispatch: it verifies the exact pending preview ID and unchanged execution and
preview digests, calls the existing Task Hook approval/verification APIs, consumes
approval once and invokes the parent importer. Direct submission is rejected.

`execution_record` binds the captured profiles, resolved XML, excluded tabs,
target, effective date, metadata and API contract. The local runner returns native
recovery context after a failure, even after Core releases captured payloads.
This is a Communicate-only implementation, not a new contract or behavior for other
Data Loader skills. Keep the local approval handler covered by lifecycle tests
when upgrading its Core dependencies.

From the repository root, start one retained process:

```bash
python3 -B pillars/hcm/hcm-communicate/employee-communications/manage-predefined-audience-criteria/scripts/plan_copy_session.py \
  --interactive-session "<user-workbook.xlsx>" \
  --task-context "<project>/artifacts/shared/runbook/current/task-context.json" \
  --task-name "Manage Predefined Audience Criteria" --sequence <task-sequence> \
  --effective-date <YYYY-MM-DD>
```

Add `--exclude-supporting-tabs` only when the user explicitly excludes populated
supporting tabs. Keep that consent in the host conversation. Use the
`--include-supporting-tab "Derived Factors - Age"` option when the user selects
only that supporting tab; repeat the option for other explicitly selected tabs.
Do not combine it with `--exclude-supporting-tabs`. Unselected tabs are excluded
from conversion and listed in the approval-bound preview. Missing selected tabs
and excluded criterion dependencies block validation. Use the selected
OAuth configuration and an active Communicate Run Book task. Other route/mapping flags
are rejected. An omitted effective date means today's local date.

For the user-selected affected-data workaround, use `--exclude-affected-tab`
and `--exclusion-reason` instead of the supporting scope flags above. Follow
[Affected-data exclusion](markdown-profile-workflow.md#affected-data-exclusion)
before starting that fresh session. Selection consent changes validation scope;
the final preview's later affirmative separately authorizes the import. Retain
the exact preview ID and process as usual. No intermediate workbook is written.

1. The adapter validates the captured workbook, resolves references on the
   selected target, captures the parent's contracts and XML, and checks all
   visible pages of eligibilityProfilesLOV across usages and types for names.
   Trimmed, case-insensitive collisions and malformed/failed pages block.
2. At `awaiting_task_rules`, read each returned rule source in order. Evaluate
   the captured records/XML and the numbered parent design review. Record
   missing business/owner/consumer/person-test evidence as findings, never as
   verified outcomes. Send all ordered `rules` results; no automatic pass values.
3. Explain the design findings, then send `preview`. Display the Communicate adapter's returned
   Markdown unchanged: Business Object Validation, captured profile fields,
   effective date, criteria, supporting-object data and excluded supporting tabs, followed by one
   confirmation question. Wait for a later contextual affirmative. Do not request a saved-artifact approval or repeat confirmation.
4. Send `approve` with the pending preview ID to the same live process. Core
   retains the session; the Communicate handler checks execution/preview integrity and consumes approval once. The adapter
   repeats the all-usage name lookup immediately before import, packages the
   captured XML in memory, and calls the parent's native `execute_import`.
5. The parent owns metadata POST, enclosure PUT, generateMappings, ESS polling,
   mappings and final application/consolidated-log verification. This specialized
   route verifies the complete Plan Copy import, rather than ordinary Data Loader
   initiation. It never calls submitImport or retries a write. Cancellation/EOF
   blocks subsequent requests. Success requires every parent final check.
6. On failure or timeout, retain native recovery context returned with the session
   event. Never create another import automatically. Monitoring is a separately
   requested read-only operation using the monitoring command below and retained IDs.

Source bytes, XML, ZIP, hashes, preview and approval remain in memory. Do not
write intermediate files or diagnostic artifacts. Cancellation, process loss and
expiry require a fresh validation session and fresh approval. Automated person
evaluation remains unsupported for Communicate.

## Read-only monitoring

When explicitly requested, use the skill-owned command below. It calls the
parent's monitoring function directly, bypassing the parent's ZIP-dependent CLI.
No workbook, package, source reconstruction or new approval is required.

```bash
python3 -B pillars/hcm/hcm-communicate/employee-communications/manage-predefined-audience-criteria/scripts/monitor_import.py \
  --task-context "<project>/artifacts/shared/runbook/current/task-context.json" \
  --sequence <task-sequence> \
  --pl-copy-id <retained-plCopyId> \
  --mapping-request-id <retained-mappingRequestId> \
  --import-name "<retained-planCopyName>" \
  --wait-seconds 300 --poll-interval 10 --no-open-browser
```

Use the original target OAuth configuration and project Run Book. Never combine
IDs from different imports or targets. The command verifies task/environment
binding and checks the Plan Copy name before monitoring; its transport rejects
all non-GET calls. OAuth uses the shared service and does not open an external
browser by default. If login is needed, follow the selected authentication
workflow using the in-app browser.

Both IDs and the import name must be known. Failures before mapping submission
may have only a Plan Copy ID: this monitoring route cannot resume those failures.
Report the stage and available identity and stop; do not start another import.
On timeout, report target, IDs, failureClass and stage, and offer the same
read-only command as the next check. Results stay in the host conversation.
