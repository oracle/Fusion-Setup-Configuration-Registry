# Corporate Card Expense Type Reference Lookups

Source scope: EXM_CARD_EXPENSE_TYPE only. See ../references/source-notes.md and ../references/field-contracts.json. These rules evaluate task inputs and reference evidence; Run Book owns orchestration; Data Loader owns the code FSM lifecycle, and Apps Common Lookups owns the separately approved label update.

## Live Lookups

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_card_lookup_type | Before candidate preparation | LookupType=EXM_CARD_EXPENSE_TYPE | GET /fscmRestApi/resources/11.13.18.05/genericLookups?q=LookupType='EXM_CARD_EXPENSE_TYPE' | LookupType, ViewApplicationId, ModuleId, CustomizationLevel, links, hasMore | Exactly one fixed type; paginate; origin-check links | Verified parent context | Zero is missing; many is ambiguous; stop dependent preparation |
| resolve_card_reference_set | For every selected SetCode | Literal Reference Data Set Code | GET /fscmRestApi/resources/11.13.18.05/setIdSets?finder=SetCodeFinder;SetCode=<escaped code> | SetCode, SetId, SetName, hasMore | Exactly one exact SetCode; verify view/set compatibility | Target SetId and portable SetCode | Missing or ambiguous set blocks dependent rows; import warnings/skipped rows never prove completion |
| resolve_card_code_population | Before create/update classification | Returned fixed-type child collection link and current genericLookups/describe | GET <origin-validated lookupCodes child link>?expand=lookupsDFF; paginate to hasMore=false | Parent business fields plus exactly one child carrying LookupType, LookupCode, ViewApplicationId, SetId | Require the live describe's exact one-to-one four-coordinate relationship, verify each child against its parent, and join returned SetId to independently resolved SetCode; see ../references/set-aware-lookup-evidence.md | Existing values and complete contextual evidence using scripts/assemble_lookup_evidence.py | Missing/ambiguous child, unresolved SetId, incomplete pagination or incompatible set/view blocks; never infer COMMON or decode opaque resource keys |
| resolve_card_language | When a translation is requested | Language and Source Language codes | GET /fscmRestApi/resources/11.13.18.05/languagesLOV/<escaped LanguageCode> | LanguageCode, InstalledFlag, ActivationStatus | Exact available language for each supplied code | Verified language availability | Missing or ambiguous blocks dependent translation; block translation candidate while propagation/round-trip qualification remains unresolved |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| Transport/auth/service mismatch | Record unavailable separately from zero-match. Use a confirmed import fallback only through the active governed uncertainty decision; never reinterpret unavailable as absent. |
| Set compatibility or contextual code identity is unproven | Use the declared described one-to-one identity-child read and evidence assembler. An observed returned identity proves its set/view association. If any requested set has no proven association, acquire a separate qualified compatibility source or stop. Do not invent SetId, ViewApplicationId or a default set. |
| Administrative/DFF change requested | TBD for the exact configured domain and mutable field; preserve unrelated context during ordinary code edits. |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CARD.LOOKUPS | step | 20 | reference_lookup | resolved->CARD.DEPENDENCIES;issues->CARD.ISSUES | CARD.INPUT | stop | Before every candidate; translation lookup only when requested |
