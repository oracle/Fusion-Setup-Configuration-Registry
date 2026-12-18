# Journal Sources design enforcement

Evaluate these policies locally against the approved export, requested changes and resolver outcomes. This resource owns business policy; input schema and lookup mechanics remain in their respective resources.

The user selected the supplied attribute-mapping spreadsheet as the authority for conditional rules on 2026-11-27. Preserve its distinction between UI editability and FSM business-attribute editability. UI feature visibility is not a newly inferred FSM prohibition or evidence that the feature is enabled in the target.

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Identity and protected edits | Compare the proposed changes with resolved target baseline |
| 2 | Approval policies | Enforce mutual exclusion without silently changing another flag |
| 3 | Spreadsheet conditional rules | Apply the spreadsheet-backed UI/FSM distinctions and approval exclusion; DFF changes are excluded |
| 4 | Review | Present permitted edits and warnings to the invoking runbook's exact artifact preview gate |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| JournalApprovalFlag and XlaApprovalFlag evaluated | Error | | Both values are Y; EO rejects this combination, C02:1010-1014 | User chooses one approval behavior. UI listeners clear the other checkbox, but CSV preparation must not silently select policy | No automatic fix |
| Existing JeSourceKey changes | Error | resolve_journal_source_identity | Internal JeSourceName does not parse as a numeric custom-source identifier, or identity evidence is missing; C02:932-944 | Preserve protected source key; resolve exact intended record | No automatic fix |
| Existing OverrideEditsFlag changes | Error | resolve_journal_source_identity | Internal source is MANUAL or ENCUMBRANCE, C02:946-953 | Preserve the protected Freeze Journals value | No |
| SingleCurrencyJournalFlag changes for Source Key Allocations, AutoCopy, Balance Transfer, Closing Journal or Revaluation | Warning | resolve_journal_source_identity | Spreadsheet Source mapping: UI is read-only for these five keys; User editable through FSM is Yes: business attribute. This warning does not itself block FSM preparation. | Disclose the UI restriction; preserve the baseline unless a change is explicitly requested. Apply normal FSM validation and approval without asserting an undocumented FSM prohibition. C05:187-195; C12 | Only an explicitly requested and reviewed FSM change; no automatic fix |
| XlaApprovalFlag changes | Warning | | Spreadsheet Source mapping: UI visibility/editability depends on XLA controlled config 35819970; User editable through FSM is Yes: business attribute. No separate live feature resolver is required by the selected spreadsheet policy. | Disclose conditional UI availability without claiming the target feature is enabled. Preserve baseline/null unless explicitly changed, apply Y/N validation and the separately owned approval-exclusion rule, and use normal FSM validation/approval. C01; C12; C15:418-448 | Only an explicitly requested and reviewed FSM change; no automatic default |
| New source proposed | Error | resolve_journal_source_identity | Key/name collision, conflicting identity or uncertain create preparation | Require an unambiguous create and resolved FSM create contract; do not rewrite to update | No automatic fix |
| Custom source identity evaluated | Error | resolve_journal_source_identity | Proposed or resolved custom JeSourceName equals UserJeSourceName, or the custom identifier's provenance is unverified. For the verified single-source create contract, 0 is a temporary importer-input token only; storing it as the final ID fails post-create verification. User clarification 2026-12-01 permits this equality only for seeded sources; equality alone does not prove seeded ownership | Keep the custom internal identifier distinct from displayed Name. Resolve the actual imported target identity before any update. Use only the resolver-owned single-source numeric transport contract for a new create. Do not rename an existing internal identity, invent a final identifier, or infer blank-ID/bulk generation support to repair an earlier test | No automatic fix |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_journal_source_identity | Identity, existing edit restrictions and collision policies | Current source identity, Source Key, displayed Name/language, baseline and collision result | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| MJS.DESIGN | decision | 50 | design_enforcement | valid->MJS.FSM_GATE;blocked->MJS.ERROR | MJS.DEFAULTS | stop | Evaluate every applicable policy above before the invoking runbook may preview or submit an FSM artifact. |
