# Live preview, approval and Plan Copy import

Read `core/data-loader/SKILL.md` and its session protocol first. Their live
approval and memory-only requirements are authoritative. The OM route uses
`scripts/plan_copy_session.py`, launched by the skill-owned entry point. It calls
the unchanged parent native importer after live session approval, without invoking the
retired parent file-preview CLI or the Benefits-only wrapper.

The adapter is isolated to this skill. It supplies a `LoadSession` subclass to
Core's existing `load_session.run_session` factory argument without modifying
Core files. Core retains source capture, rule/preview handling, locking, expiry,
cancellation and the JSON-lines runner. The OM subclass owns native approval
dispatch: it verifies the exact pending preview ID and unchanged execution and
preview digests, calls the existing Task Hook approval/verification APIs, consumes
approval once and invokes the parent importer. Direct submission is rejected.

`execution_record` binds the captured profiles, resolved XML, excluded tabs,
target, effective date, metadata and API contract. The local runner returns native
recovery context after a failure, even after Core releases captured payloads.
This is an OM-only implementation, not a new contract or behavior for other
Data Loader skills. Keep the local approval handler covered by lifecycle tests
when upgrading its Core dependencies.

From the repository root, start one retained process:

```bash
python3 -B pillars/hcm/recruiting/recruiting-configuration/opportunity-marketplace-eligibility-profiles/scripts/plan_copy_session.py \
  --interactive-session "<user-workbook.xlsx>" \
  --task-context "<project>/artifacts/shared/runbook/current/task-context.json" \
  --task-name "Opportunity Marketplace Eligibility Profiles" --sequence <task-sequence> \
  --effective-date <YYYY-MM-DD>
```

Add `--exclude-supporting-tabs` only when the user explicitly excludes populated
supporting tabs. Keep that consent in the host conversation. Use the
`--include-supporting-tab "Derived Factors - Age"` option when the user selects
only that supporting tab; repeat the option for other explicitly selected tabs.
Do not combine it with `--exclude-supporting-tabs`. Unselected tabs are excluded
from conversion and listed in the approval-bound preview. Missing selected tabs
and excluded criterion dependencies block validation. Use the selected
OAuth configuration and an active OM Run Book task. Other route/mapping flags
are rejected. An omitted effective date means today's local date.

1. The adapter validates the captured workbook, resolves references on the
   selected target, captures the parent's contracts and XML, and checks all
   visible pages of eligibilityProfilesLOV across usages and types for names.
   Trimmed, case-insensitive collisions and malformed/failed pages block.
2. At `awaiting_task_rules`, read each returned rule source in order. Evaluate
   the captured records/XML and the numbered parent design review. Record
   missing business/owner/consumer/person-test evidence as findings, never as
   verified outcomes. Send all ordered `rules` results; no automatic pass values.
3. Explain the design findings, then send `preview`. Display the OM adapter's returned
   Markdown unchanged: Business Object Validation, captured profile fields,
   effective date, criteria, supporting-object data and excluded supporting tabs, followed by one
   confirmation question. Wait for a later contextual affirmative. Do not request a saved-artifact approval or repeat confirmation.
4. Send `approve` with the pending preview ID to the same live process. Core
   retains the session; the OM handler checks execution/preview integrity and consumes approval once. The adapter
   repeats the all-usage name lookup immediately before import, packages the
   captured XML in memory, and calls the parent's native `execute_import`.
5. The parent owns metadata POST, enclosure PUT, generateMappings, ESS polling,
   mappings and final application/consolidated-log verification. This specialized
   route verifies the complete Plan Copy import, rather than ordinary Data Loader
   initiation. It never calls submitImport or retries a write. Cancellation/EOF
   blocks subsequent requests. Success requires every parent final check.
6. On failure or timeout, retain native recovery context returned with the session
   event. Never create another import automatically. Monitoring is a separately
   requested read-only operation using the parent's resume path and known IDs.

Source bytes, XML, ZIP, hashes, preview and approval remain in memory. Do not
write intermediate files or diagnostic artifacts. Cancellation, process loss and
expiry require a fresh validation session and fresh approval. Automated person
evaluation remains unsupported for OM.
