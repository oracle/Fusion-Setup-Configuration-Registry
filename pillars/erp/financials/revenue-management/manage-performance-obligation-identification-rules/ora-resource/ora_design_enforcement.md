# Performance obligation identification rules — design enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identify | Bind environment, task, export release, template and current-data hashes |
| 2 | Resolve | Verify parent, grouping attributes and document types before constructing rows |
| 3 | Compare | Check the entire batch and provide a before-and-after design with a preservation plan |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Existing rule | Error | | Missing unique target, uncertain seeded status or unqualified edit | Keep the operation pending exact evidence | No |
| Child edit or omission | Error | | Removal, reordering or replacement semantics unverified | Preserve siblings and translations and clarify the intended change | No |
| Package generation | Error | | Template and current export differ in task, environment, deployed release or ordered CSV headers | Obtain a matched pair | No |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| POIR.DESIGN | step | 50 | design_enforcement | success->POIR.EXECUTION_GATE;failure->POIR.RETURN_ISSUES | POIR.DEFAULTS | stop | always |

## Release 26.10 rule checks

The adapter validates header priority (1 through 999999), its uniqueness against other rule names, and positive matching-group numbers of up to 18 digits. Use the explicit business priority when creating a header. The maximum lengths for rule name, description and reference prefix are 100, 240 and 20 characters.

For a changed rule, evaluate the fresh export together with all proposed operations. An enabled rule rejects duplicate document/group or document/column pairs and the combination of ORA_POINT_IN_TIME with DevolvePoFlag Y. The entity commit hook also rejects a second copy-to-reference Y in the same matching group across document types, unless EnabledFlag is null or exactly N. A stored lookup code, a translated display label and an import mapping ID have different meanings.

The page initializes new header rows with EnabledFlag N, ExemptedFromAllocation N, SatisfactionMethod ORA_OVER_PERIOD_OF_TIME and DevolvePoFlag N, and new detail rows with AttributeGroupId 1. These are view-object defaults. Record the intended values explicitly for file-based import. Verify current, enabled, effective-dated lookup choices using the correct lookup type. Preserve independent translations. Inspect seeded and in-use editability before an existing-rule change. Page controls, delete cleanup, session-language views and database policies execute in Fusion.

Release sources: PerfObligGrpRulesEO.xml (Priority and AltKey), PerfObligGrpRuleDtlsEO.xml (AttributeGroupId and ReferencePrefix), PerfObligGrpRulesEOImpl.validateCopyToRef, PerfObligGrpRulesAMImpl.validateAttrNameAndGroupId and validateSmAndDevolveFlag, and ObligationRulesBean.onEditSave in FUSIONAPPS_11.13.26.10.0_LINUX.X64. ObligationRulesVVO excludes the current header ID. The FSM import hook resolves source column by portable name and object level.
