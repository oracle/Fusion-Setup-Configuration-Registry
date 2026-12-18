# Instructor VILT and meeting-template chat coordination

Use `scripts/instructor_skill_vilt_journey.py` for chat VILT and meeting-template
coordination without a separate template opt-in question. It is local progress coordination, with no network,
authentication, uploads or approval authority. Workbook intake is normalized by
`instructor_intake.py` into a root `creationRequest` plus separate `viltIntake`
answers. Set is chosen in the skill and bound internally, never entered in Excel.
Current prerequisite, delivery and upload approvals remain mandatory. Existing
standalone VILT commands retain their contracts.

## Retained intake and local commands

Create one new private state file per instructor under an explicit runtime root
outside the repository/project. All input evidence must use the same private
root. Never save real intake, template catalogs, usernames or state in project
records. Every command requires:

```text
python pillars/hcm/learning-management/learning-resources/manage-instructors/scripts/instructor_skill_vilt_journey.py <command>
  --state <private-root/journey.json> --private-runtime-root <private-root>
  --project <project> --environment <environment> --target <exact-HTTPS-origin>
  --principal <verified-login-name>
```

- `initialize --input <intake.json>` retains exactly `personId`,
  `trainingSupplierId` (string or null), `providerType`, `providerAccountId`,
  `providerAccountNumber`, `instructorProviderUserName`, and
  `instructorProviderAccountStatus`. Values come from explicit chat choices and
  the existing person/provider/account resolvers. Initializing does not resolve
  those references or authorize creation. The coordinator assigns a journey ID.
- `next [--page N]` returns `stage`, `status`, `requiredAction`, and `blocker`.
  Present `meetingTemplateSelection` through the chat question UI only when its
  state is `selection_required`. A sole DEFAULT is automatically bound during
  successful validation reconciliation. Report it without asking. Multiple
  templates and a lone non-default require selection, ten per page with stable
  M labels. For a legacy unselected sole DEFAULT, `record_provider_default`
  means record M1 locally through `select`, without a user question.
- `select --version <catalog-version> --label M1` records only an explicit
  user choice from the retained current catalog. It does not save a template.
- `begin --operation root|validation|association_template|template --reference <local-attempt-id>`
  records dispatch intent immediately before an approved operation is handed to
  its existing adapter. Do not use a Core preview ID, session capture, token or
  approval as the reference. A later `next` requires reconciliation; it cannot
  offer automatic replay after interruption.
- `reconcile --operation <operation> --input <evidence.json>` consumes a fresh
  adapter result bound to this journey. Persist no Core session captures or
  approvals. Reconciliation does not execute an operation or grant permission.

## Adapter handoffs and evidence

Wrap fresh results as `{context, binding, result, ...}`. `context` is the exact
journey context; `binding` is its retained identity fingerprint. This envelope
is local provenance, not signed authority. The adapter's current live checks
and approvals remain mandatory at every execution boundary.

| Operation | Existing route and required evidence |
| --- | --- |
| root | First inspect the selected person for an existing instructor using the creation workflow. If absent and no uncertain submission exists, prepare a fresh exact Core root preview. Monitor any accepted load using the separate shared status operation, then use the root `readback` result with matching supplier. Add `personId` and `trainingSupplierId` from that read request to the envelope. A successful existing root is reconciled instead of created again. |
| validation | Use `creation-handoff` to resolve the actual root, then the existing `validate-user --retain-templates` with fresh foundations, a new private run directory and its exact approval. Envelope includes the adapter's `prepare` plan and the private catalog, or `catalog: null`. The coordinator cross-checks plan identity, payload and fingerprint. Never replay provider validation automatically. |
| association_template | Use `start-vilt-template-save-session` with the retained VILT add intent and selected template. One exact batch approval creates the account with its nested template. Reconcile only a full result with `verified`, `preservationVerified`, `associationSaved`, `association` and `template`, plus the matching validation plan. Both stages complete together; a partial or uncertain result cannot advance the journey or replay account creation. |
| association | Reconciliation-only for an already saved matching association, including prior account-only workflows. Retain its verified association/preservation readback and validation plan. Never recreate it to use the combined flow. |
| template | For an already saved association, convert retained VILT intent to update context with its exact ID and call `start-template-save-session`. Its own batch preview creates only the selected template as a nested batch part. Envelope includes matching validation plan, associationId and independent template/preservation readback. |

Retrieve the validation plan from the existing pure `prepare` function; do not
invent one from a template label. Copy the selected proof and verified association
ID into the existing-account template request contract. New accounts retain add
intent and use a nested account/template batch; no loader format is added.
All preparation still uses current target metadata and prerequisite gates.

## Pending and recovery behavior

The normal sequence is root readback, validation preview/approval, provider
acceptance, sole-DEFAULT binding or explicit template selection, then one combined
account/template batch and independent readback. Already saved accounts use only
the template batch part. Report each result; completion does not prove scheduling
readiness or ownership of a provider username by the HCM person.

`meetingTemplateOutcome` distinguishes `available`, `empty`, `mapping_failed`,
and `persistence_failed`. The latter three keep requested template setup pending
and block new association/template loads in this journey, preserving provider
acceptance and earlier successes. No automatic fallback, skip, or revalidation
is permitted. A user-revised scope may use the standalone association workflow.

Expired template evidence preserves root/account success and requests a new exact
validation preview; a newly approved validation clears the previous choice and
applies the same selection policy again. A changed environment, principal, person, account or
username requires a new bound journey with retained business answers and fresh
reconciliation of applicable existing resources. Never copy old approvals.

After uncertain dispatch, use the existing action journal and declared read-only
status/readback routes to reconcile. If no conclusive readback is possible, keep
the journey blocked. Cancellation before dispatch has no operation to record.
Do not delete an uncertain attempt to make the next step executable.

State replacement is atomic, revision checked, and protected by a per-file lock.
A crashed writer's lock requires operator reconciliation before recovery; never
remove it automatically. Different journey files share no mutable state.
Missing or invalid evidence stops the affected stage without changing its file.
Project audit records contain only sanitized counts, stages, fingerprints,
outcomes and safe operation references, plus the prescribed token estimate.
