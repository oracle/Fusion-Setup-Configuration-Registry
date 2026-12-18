# Manage Period Profiles: Defaulting Rules

All derivation below runs independently for every new parent in a single or bulk create request. Never derive a later profile from the first profile's calendar, current group or child rows.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| Calendar | UI defaults G; import derives only from explicit choice through the resolver | New user-defined profile; no implicit import calendar default | No; supplied code must agree with resolved choice | resolve_period_profile_calendar |
| StartDate | Current application date | UI-only informational default; selected native creation requires an explicitly selected date and invokes no implicit date resolver | No; preserve existing date and supplied valid new date |  |
| Source Language and SourceLang | Explicit choice; otherwise the single target base language under the FSCR policy | New create before core preflight; source_language omitted selects default, explicit blank/null is invalid | Never overwrite an explicit choice; no project-language fallback | resolve_period_profile_source_language |
| PreDefinedFlag | N | New user-defined profile only | No; preserve existing classification |  |
| Current group | First surviving group after empty/zero ordinary rows removed | UI save only; prepared import requires explicit current group | No; retain selected current group |  |
| Ordinary positions | Current group position 0; preceding/succeeding ordinal positions contiguous | UI save or native preparation from the retained request | Derived; no unrelated reordering |  |
| Derived ranges | Current starts 0 and ends count minus 1; successors cumulative; predecessors calculated backwards | UI save; native importer recalculates ranges separately | Derived |  |
| Boundary totals | Positions -99999 and 99999; count 0; preceding/succeeding out-of-window ranges | UI save or complete native package | No |  |

The UI initially offers up to 12 entry rows; this is not an upper group limit. UI new detail rows initially are not current and have temporary positions and zero offsets; save derives final values. Do not assume these UI callbacks execute during import. Historical repeated values are not global defaults.

The preparer applies only N classification, natural parent links, positions and boundary totals. Calendar, StartDate and current grouping are explicit request values. Source language follows only explicit choice or the single target base language. The fallback is approved FSCR normalization, not a verified Oracle FSM default or session-language reading. Record the resolved label/code, selection origin and policy in preparation and alongside immutable preview; preserve the original request. No language inference from Name/Description, repeated exports, project settings or a fixed code. The resulting self-source pair still requires resolve_period_profile_languages. Omitted Description and EndDate become empty native cells for the new profile only; no UI default callback is assumed.

## Task Nodes

Apply documented preparation rules before core preflight. At Task Hook evaluation, verify and record already-derived values in the final immutable archive; never change those bytes. Missing or wrong values require corrected preparation and fresh core validation/preview. No Task Hook plan is required to derive groups or prepare defaults.

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PP_DEFAULT | step | 40 | apply_default | passed->PP_DESIGN;issues->PP_ERROR | PP_DEP | stop | Task Hook evaluation after core preflight and data-load plan resolution: verify documented values already derived before core preflight; do not mutate the final archive |
