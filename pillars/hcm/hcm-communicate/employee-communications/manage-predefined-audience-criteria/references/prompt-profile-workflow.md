# Plain-language Communicate profile creation

Use this route when the user supplies a profile name and business criteria in
ordinary language. The agent interprets the request; prompt_intake.py validates
the interpreted fields. It is not an unrestricted natural-language parser.
No workbook upload or temporary source file is required. Do not invoke another
offering's task, change scope, or submit writes directly.

## Interpretation and missing information

- Fix type/usage/assignment to PRTP/ORA_EMP_COMMUNICATION/APS. Do not ask the user
  for these three values. Explicit different values require clarification or
  routing to the correct task, never silent coercion.
- Require a nonblank profile name and at least one clearly stated criterion.
  Ask for missing or ambiguous business facts. Do not rename a duplicate.
- Translate "all Male employees" into Person Type = Employee and Gender = Male,
  both included. "All" does not mean omitting the Employee criterion. Explain
  that these two different criterion types combine with AND.
- Add Employee only when requested. Do not change "workers", "people" or
  "contingent workers" into Employee automatically. The parent Person Type
  resolver supports EMP only; other populations need clarification or a supported
  route before claiming creation readiness.
- Preserve exclusions and same-type OR versus cross-type AND. If the request
  needs cross-type OR, grouped Boolean logic, missing context, unsupported criteria,
  or new supporting objects, clarify or use the workbook workflow. Never drop
  a condition or create a formula to approximate it without user direction.
- Default Status to Active, description to blank, sequence to 10, 20, etc., and
  Exclude to N. Use the current user-local date as the default effective date,
  passing it explicitly. Preserve requested Inactive status, description, date,
  order and exclusions. Show defaults in the final preview; approval is still
  required and person-level eligibility outcomes remain unverified.
- Use maintained parent criterion kinds and natural names. Never invent target
  IDs, pick an ambiguous department or substitute another target reference.
  The existing target resolvers and dependency checks remain authoritative.

## In-memory session

Select the active target-bound project, Run Book, task context and sequence
before starting. Run the same retained native adapter:

```bash
python3 -B pillars/hcm/hcm-communicate/employee-communications/manage-predefined-audience-criteria/scripts/plan_copy_session.py \
  --interactive-session --prompt-intake \
  --task-context "<project>/artifacts/shared/runbook/current/task-context.json" \
  --sequence <task-sequence> --effective-date <user-local-YYYY-MM-DD> \
  --token-cache auto --no-open-browser
```

The host sends exactly one JSON line to this process's stdin before the usual
session commands. For the request "Create an eligible profile with Name test1234,
for all Male employees", the interpreted line is:

```json
{"name":"test1234","criteria":[{"kind":"Person Type","value":"Employee"},{"kind":"Gender","value":"Male"}]}
```

Optional top-level fields: description, status, effective_date, profile_type,
profile_usage and assignment_to_use. The last three accept only their Communicate
labels/codes. Criterion fields: kind, value, sequence (positive integer), exclude
(boolean or Y/N). Unknown fields, target IDs, empty criteria, duplicate criteria,
invalid values and conflicting dates fail before target lookup or preview.
Do not save this JSON to a file or put it in shell command arguments. The adapter
captures it as an in-memory SourceSnapshot named prompt-intake.json; this is a
source label, not a file on disk. It constructs the same profile rows used by
the workbook parser and retains no supporting-object rows.

Then follow [Import workflow](markdown-import-workflow.md): validate live references
and name uniqueness, review the captured records/XML and numbered parent design
practices, send ordered rules, request preview, display its Markdown unchanged,
and wait for a later contextual affirmative. Send approve only to this retained
process with its exact preview ID. Plain-language creation does not waive approval,
declare actual audience outcomes, or authorize campaign association or delivery.
Cancel and restart if the user changes any field. On failure, classify and report
the stage; do not retry a live write automatically. Monitoring is unchanged.
