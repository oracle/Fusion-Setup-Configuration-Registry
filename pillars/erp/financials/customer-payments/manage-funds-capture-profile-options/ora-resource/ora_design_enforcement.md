# Manage Funds Capture Profile Options Design Enforcement

Validate the requested profile operation before handing it to Apps Common Profile Options. Core owns execution and its approval workflow.

## Source Authority

- [Apps Common Profile Options](../../../../../../core/fusion-api/apps-common/profile-options/SKILL.md) and its [reference](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md) define the supported operations and write preconditions.
- The enclosing task manifest fixes IBY_MANAGE_PROFILES:_FUNDS_CAPTURE under Financials / Customer Payments. Resolver mechanics belong to ora_reference_lookups.md.

## Privilege Requirement Source

The configured-value CRUD privilege requirement comes from the supplied internal
**Profiles CRUD REST Service** documentation, as recorded in the existing core
reference. [Purpose and Sources](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#purpose-and-sources)
identifies that document; [Preconditions and Safety](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#preconditions-and-safety)
names `FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV`. This task reuses that documented
requirement as supplied. The documentation identifies the required privilege;
it does not itself establish whether the execution account holds it.

## Writable Scope

Create, update, and delete apply only to configured Site, Product, or User values.
Profile-option codes, definitions, level rows, and level capability flags are
read-only. The configured-value write must meet the [core preconditions](../../../../../../core/fusion-api/apps-common/profile-options/references/profile-options.md#preconditions-and-safety)
using existing level capabilities.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Bind the request | Preserve the exact task, environment, profile code, read scope or write intent, and applicable configured level, identity and value. |
| 2 | Consume provider evidence | Use the applicable core definition, configured state or effective-session observation, selected operation and conditional user identity results. |
| 3 | Check write capability | For a configured-value write, apply core's preconditions to the selected operation and existing capability evidence. |
| 4 | Delegate execution | Return read observations or the prepared request; for execution, Core owns preview, approval, client and mutation. |
| 5 | Verify saved state | After a Core write, read the same configured scope; keep any effective-session evidence separate. |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Every direct request | Error | | Membership of the exact requested profile in Manage Funds Capture Profile Options is unverified or contradicted | Establish task membership from authoritative exact-task UI, setup metadata or approved product evidence; an IBY prefix or sample export is not an exhaustive allowlist | Yes |
| Every configured-value write | Error | read_funds_capture_profile_definition | Requested-level enabled/updatable evidence is missing, ambiguous, incomplete or conflicting after applicable Core metadata discovery | Resolve the evidence through the existing Core workflow before write handoff; a documentation difference alone does not block an otherwise validated request. Do not change capability flags or add a task-local provider | No |
| Product configured-value write | Error | | Product write applicability has not been confirmed for the target release and intended profile despite UI deprecation | Obtain explicit Core/product applicability evidence and qualify this branch separately; retain supported legacy reads | No |
| Sensitive profile value handling | Error | | A password, wallet path, endpoint, token or other sensitive value would be disclosed in a preview, diagnostic or persisted artifact | Use a redacted description and nonsecret change reference while preserving the intended value only in the approved Core execution channel | Yes |
| Every direct request | Error | | Task, environment, exact profile identity or intended operation changes during validation | Revalidate the changed target and applicable evidence | Yes |
| Configured-value request | Error | | Requested level, scope or intended write value changes during validation | Revalidate the configured scope and refresh any affected preview and approval | Yes |
| Definition or level mutation is requested | Error | | The intended effect creates, renames, updates or deletes a profile-option definition or changes level rows or flags | Explain that this task maintains configured values; do not prepare a mutation for the definition or levels | No |
| Value-setting request with no explicit operation restriction | Error | read_funds_capture_scoped_profile_value | The selected create/update operation does not match confirmed scoped-record state, or remains unresolved | Select update for an existing child or create for confirmed absence; preserve the evidence and show the selection in the preview | Yes |
| Every configured-value write | Error | read_funds_capture_profile_definition | The selected operation fails core's level-capability preconditions | Use a permitted level; this task does not change level rows or capability flags to make a value write eligible | Yes |
| Every configured-value write | Error | | The execution account does not meet the documented FND_APP_MANAGE_ALL_PROFILE_VALUES_PRIV prerequisite for the requested configured-value write | Follow the core's documented preconditions and access correction path; the documentation source is identified in Privilege Requirement Source above | No |
| Create, update or User create-or-update | Error | | A profile code, product, user or intended value is inferred from a prefix, exported sample or unrelated scope | Preserve the explicitly supplied identifiers and stored value | Yes |
| User create-or-update handoff | Error | | A create-only or update-only request is silently widened to allow both outcomes | Preserve the explicitly requested operation; select the core create-or-update form only for that stated intent | Yes |
| Before delete handoff | Error | read_funds_capture_scoped_profile_value | Delete intent is inferred from a blank value or effective-session value, or the exact configured record is absent | Require the explicit delete request and exact current child record | Yes |
| Every direct request | Error | | A task-local client, payload builder, retry policy or alternate executor is selected | Delegate to core.fusion-api.apps-common.profile-options unchanged | Yes |
| Post-operation verification | Error | read_funds_capture_scoped_profile_value | HTTP success is treated as proof that the exact configured value was saved or deleted | Read the same configured scope and verify the intended value or record absence | Yes |
| Effective-value verification | Error | read_funds_capture_effective_session_value | A profileValues resource identity or effective session value is treated as the configured child identity or proof of every scoped value | Keep the effective session observation and its resource identity separate | Yes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| read_funds_capture_profile_definition | Before configured-value write handoff | Exact definition and requested-level enabled/updatable flags | ora_reference_lookups.md |
| read_funds_capture_scoped_profile_value | Before operation selection, before delete handoff and after a core configured-value operation | Exact child identity, current value and existence state | ora_reference_lookups.md |
| read_funds_capture_effective_session_value | When effective-session verification is requested | Effective session value and its own resource identity | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| FCP.DESIGN_GATE | decision | 7 | design_enforcement | pass->FCP.HANDOFF_GATE;fail->FCP.ERROR | FCP.DEFAULTS | stop | Before handing the validated profile request to Core; write rules apply only to configured-value changes |
