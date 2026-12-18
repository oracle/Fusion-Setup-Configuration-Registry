# Manage Training Suppliers Error Handling

## Error Situations

| Situation | What Should Happen |
|---|---|
| Friendly spreadsheet is unreadable or has unknown, duplicate, or missing required columns | Block only the affected intake; regenerate the business-friendly workbook or correct its UI-aligned columns without exposing raw loader metadata |
| Required name is missing | Block only the affected row and ask for the supplier name |
| Optional contact is invalid or ambiguous | Offer correction, selection, removal, or row exclusion; never substitute a person |
| Same-name supplier exists | Show identifiers and statuses and request explicit intent |
| Data Loader artifact approval is absent or stale | Stop before upload or initiation and follow the authoritative core.data-loader approval workflow |
| Data Loader create fails or has uncertain outcome | Stop without automatic retry; preserve the process report and reconcile before another attempt |
| Direct REST POST or browser UI is proposed for create | Stop; creation must use core.data-loader, while duplicate and verification checks use the documented REST GET contract |
| Data Loader contract or source is invalid | Correct or regenerate the Excel or DAT source against current metadata; do not offer another create route |

## Error Classifications

| Result Category | When Used | Next Action |
|---|---|---|
| input_validation | Required supplier name is missing or unreadable | Correct the affected row |
| selection_required | Contact or existing-record intent is ambiguous | Select or remove the optional value, or state create intent |
| approval_blocker | Data Loader artifact approval is absent, stale, or for another artifact | Review and approve the exact immutable artifact through core.data-loader |
| execution_failure | Upload, initiation, processing, or verification fails | Preserve diagnostics and partial success, then request one safe next action |

## Disclosure Rules

| Gate | What Must Be Shown |
|---|---|
| Proposal | Data Loader executor, exact name, description provenance, resolved contact, Set/flexfields, related-material decision, warnings, loader-column validation, and action |
| Post-create | Created, existing, blocked, and failed rows plus supplier identifier and status when available |

## Refusal Rules

| Situation | What Must Not Happen |
|---|---|
| Name is not user-provided | Do not derive or propose a placeholder supplier name |
| Artifact changed after approval | Do not reuse the earlier Data Loader approval |
| Mutation outcome is uncertain | Do not automatically retry |
| Data Loader is unavailable | Do not substitute direct REST POST or fall back to browser UI; report the blocker and required Data Loader correction |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| TS.READY | terminal | 5 | terminal | none | TS.ENFORCE_DESIGN | continue | The validated source and task context are ready for core.data-loader; its immutable-artifact approval remains authoritative |
| TS.BLOCKED | terminal | 6 | terminal | none | none | continue | Input, dependency, lookup, design, source, or approval blocks creation or update |
| TS.FAILED | terminal | 7 | terminal | none | none | continue | Validation or readiness evaluation fails unexpectedly |
| TS.NO_CHANGES | terminal | 8 | terminal | none | none | continue | Existing supplier already has every requested value; report No changes needed without upload |

## Update Failure Handling

An unresolved target never becomes a create. Missing or ambiguous contact requires
correction/selection. Explicit optional-field clear with no verified encoding stays
blocked. Failed, warning, cancelled or zero-loaded outcomes retain row diagnostics.
A successful load with mismatched readback is verification_failed, not complete.
Retain request/UCM IDs before polling; interrupted or uncertain submission must be
reconciled and never automatically reissued. Unsupported requested changes remain
in the draft until the user removes or revises them.
