# Revenue method assignment input

## Four ordinary classifications

Apply this sequence to Amount Based, Rate Based, As Incurred and As Billed.
Capture an explicit answer already present in the user's request without asking
again. Ask only for missing input. No optional association is required.

1. Ask: **Do you want no optional assignment, a billing extension, or a Process
   Configurator?** Retain NONE, BILLING_EXTENSION or PROCESS_CONFIGURATOR per
   method. Missing children or an entity default do not answer this question.
2. For NONE, default an omitted calculation level to Associated Project
   (PROJECT_CONTRACT_LINKAGE), with no question or optional assignment added.
   Preserve an explicit compatible value. For BILLING_EXTENSION or
   PROCESS_CONFIGURATOR, ask **What is the calculation level: Associated Project
   or Line Level?** only when missing; map the answer to
   PROJECT_CONTRACT_LINKAGE or LINE. Reject an explicit blank/invalid value.
3. For NONE, add no optional child or reference dependency. For Extension Based,
   show eligible delivered extensions from the bundled lookup and eligible
   custom extensions from current export evidence. Ask which name(s) to assign.
   Keep assignment status separate from the extension definition's status/dates.
4. For Process Configurator, show current active PJB_REVENUE configurator names.
   Let the user select up to ten; require unique configurator identity and unique
   positive processing order. Do not select the first result or require one if
   the user chooses NONE. The maximum counts all assignments, with no inactive
   exception; process-mode assignments themselves must be Active Y.
5. Show eligible transaction/event types from the read-only eventTypesLOV REST
   resource: Revenue Yes, Invoice No and Allow Adjustment No; exclude reserved
   satisfaction types 31/32. Display Migration Flag as context; do not require
   No. There is no separate prepayment input/check for revenue-only event types.
6. Obtain the selected event name. If no eligible names are returned by a complete
   successful read, explain the required attributes and ask the user to provide
   an appropriate event type name. If it does not exist, stop with the exception:
   **Event type '<name>' does not exist. Create a revenue-only event type that
   does not allow adjustments, then provide its exact name here.** Never create
   or silently substitute an event in this method task. A failed/incomplete read
   is a reader issue, not proof of absence.

## Percentage classifications

The chosen Percent Complete or Percent Spent classification requires its matching
predefined revenue extension. Explain it and include it in the proposal. Ask
whether any additional eligible optional billing extension is wanted; NONE means
no additional optional assignment. Process Configurator is unavailable for these
two classifications. Required system composition is distinct from optional choice.
The same optional-choice calculation-level intake applies: NONE defaults an
omitted level to Associated Project; a selected optional extension requires a
user-supplied level. The required percentage child is still retained.

## Existing configurator event changes

Obtain the exact method name, existing configurator assignment identity and new
Transaction Type (event type) name. Read complete current native state and the
new event's eligibility through the declared owners. Preserve the existing
calculation level, extension, configurator, order, status and translations;
do not repeat optional-assignment or calculation-level questions. A request to
replace the configurator/extension or change another field is a different,
unsupported operation. Use event_updates as documented in assignment preparation.

## Local preparation contract

Input uses the non-native business field assignment_choice plus native parent
fields and assignments. The helper strips assignment_choice from the native
parent and returns structured input_requests when information is missing.
Use its --options mode to list eligible choices from already-read references:

```text
python scripts/validate_assignments.py --input <project-reference-input.json> --options --classification AMOUNT_BASED --output <project-choices.json>
```

This command has no network calls and selects nothing. The orchestration reads
references using their declared owners, displays results, asks the user and
resumes preparation with the retained answers. Neither a choice list nor a local
prepared result authorizes an import; normal task validation and Data Loader
approval remain in force.
