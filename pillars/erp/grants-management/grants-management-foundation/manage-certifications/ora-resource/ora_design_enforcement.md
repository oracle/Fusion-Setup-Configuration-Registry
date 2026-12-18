# Certification Design Rules

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Reconciliation constraints | Enforce only the user's explicit create-only or update-only restriction against the verified Name match |
| 2 | Resulting dates and preservation | Validate the complete resulting date range and visible parent/language effects |
| 3 | Native source and handoff | Bind approved task values to the unchanged native schema and the owning import workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Normal configuration without an explicit exclusivity restriction | Required | find_certification_exact_name | Unresolved Name identity or incomplete state, not merely an existing match or absent operation selector | Native FSM creates absent keys, updates changed matches and leaves identical matches unchanged. Ordinary create/configure wording is not create-only | No invented operation field or automatic key normalization |
| Explicit create-only | Required | find_certification_exact_name | An existing matching definition would be updated | Hold the affected row with CRT.CONSTRAINT_CONFLICT; ask the user to resolve that business restriction. Keep the rest of the agreed batch visible | No silent restriction relaxation or row removal |
| Explicit update-only | Required | find_certification_exact_name | Confirmed absence would cause creation | Hold the affected row with CRT.REFERENCE_NOT_FOUND; absence is not invalid Name input | No silent creation |
| Resulting active period | Required | | Required From Date is empty, either date is invalid, or nonempty To Date is before From Date | Return CRT.INVALID_DATE naming the field/range; equal dates are valid | User supplies the intended valid dates |
| Parent and language effects | Required | find_certification_exact_name | The payload changes an unrequested field or language link, or conflicts with a known operation effect | Preview the requested changes and all values to verify after import | No |
| Multirow request | Required | | Conflicting rows or unresolved required checks would be hidden by a partial batch | Present all independent issues and affected row references; retain the agreed scope. Submit a reduced batch only after that changed scope is explicitly agreed | No last-row-wins behavior |
| Identical record | Required | | A no-submission or changed-state claim lacks evidence | Inherit native no-change handling. Report whether an import actually ran and what readback verified; no custom pre-submission no-op implementation is required | No fabricated no-import result |
| Native translation on Create | Blocking | resolve_create_languages | A verified new parent's native translation shape or required source selection is unqualified | Check the final archive against the qualified Create plan | No |
| Native translation on Update | Blocking | find_certification_exact_name | A key, translated name, Language or SourceLang changes, a saved row or native mapping is invalid, the payload conflicts with a known operation effect, or the final archive differs from the requested plan | Apply the Native Translation Handling contract to the exact saved rows and the final archive before approval | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_create_languages | Create when qualifying generated translations or resolving a native source code | Retained target catalog and source selection when applicable | ora_reference_lookups.md |
| find_certification_exact_name | Before deriving a configuration effect or exclusivity conflict | Complete exact match outcome, parent values, language rows and SourceLang linkage | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CRT.DESIGN | decision | 50 | design_enforcement | valid->CRT.HANDOFF;issues->CRT.ISSUES | CRT.DEFAULTS | stop | Inspection passes verified observations without configuration constraints or proposed changes. For configuration evaluate resulting dates, optional user restrictions, full-row carry-forward and predicted translation effects. Conflicting restrictions or unresolved preservation block dependent preparation; identical values are a native no-change case |
