# Corporate Card Expense Type Design Enforcement

Source scope: EXM_CARD_EXPENSE_TYPE only. See ../references/source-notes.md and ../references/field-contracts.json. These rules evaluate task inputs and reference evidence; Run Book owns orchestration; Data Loader owns the code FSM lifecycle, and Apps Common Lookups owns the separately approved label update.

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| All candidates | Blocker | resolve_card_lookup_type | Task identity differs or new lookup type requested | Keep selected fixed task; route other tasks separately | No silent fix |
| Code/meaning matching | Blocker | resolve_card_code_population | Incomplete set identity, ambiguity or contextual duplicate meaning | Use full type/view/set identity and relevant language; include retained rows | No first-row choice |
| Set selection | Blocker | resolve_card_reference_set | Missing/ambiguous set or view compatibility unresolved | Resolve exact target set and compatible view before dependent build | No guessed default |
| Translation propagation | Blocker | resolve_card_language | TBD: exact FSM propagation/round trip or requested SourceLang update is unqualified | Retain intake and expose field-specific qualification gap | No inferred propagation |
| Admin/DFF/security changes | Blocker |  | TBD: exact requested field domain/mutability missing | Preserve context; qualify only requested field | No implicit expansion |
| Physical deletion | Blocker |  | No qualified CSV delete route | End-dating is a separately validated business update | No physical delete |
| Execution handoff | Blocker |  | Candidate lacks exact structure, approval readiness or preservation proof | Validate all four CSVs and metadata, source identities and resulting state; hand off through active Run Book/Data Loader | No direct writes |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_card_lookup_type | Every request | Verified fixed parent context | ora_reference_lookups.md |
| resolve_card_reference_set | Code rows | Exact compatible target set | ora_reference_lookups.md |
| resolve_card_code_population | Create/update classification | Complete contextual existing records | ora_reference_lookups.md |
| resolve_card_language | Translations | Exact available languages | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CARD.DESIGN | step | 50 | design_enforcement | passed->CARD.GATE;blocked->CARD.ISSUES | CARD.DEFAULTS | stop | Before preview; conditional translation/admin gaps block only requests that use them |
