# Payables DFF Design Enforcement

Sources: enclosing task SKILL.md and core DFF references/validations.md.
These policies apply to resolved design and must be rechecked against the exact
candidate, including a supplied ZIP, before Data Loader handoff.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Evidence | Require exact task-scoped identities and complete current baseline evidence resolved through either accepted path in ora_reference_lookups.md; use all evidenced usages and any supplied registration/usage restrictions |
| 2 | Storage and value-set compatibility | Validate every supplied, preserved or defaulted column and applicable value-set result |
| 3 | Cross-row policy | Reject repeated global segments and incompatible multirow flags |
| 4 | Reviewed design | Resolve blockers before package preparation; reapply policies to final candidate |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Selecting DFF and scope | Error | resolve_payables_dff_baseline | Payables identity defaults/mappings treated as proof of task membership or assignments without either accepted evidence path; unresolved storage identity for segment requests or missing required parent context; unsupported scope | Resolve each application/DFF and business-object level separately with evidence; exclude audit tables, views and temporary tables as separate setup targets; use all evidenced usages without demanding absent separate usage metadata. DFFs verified as configurable in Manage Payables Descriptive Flexfields remain eligible when omitted from the export; apply this generically, including AP_TERMS_B, AP_OTHER_PERIODS and AP_OTHER_PERIOD_TYPES, with ApplicationId default 200 only within Payables scope; preserve explicit identities and block contradictory target evidence | No silent selection or identity substitution |
| First-time configuration of an export-omitted DFF | Error | resolve_payables_dff_baseline | Treating export absence alone as an empty configuration, ignoring conflicting evidence, or requiring an existing segment/export row after the alternative evidence contract has been satisfied | Accept verified empty scopes as the baseline for first segment or context creation; continue normal column, value-set, design, candidate and approval checks. Export omission alone is not a preparation blocker and does not establish an export filtering rule | No dummy segment, registration create or automatic import to force export visibility |
| Assigning any segment column (not context-only creation) | Error | resolve_payables_dff_baseline | Unsupported family/range, incompatible type/length in any evidenced usage, incomplete occupancy, violation of explicit restrictions in supplied metadata or scope conflict (exclude the matched update row when retaining its column); omitted-column default fills an earlier gap or exceeds bounds | Apply Payables defaulting override. With complete current assignment evidence from either accepted path, treat a compatible in-range column without scope conflict as available. Do not block or request confirmation solely because separate registration/usage metadata is absent. For export-derived assignments record Available — Payables task-export assignment check and documented storage bounds; for page-derived assignments record Available — Payables setup-page assignment check and documented storage bounds; this is an availability assumption, not independently verified registration. Apply the same policy to supplied, preserved and defaulted columns before blueprint completion, preparation and core handoff; request an explicit supported column decision if exhausted | No deletion, disabling, reassignment, type switch or silent earlier-gap choice |
| Using a value set | Error | verify_payables_dff_value_set | Missing, ambiguous, inaccessible or incompatible definition in confirmed environment | Resolve exact code and type compatibility before preparation; do not rely on another exported segment | No implicit definition or value mutation |
| Creating or changing context-sensitive segments | Error | resolve_payables_dff_baseline | Trimmed, case-folded SegmentCode, SegmentIdentifier or Name equals any existing or proposed global segment in same DFF | Report conflicting rows and request design correction; column equality alone does not prove repeated identity | No silent renaming |
| Including context-sensitive rows in candidate | Error | | MultirowUniqueKeyFlag is nonblank where field exists, or a required multirow key conflicts with blank policy | Stop and report conflict; do not insert undeclared header or clear/drop unrelated rows | No silent repair |
| Preparing or handing off candidate | Error | resolve_payables_dff_parent_metadata | Pending design decision, unreviewed blueprint, changed unrelated rows, candidate differs from validated design, or selected task format cannot represent the verified new context/segment with its required parent identity | Report exact blockers; preserve source evidence and validate corrected immutable candidate again. An export-omitted parent must still be included in the native parent CSV. Preserve current exported Name, Description and Delimiter; for an omitted parent derive them from SKILL.md Native parent metadata defaults. Label derived fields in the blueprint; no browser fallback or user transcription. Run scripts/prepare_native_parents.py and validate every child parent key before handoff, then recheck captured native sources. Do not fabricate registration or audit metadata | No automatic ZIP repair or invented CSV fields |
| Request is outside DFF definition setup | Error | | Transaction-value change, supplier/site DFF, localization/global or project-flexfield scope treated as ordinary Payables DFF; unsupported BI, sandbox or SQL-default execution | Route to supported owning workflow; report capability gaps | No invented executor or direct mutation |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_payables_dff_baseline | Identity, storage and cross-row policy checks | Verified application/DFF, selected storage table for segment requests, applicable parent rows, complete assignments or verified empty scopes, evidence provenance, all evidenced usages and explicit registration/usage restrictions when present | ora_reference_lookups.md |
| resolve_payables_dff_parent_metadata | Native parent and child integrity | Export-preserved or SKILL.md-derived Name, Description and Delimiter with distinct provenance; application/DFF identity; actual parent row and every child foreign-key group | ora_reference_lookups.md |
| verify_payables_dff_value_set | Requested segments have nonblank ValueSetCode | Exact definition and ValueDataType compatibility evidence | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PDFF.DESIGN | step | 60 | design_enforcement | passed->PDFF.CANDIDATE;blocked->PDFF.ERROR | PDFF.VALUE_SETS | stop | Evaluate applicable policies against reviewed design, then repeat against candidate when available;unresolved policy prevents preparation or handoff |
