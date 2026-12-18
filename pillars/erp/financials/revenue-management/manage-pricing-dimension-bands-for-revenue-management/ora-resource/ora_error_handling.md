# Report unresolved bands

Report the member, record location, parent reference and offending field for a malformed candidate. Distinguish an unmatched parent from multiple candidate parents. When an import contract is unresolved, record the missing qualification and stop before handoff. Preserve the source package for review.

## Task nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| BANDS.END | terminal | 30 | terminal | none | BANDS.DESIGN | stop | Design checks passed |
| RETURN_ISSUES | terminal | 40 | terminal | none | none | stop | Validation or design check failed |
