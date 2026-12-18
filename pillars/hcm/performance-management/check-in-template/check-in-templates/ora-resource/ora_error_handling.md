# Check-In Templates Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Applicable feature-profile evidence is missing, disabled, incompatible, ambiguous, unreadable or configured-only | Report the exact pending option and feature through the PM Manage Administrator Profile Values task. Keep read failure distinct from N. Do not enable automatically or change the template type/manager population to evade the check. |
| A profile configured-value update succeeds but effective-session readback is not current | Report configured success and effective readiness pending; follow the core provider's re-login instruction and obtain fresh effective evidence before resuming. Do not repeat the write. |
| An eligibility reference is missing or ambiguous | Retain the restricted population and affected association. Reference mode does not authorize creation. For explicit create intent, hand off to Eligibility Profiles under SKILL.md; the owner must resolve its own uniqueness/readiness checks before a mutation. |
| Requested eligibility creation lacks the end-user workbook or provider runtime/route readiness | Return the provider's exact intake or execution blocker. Do not use bundled sample data, invent criteria, edit the provider, or fall back to browser/REST/another loader. |
| Prerequisite creation succeeds but template creation fails | Preserve the verified questionnaire/profile result and report partial completion. Resume from current reference evidence; never automatically recreate or delete the prerequisite. |
| An FSM CSV member uses blanket quoting | Stop before approval or import; remove quotes from headers and values that do not require CSV escaping, preserve quotes only for values containing a comma, double quote, carriage return, or line feed, then rebuild and revalidate the ZIP. |
| Required field, cross-field, or parent-child validation fails | Stop before mutation and return the exact invalid field or relationship. |
| A request, approval, or import artifact asks to bypass a dependent-field rule | Normalize the documented reset if possible, then re-evaluate every applicable dependent-field invariant. Stop before preview, approval, import, or mutation if the payload remains inconsistent; do not waive the rule. |
| A lookup yields no exact match or an ambiguous match | Stop before mutation and request a valid unique reference value. |
| A lifecycle or uniqueness rule fails | Stop before mutation; do not retry a write with the same state. |
| Authorization is missing for create, update, or delete | Stop before mutation and request appropriate manage permission. |
| A destructive delete is requested for an in-use template | Stop and retain the template. |
| A CSV import is requested for this CSV-enabled task | Use the validated task export/template as the source. Use check_in_import.py --interactive-session for captured-byte semantic validation and core-owned preview, approval and submission; do not require a separately invented creation schema. |
| A non-CSV live operation is requested, or no export/template source is available | Stop; the supplied documentation provides no execution contract for that operation or source. |
| A global requirement from the prompt, conversation, or document is omitted from one applicable template | Return the exact template, agent-owned source reference, and field mismatch. Restore the scoped intent and rerun semantic validation before preview; do not describe the omission as a safe N default. |
| Effective calendar profile matches neither Microsoft 365 Calendar nor Microsoft Office Calendar | Hold calendar-enabled import, preserve the intended CalendarInviteFlag Y blueprint, and offer the supported exact profile update through hcm.performance-management.performance-management-common.manage-administrator-profile-values. Require its approval, verification, and fresh effective readback before resuming. |
| Office365 agent or external integration steps are unfinished | Record the manual AI Agent Studio/integration-owner handoff and each missing step. Distinguish a verified template import from functional automatic-sync readiness; unfinished external work blocks the latter. |
| An existing questionnaire selected by name/ID is missing, ambiguous, or lacks complete current readback | Lookup first through the declared questionnaire provider; retain the selected role and safe defaults, report the missing result, or disambiguate candidates. Do not ask the user to retype existing questions or create from a name alone. Request new content only if creation is actually wanted after lookup fails. QUESTIONNAIRE_NOT_RESOLVED is a planning warning and an import/functional error until one exact active target candidate and complete content are verified and frozen. |
| Supplied questionnaire content has no exact active match | Keep the stated questions/options and selected roles in the blueprint. Prepare the existing HCM Tool Questionnaire workflow's HDL DAT and immutable core.data-loader handoff; associate only after approved creation and exact active content/role readback. |
| Completion-action and hide-until-done flags are confused | Correct the exact ShowMarkAsDoneForWkrQstnrFlag/ShowMarkAsDoneForMgrQstnrFlag mapping. Re-evaluate visibility, privacy, disabled-role, and scoring rules independently; a Hide...Until...MarksAsDone value does not prove that the action is enabled. |
| The same Skill section subscriber intersection cannot be verified | Hold skills-enabled import and hand off the supported prerequisite proposal to Profile Types and Content Sections. Different sections or global subscriber catalog entries do not satisfy the condition. |
| Semantic context, native CSV mapping, archive hash, or current evidence is invalid | Block preview and return the validator's exact field/dependency findings. Refresh the owning evidence or rebuild the archive and bind the new digest; never substitute a shadow JSON template row for the actual archived row. |
| The task is missing, disabled, or ambiguous in the active central catalog | Record a catalog blocker and retain offline planning using the nested manifest and direct resources. Stop the affected external route and use the catalog-owner correction process; do not fabricate a catalog record, task context, endpoint, or loader shortcut. |
| A captured execution plan or preview changes, or its session expires or is lost | Stop submission. Correct inputs and start a fresh Check-In interactive session with fresh approval. Do not replay a file receipt, substitute caller-reported success, or skip to the generic loader. Disk edits alone do not modify the captured load; cancel and restart to apply requested changes. |
| An import succeeds but readback differs from reviewed business intent | Report the import status and the unresolved field mismatches separately. Prepare a scoped corrective update through the routed preview/approval workflow; do not claim business completion or replay a write automatically. |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| Input validation | Payload violates a documented field or dependent-field constraint. | Correct the affected field relationship. |
| Lookup | A required reference lookup is missing, invalid, or ambiguous. | Supply a valid unique reference. |
| Design enforcement | Lifecycle, uniqueness, or authorization gate blocks the action. | Resolve the blocker before preview or mutation. |
| Catalog mismatch | The selected task does not resolve uniquely with required capability in the active catalog. | Retain the offline blueprint, report the missing route, and request correction through its owner before an affected external operation. |
| Contract gap | A non-CSV live operation is requested, or CSV creation lacks a comparable export/template. | Obtain the supported export/template or an authorized source-backed execution contract. |


## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| A request needs an unsupported lookup contract | Do not invent an endpoint, query, payload, or fallback write. |
| No CSV export/template source for a CSV-enabled task | Do not invent headers, identifiers, defaults, parent-child rows, endpoints, or retries. Export a comparable record or obtain a task template. |


## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CHECKIN.SUCCESS | terminal | 70 | terminal | none | CHECKIN.VALIDATE_SEMANTIC_CONFIGURATION | stop | Design and offline semantic enforcement return compliant for the requested stage |
| CHECKIN.HANDLE_INPUT_ERROR | terminal | 80 | terminal | none | none | stop | Input validation or defaulting returns invalid |
| CHECKIN.HANDLE_DEPENDENCY_ERROR | terminal | 90 | terminal | none | none | stop | Dependency readiness returns missing |
| CHECKIN.HANDLE_LOOKUP_ERROR | terminal | 100 | terminal | none | none | stop | Reference lookup returns unresolved |
| CHECKIN.HANDLE_DESIGN_ERROR | terminal | 110 | terminal | none | none | stop | Dependent-field or design enforcement returns blocked |
