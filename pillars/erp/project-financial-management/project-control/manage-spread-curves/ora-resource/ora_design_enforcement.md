# Manage Spread Curves: design enforcement

Ten spread points distribute proportionately across the actual number of periods; point count is not period count. Assignment eligibility is governed and verified by its owning task. This task does not change assignments. End-dating does not remove existing uses.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Bound operation | Retain exact target and create/update scope; hold rename, deletion and unverified optional clearing |
| 2 | Distribution and seeded identity | Check positive total and preserve product classification |
| 3 | Preservation | Canonicalize a copy of original request dates before comparison. For create compare every parent/translation value and exact identity, allowing only empty optional new-entity cells; for update compare baseline plus the canonical requested delta. Map changed business parent Description to an explicit installed existing-language TL key before capture; emit sparse changes and disclose that mapping |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Ordinary non-Daily curve | Error | find_spread_curve_by_exact_name | Sum of ten weights is not greater than zero | Require at least one positive weight; no total-100 restriction | Explicit user correction only |
| Daily Spread Basis | Error | find_spread_curve_by_exact_name | Proposal bypasses seeded Daily behavior | Daily distributes by days; task edit hides factors, scale and total | No bypass |
| Seeded curve | Error | find_spread_curve_by_exact_name | Rename, delete or classification change bypasses restriction | Preserve seeded name and classification; use permitted fields or distinct custom curve | No bypass |
| Original request supplied | Error |  | Changed/extra create values or translation identities, update delta/preserved-state mismatch, or invalid original intent | Use the same nonmutating ISO/native date canonicalization in preparation and runtime; report checked only after comparison succeeds, failed on mismatch and deferred when no original rows are supplied | No |
| Native create/update at Task Hook runtime | Error |  | At Task Hook evaluation: exact task/target/sequence, current native schema, final ZIP/SHA256, graph or required evidence is invalid or missing | Acquire exports and prepare first; verify Core preflight, invoke data-load and evaluate the final ZIP before preview; return actual findings without submission | No |
| Optional clear, rename or delete | Error | find_spread_curve_by_exact_name | Outside the supported create/update contract | Refuse this native operation; preserve the baseline and report the unsupported requested change | No |
| Assignment or retirement intent | Error |  | Proposal implies retirement, deletion, automatic detach, cascade or recalculation | Reject as outside supported scope before any usage read; coordinate through the owning task | No |
| Batch preservation | Error | find_spread_curve_by_exact_name | Any invalid curve, cross-parent Name/translation ambiguity, original parent/child identity mismatch, or inconsistent parent/translation update column masks | Block the whole package; preserve original order, exact metadata and all omitted/unrelated baseline state; never silently drop a bad row | Explicit correction only |
| Text update | Error | find_spread_curve_by_exact_name | Changed translated Name, changed SourceLang, conflicting Description for the same parent/language, or differing per-row translation column masks | Preserve identity/source relationship; omit untouched rows and columns; align supplied self-source create text with parent. Other languages may have distinct Description text | Explicit correction only |
| Business parent Description update | Error | resolve_spread_curve_languages | Missing/invalid parentDescriptionLanguage, absent exact existing baseline translation or conflicting explicit text for that same language | Before capture map the requested text to that existing TL Description and remove Description from native parent columns; disclose the mapping and validate it against the original request at every stage | Declared preparation only; no captured-data changes |
| Direct native parent Description update | Error | find_spread_curve_by_exact_name | Changed Description remains in a native parent CSV, including a matching simultaneous translation; importer language is unbound | Return PARENT_DESCRIPTION_HELD; prepare through the explicit existing-language translation mapping instead | No inferred importer locale or propagation |
| New distribution policy | Recommendation | find_spread_curve_by_exact_name | None; preference is not a technical requirement | Consider a clearly named custom curve if existing choices do not meet policy | Approved selection only |

Parent Description reflects locale-sensitive translation text. Its exported value does not bind the native importer's language. Never infer that language from SourceLang, template metadata or matching baseline text. Business parent Description updates instead require explicit parentDescriptionLanguage and deterministic existing-TL normalization before capture. No relationship or SourceLang is changed; no runtime rule edits captured input. Create Description and unchanged native parent Description echoes remain supported.

For independent readback of an existing parent with a requested TL Description change, determine the before-export language set whose translation Description equals that parent's Description. Compare every TL field against the exact requested delta plus baseline, then require the after-export parent Description to equal an expected Description from that same compatible language set. Missing compatibility or an unexplained parent value blocks; never skip parent Description simply because some translation changed. The candidate set describes the export alias and does not certify importer language. Other existing parent Descriptions must remain exactly equal to baseline. Retained/localized descriptions need not all equal the parent. Direct TL updates omit native parent Description to avoid the conservative native echo-alias check.

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| find_spread_curve_by_exact_name | Collision, update, seeded or baseline checks | Current identity, classification and fields | ora_reference_lookups.md |
| resolve_spread_curve_languages | Business parent Description mapping or explicit translation changes | Exact installed language and existing baseline translation relationship | ora_reference_lookups.md |

## Native FSM route

This binding is reached after local preparation; its absence before that point is expected. Acquire missing template/baseline exports through their declared approved workflow and use the local helpers first. Then verify Core preflight and resolve data-load. Apply final-archive design gates during Task Hook evaluation before preview, not during initial collection/preparation.

Use core.data-loader and core.data-loader.task-hook with exact task context PJO_MANAGE_SPREAD_CURVES, task name Manage Spread Curves, and the selected project's actual Run Book sequence. Native ASM_SETUP_CSV_METADATA.xml identifies the FSM archive. The shared loader validates and retains native bytes, selects SourceType FSM and FSM UCM account setup$/functionalSetupManager$/import$, then owns upload and initiation. Do not invent a Data Loader business-object discriminator or call a task import endpoint independently.

Use public Core retained preflight and Task Hook data-load. Evaluate every applicable graph node against the exact final ZIP/SHA256 and qualified evidence; the archive-mode validator returns actual findings without creating approvals. Pass evaluated ordered ruleResults and finalData.archiveSha256 to build-data-load-preview. After owning approval, use approve-data-load-preview and verify-approved-data-load-archive. Pass its unchanged taskValidationEnvelope to approved retained-preflight submission. Do not invoke private Core functions or another importer. Blockers prevent preview; changed bytes require fresh preflight and evaluation.

This binding follows core/data-loader/task-hook/SKILL.md and core/data-loader/SKILL.md. Return accepted initiation immediately. Status and independent populated-export readback run later only when requested through their owners. A ready plan does not prove target metadata, acceptance or business success.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| SC.DESIGN | step | 50 | design_enforcement | accepted->SC.HANDOFF;blocked->SC.ISSUES | SC.DEFAULTS | stop | Task Hook evaluation before preview after final-archive, reference and default verification |
