# Burden Structure Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Create identity | Exact IndStructureName, IndStructureTypeMeaning, StartDateActive and selected target/project/task | Return missing inputs; no preview | Collect a unique name, calculation type and explicit start date | New structure | |
| Request scope | Exactly one requested structure in the original business request | Hold the entire request at INPUT before child projection or artifact calls; do not silently split | Request a revised single-structure scope | Every request | |
| Complete hierarchy shape | At least one CostBase assignment and one ExpenditureTypeName per base; preserve any supplied code list | Return missing base/expenditure fields. Defer missing-code completeness until REFERENCES resolves each base's type; do not assume every base is Burden Cost | Ask for missing business values; retain incomplete drafts locally, never create prerequisites or write partial usable setup. DESIGN requires codes for non-OTHER bases and forbids them for OTHER | New usable structure | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Identity and lengths | Require nonblank name at most 30 characters; Description at most 250; base/type/code at most 30. Preserve case and whitespace, reject empty identities and unsupported columns | Create | |
| Calculation meaning | Require exact current supported meaning Additive or Precedence; internal A/P input is not the native CSV meaning | Create | resolve_burden_structure_type |
| Flags | Supplied OverrideSchFlag and DefaultOvrSchFlag must be single-character Y or N; explicit blank/null is invalid | Create | |
| Dates | Require real calendar StartDateActive; normalize user ISO date to native YYYY/MM/DD for preview. Optional end must be on or after start. Explicit invalid/null start blocks | Create | |
| Precedence | Supplied value must be a whole number with at most 18 decimal digits within native long range. For a fraction, ask the user to supply a whole number, retain the original request locally and stop before preparation; never round or silently select a replacement. Reject overflow or invalid values. Resume only with the user's supplied whole number and revalidate it. Precedence structures require a supplied value per code; no ordering default is inferred | Every code | |
| Presence | Distinguish omitted optional values from supplied blank/null. Allow blank optional Description and open EndDateActive on a new record; reject null values for mandatory fields | Create | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFBS.INPUT | step | 10 | validate_input | valid->PJFBS.ARTIFACTS;invalid->PJFBS.ERROR | none | stop | Every request; validate input contract without treating lookup-backed values as resolved |
