# Manage Intercompany Exceptions Input Validation

These rules validate the requested ordered legal-entity pairs and the captured native FSM package. User intent is not evidence that a legal entity or association exists in Fusion. The completed populated export and live legal-entity lookups supply that evidence.

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Subject legal entity | subject_identifier or subject_name | Block | Obtain the scoped legal entity; an identifier is preferred | Every request | resolve_legal_entity |
| Exception counterpart | object_identifier or object_name, one per requested pair | Block | Obtain each exception legal entity | Every request | resolve_legal_entity |
| Target and baseline | Active project/environment; completed populated association export receipt and package | Block | Return to the declared export stage; never substitute user-supplied numeric IDs or an unrelated task export | Before preparing a change | select_association_baseline |
| Change intent | operation; effective_from; end_date_action; effective_to | Apply only documented defaults | Distinguish omitted, explicit set, and explicit clear before producing CSV | Every request | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Identity input shape | Require a nonempty exact identifier or name for each end of the pair. If both are supplied, require that they identify the same live entity. Reject raw PartyId, SubjectId or ObjectId as substitutes | Every row | resolve_legal_entity |
| Operation | Accept ensure, create or update. Do not infer update permission from an existing different association. Reject delete, new historical episode, context changes and custom DFF changes | Every request | |
| Date syntax | Accept unambiguous ISO YYYY-MM-DD or native YYYY/MM/DD; normalize to YYYY/MM/DD. Reject invalid calendar dates and timestamps. Compare dates, not strings in mixed formats | A date is supplied | |
| End date intent | Preserve three states: omitted, set, clear. A supplied date requires set; clear and a date conflict. An ambiguous blank user input requires clarification; it is not automatic permission to clear | Every request | |
| Bulk consistency | Resolve identifiers before detecting duplicate ordered pairs. Collapse identical duplicate requests with disclosure; block conflicting operations or dates. Validate the entire requested batch before submission | Multiple rows | resolve_legal_entity |
| Native source shape | Validate captured package against the CSV contract, including metadata task/BO, complete header, expected context and only selected rows. Metadata renaming is invalid | Before preview | select_association_baseline |
| Source provenance | Require same environment and completed populated export; bind the baseline receipt, row selection and requested change evidence to the captured source. An arbitrary ZIP is not an authoritative baseline | Every load | select_association_baseline |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Legal entity has zero exact live matches | blocked | Correct the identifier or complete legal-entity setup through its owning task; do not create it here | resolve_legal_entity |
| Name has multiple exact matches | blocked | Ask for the identifier and revalidate; never select the first row | resolve_legal_entity |
| An existing ordered pair is present | requires existing-state comparison | Compare the selected latest exported row and preserve its start date | select_association_baseline |
| More than one historical row exists for the pair | blocked | Historical episode selection is outside this skill's verified scope | select_association_baseline |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICEX.INPUT | decision | 10 | validate_input | valid->ICEX.DEPENDENCIES;blocked->ICEX.ISSUES | none | stop | Validate requested intent and captured load before any mutation |
