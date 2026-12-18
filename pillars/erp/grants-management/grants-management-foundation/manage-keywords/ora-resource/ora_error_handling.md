# Keyword Outcomes and Recovery

## Error Situations

| Situation | What Should Happen |
|---|---|
| Missing required business input | KWD.MISSING_INPUT naming Name, a new-record From Date after confirmed absence, or genuinely missing/ambiguous business information; never ask for an operation selector |
| Missing/conflicting FSCR binding | KWD.MISSING_CONTEXT; implementation owner resolves authoritative task/mode context without asking the user to repeat intent, guessing a mode or fabricating context |
| Missing/conflicting/uninitialized bound project | KWD.MISSING_CONTEXT; stop affected acquisition/preparation/handoff and return to the invoking workflow. Do not ask again for already-bound context, guess/create a project or substitute a fallback destination |
| Unsafe or unapproved destination | KWD.UNSAFE_PATH; input_validation before acquisition/writing/handoff. Reject outside-project/export-root paths, traversal escapes, escaping symbolic links and unapproved overwrite/version conflicts. Retain the requested scope and obtain a valid owner destination check; no output override or alternative writer bypass. An actual write failure remains artifact_persistence |
| Invalid type, length, calendar value or unexpected field | KWD.INVALID_INPUT; report exact row/field/correction without truncation, normalization or invented dates |
| Name contains only whitespace | KWD.NAME_WHITESPACE; request a nonblank Name; nonblank leading/trailing-space Names are valid and retain every supplied character |
| Repeated exact requested Names or conflicting operations on the same exact Name | KWD.NAME_COLLISION; retain every affected Name and hold preparation; case-distinct Names are valid and must not trigger this code; surrounding-space variants are valid too; no first-match or normalized-name Update |
| Existing exact match in ordinary configuration | Inherit native update for requested changed values and native no-change for identical matches; preserve identity and omitted fields. Existing Name alone is not a blocker. Report whether an import actually ran; do not invent a custom no-submission result |
| Explicit create-only meets existing exact Name | KWD.CONSTRAINT_CONFLICT; no update for the affected row; resolve only the optional restriction and retain agreed batch scope |
| Native acquisition unavailable | KWD.LOOKUP_UNAVAILABLE; retain Name and the owner acquisition failure; implementation owner restores the declared export workflow; dependent absence/eligibility checks Not assessed; never switch route or fabricate a baseline |
| Native acquisition incomplete or wrong scope/language | KWD.LOOKUP_INCOMPLETE; require a completed populated task export with actual scope/language and native fields. A header-only template is not proof of absence; user action none for technical acquisition |
| Owner evidence persistence fails | Classify as artifact_persistence; retain the actual owner stage/diagnostic and known processing outcome. Mark missing required evidence Not assessed and stop affected completion/handoff; a successful acquisition or GET is not a persisted receipt. Never replay the import to repair evidence |
| Explicit update-only meets zero exact matches | KWD.REFERENCE_NOT_FOUND; no replacement Create or normalized sibling match. Without update-only, complete absence is normal native creation |
| Conflicting or repeated exact full-Name definitions in native data | KWD.REFERENCE_AMBIGUOUS; hold and resolve complete native scope. Separately obtained GET identities must also be unambiguous; never infer KeywordId from CSV |
| Proven target restriction | KWD.REFERENCE_INELIGIBLE; retain actual permission/native-rule evidence and explain the failed condition; do not infer ineligibility from failed access |
| Found identity but eligibility/readback not established | KWD.VERIFICATION_UNAVAILABLE; obtain current evidence through the owning workflow; user action none for technical investigation |
| Intentional spacing confirmation required | KWD.SPACING_CONFIRMATION_REQUIRED; show the exact affected Names with delimiters and space counts and ask whether to preserve the spacing. Reuse explicit confirmation already given for those Names. Resume task validation with the confirmed spelling and continue separately to Data Loader exact-archive approval |
| Native FSM package mismatch or missing required key proof | KWD.FSM_UNQUALIFIED; identify the package mismatch or the specific unresolved Name behavior and missing proof under Native Preparation Scope. Ordinary operations and confirmed spacing do not require prior import history for preview |
| Owner upload/initiation authorization denied | Preserve the actual owner failure stage and HTTP status, any confirmed upload, and immutable artifact/approval evidence. A successful upload is not an accepted import. Check account/service access without inferring a specific missing role from 403; reconcile partial effects before a separately approved retry. Do not replace the FSM route or label this a native CSV validation failure |
| Operation or field representation unsupported | KWD.UNSUPPORTED; retain the actual requested intent and qualified boundary; no route substitution or request rewriting |
| Native date/duplicate validation returned | Preserve actual localized code/message separately from FSCR policy diagnostics; FND_CMN_RCRD_VAL and date-order diagnostics are not assumed universal FSM responses |
| Import accepted | Preserve core.data-loader's authoritative accepted-initiation output and exact known request context; do not claim Verified or begin automatic status polling |
| Processing failed, partial or unknown | Preserve actual native results and verified saved effects per record. Reconcile original submission through the owning status/read workflow before another approved attempt; no archive replay or compensation |
| Readback mismatch or incomplete verification | KWD.VERIFICATION_UNAVAILABLE; show requested and observed values, including any changed spacing, unexpected sibling changes or identity mismatches. Report the affected operation as unverified and reconcile the original result before retrying |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Consolidated findings | Problem, affected rows/fields, evidence, dependent Not assessed checks, responsible owner, next action and actual user action; deduplicate only a proven common cause |
| Preparation | FSCR-bound mode, optional explicit restrictions, anticipated native effect and Name, supplied versus omitted values, complete current identity/baseline, requested deltas and preserved fields, target/task binding and all qualification limits. For spacing-dependent rows show delimiters and leading/trailing space counts before Data Loader approval |
| Import and approval | Native package scope and unchanged bytes through the current Data Loader preview/authorization workflow; do not manufacture task/loader approval artifacts |
| Completion | Distinguish Read complete, explicit create-only conflict and native no-change, prepared Create/Update, accepted initiation, terminal processing, independently Verified, partial, failed and Outcome unknown |
| Sensitive runtime evidence | Follow the invoking and owning workflows' redaction/persistence contracts; return safe references and business findings, not credentials or raw service responses |
| Evidence handoff fails | Disclose the actual artifact_persistence stage and affected evidence; do not claim completed evidence retention, a repaired framework writer or independently verified completion without the required observations |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| KWD.HANDOFF | decision | 80 | execution_gate | create_ready->KWD.CREATE_PREPARED;update_ready->KWD.UPDATE_PREPARED;blocked->KWD.RETURN_ISSUES | KWD.DESIGN | stop | Recheck the FSCR-bound project and lookup-owned project destination contract through the owning workflow; missing/conflicting project context or failed destination checks returns blocked. Require the supplied acquisition/evidence handoff and report any actual owner persistence failure as artifact_persistence. In Task Hook, check that the exact final archive matches the validated rows, task metadata and both native member contracts before preview. Match confirmed Names literally against the archive and carry their readback obligations in the change plan. Return to core.data-loader for immutable preview and exact-artifact approval; no task rule performs a mutation |
| KWD.READ_DONE | terminal | 90 | terminal | none | KWD.INTENT | stop | Return complete scoped catalog read with actual observations; no configuration change |
| KWD.CREATE_EXISTS | terminal | 100 | terminal | none | KWD.INTENT | stop | Explicit create-only conflict with an exact existing Name: return KWD.CONSTRAINT_CONFLICT, no update and no silent row removal. Ordinary create/configure wording and identical native matches do not use this terminal |
| KWD.CREATE_PREPARED | terminal | 110 | terminal | none | KWD.HANDOFF | stop | Create business/source validation complete; owner preview/authorization/submission and independent verification remain separate |
| KWD.UPDATE_PREPARED | terminal | 120 | terminal | none | KWD.HANDOFF | stop | Update business/source validation complete on original identity; owner preview/authorization/submission and independent verification remain separate |
| KWD.RETURN_ISSUES | terminal | 130 | terminal | none | none | stop | Consolidate established issues and dependent Not assessed checks from any failed gate; return no mutation and a safe next action |
