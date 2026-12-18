# Certification Results and Issues

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| CRT.MISSING_INPUT | A required business Name, new-record From Date or clear/linkage choice is absent | User supplies only the named business value; checks depending on it are Not assessed |
| CRT.INVALID_INPUT | Supplied type, supported field set, Name/Description length or conflicting row values/field-presence/restrictions/linkage intent is invalid | Identify original rows and each conflicting field or intent. For conflicts ask which business values or intent to retain; never choose first/last or treat consolidation permission as conflict resolution |
| CRT.DUPLICATE_INPUT | Repeated business identities lack explicit identical-row consolidation permission, or final native parent/child keys repeat | Show original rows and exact identity; hold the entire affected package. For identical business inputs request corrected input or explicit consolidation. Conflicts require field-specific clarification. Native source duplicates require a corrected source and fresh validation/approval; never silently rewrite an uploaded or approved archive |
| CRT.INVALID_DATE | Invalid/empty required date or resulting To Date before From Date | User corrects the named date/range; equal dates remain allowed |
| CRT.KEY_UNVERIFIED | Whitespace-only or another unqualified native-key shape prevents safe configuration | Implementation owner qualifies the specific key behavior; preserve the supplied Name and do not label unverified identity behavior as invalid customer input |
| CRT.CHARACTER_UNVERIFIED | Deciding a text boundary requires an unqualified Unicode character-count interpretation | Implementation owner establishes the applicable count behavior; user action none for technical qualification and no automatic normalization |
| CRT.MISSING_CONTEXT | Selected project binding is missing, conflicting or uninitialized, or selected task/environment/language context is missing | Implementation owner restores authoritative context before acquisition; retain business input, do not guess/create a project or request repeated known intent |
| CRT.DESTINATION_UNVERIFIED | Owning-workflow destination validation is missing, unavailable, refused or inconsistent with the bound project/export root | Stop the affected acquisition/preparation/handoff; implementation owner resolves the exact destination/check issue through supported owner workflows. No widening override, fallback writer, fabricated success, extra protected runtime copies or import replay to repair evidence |
| CRT.LOOKUP_UNAVAILABLE | Authorized native acquisition or its artifact cannot be read, or access/service failed | Implementation owner restores the owning export/read route; existence and eligibility remain unknown |
| CRT.LOOKUP_INCOMPLETE | Acquisition is partial, template-only for a baseline, wrong-scope or missing required fields/completion evidence | Implementation owner obtains a complete authorized data result; do not classify it as absence |
| CRT.CONTRACT_MISMATCH | Acquired task/BO/schema differs from the selected native contract | Implementation owner resolves the exact native task/schema; no fallback route is selected |
| CRT.REFERENCE_NOT_FOUND | Complete scoped lookup confirms absence while explicit update-only applies | Explain absence in the verified scope. Resolve the actual business constraint or qualified scope, not a technical format with the user |
| CRT.REFERENCE_AMBIGUOUS | Multiple exact identities or unresolved native-key variants prevent safe reconciliation | Implementation owner resolves the match; request a business discriminator only when genuinely missing |
| CRT.CONSTRAINT_CONFLICT | Explicit create-only conflicts with an existing definition, or row restrictions conflict | User resolves the stated business restriction; retain the affected batch rows |
| CRT.PRESERVATION_UNVERIFIED | A current field or affected language state cannot be verified | Implementation owner completes readback/baseline; retain requested values and mark dependent effects Not assessed |
| CRT.EXECUTION_UNSUPPORTED | Requested fields/language behavior has no supported qualified workflow | Implementation owner explains the exact unsupported scope; no alternative configuration route is inferred |
| CRT.NATIVE_REJECTED | Terminal FSM failure includes task business diagnostics | Retain the actual Oracle diagnostic separately from these FSCR codes; correct only the identified request through the owning workflow |
| CRT.VERIFICATION_UNAVAILABLE | Import may have run but saved parent/language state is not independently verified | Use the owning status/reconciliation workflow; do not repeat the import or claim success/rollback |

## Error Situations

| Situation | What Should Happen |
|---|---|
| Several independent failures | Consolidate established causes into Problem, Affected fields/rows, Owner, Next action and User action. Deduplicate a common technical cause; dependent checks are Not assessed, not additional invalid inputs |
| Native length/required diagnostic | Preserve the actual diagnostic. An overlong Name may produce a Name-required native message; a clearer FSCR preflight length error does not pretend to be Oracle wording |
| Authentication, uncertain submission, polling timeout or partial failure | Delegate to the owning workflow's supported status, diagnostics and recovery steps; preserve its accepted identifiers and the current known business state |
| Saved values differ from the authorized request | Report the exact affected business fields/languages, retain the evidence and stop dependent execution under the owning workflow |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Before import approval | Intended target/task, original row references, resulting parent values, clear intent, affected language effects and explicit user restrictions; owning Data Loader workflow controls the immutable archive/preview approval |
| At completion | Actual submitted/not-submitted state, native processing outcome, independent field/language comparisons and any unresolved issue; initiation or task-rule readiness alone is not a completed configuration |
| Return from validation | Task code/name, current/terminal node, completed outcomes, validated facts, consolidated issues, safe next action and resume context |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.HANDOFF | decision | 60 | execution_gate | inspection->CRT.OBSERVED;configuration->CRT.READY;issues->CRT.ISSUES | CRT.DESIGN | stop | Inspect-only returns verified observations without preparing an import. Configuration returns task-validated resulting values, native member/field contract and preservation expectations to the invoking workflow. If final immutable source/preflight is present, confirm it represents those values before Task Hook preview. This gate does not require or fabricate a later import approval and never submits a load |
| CRT.OBSERVED | terminal | 70 | terminal | none | CRT.HANDOFF | stop | Return OBSERVED with complete verified task observations; no configuration submitted |
| CRT.READY | terminal | 80 | terminal | none | CRT.HANDOFF | stop | Return READY_FOR_DATA_LOADER with validated values and native artifact contract; no configuration success or import approval is asserted |
| CRT.ISSUES | terminal | 90 | terminal | none | none | stop | Return consolidated task issues with the failing rule, original fields/rows, owner, next action and dependent Not assessed checks; no configuration submitted |
