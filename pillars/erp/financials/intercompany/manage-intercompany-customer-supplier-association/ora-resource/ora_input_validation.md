# Customer Supplier Association Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent and target | Explicit read, export, create or update; selected project, environment and task | Stop dependent action | Resolve active workflow context; create is not update permission | Every request | |
| Association scope | Legal entity name/identifier and explicit all-organizations or one organization choice | Stop identity decision | Resolve exact legal entity and requested scope; do not infer null from omission | Every definition | resolve_iccs_scope |
| Customer definition | Exact account number; party name and account description may be resolved from the declared LOV, with description authoritatively blank when returned so | Stop customer preparation | Resolve unique account across customer site rows and verify supplied party/description | Customer supplied or retained | resolve_iccs_parties |
| Supplier definition | Exact supplier number; supplier name may be resolved from the declared LOV | Stop supplier preparation | Resolve one supplier identity and verify any supplied name; retain observed status without requiring ACTIVE for assignment identity | Supplier supplied or retained | resolve_iccs_parties |
| Current target | Complete current populated target association export with scope and freshness | Stop collision, reuse, update and equality decisions | Obtain authorized target export; template-only evidence is insufficient | Create/update or comparison | resolve_iccs_existing |
| Native package | Authorized same-task CSV ZIP and verified physical contract | Stop edited preparation and import | Task author verifies members, headers, field correspondence and adapter behavior | Import | resolve_iccs_package |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| At least one party | Require customer account or supplier, or both; reject a definition with neither | Create or merged update | |
| Exact identity | Preserve account/supplier numbers as text including leading zeros; internal IDs are exact integers, never floating-point approximations | References present | resolve_iccs_parties |
| Scoped bulk key | Reject conflicting definitions of the same resolved LE/organization pair; native null organization is a distinct explicit scope. Coalesce only identical intent with row references retained | Multiple rows | resolve_iccs_existing |
| Omitted and clear | Preserve omitted supported update values from complete baseline; reject explicit clear and blank-as-clear. Blank, null, absent, zero and No are distinct | Update | resolve_iccs_package |
| Native fields versus CSV | Require the two exact members and 33 ordered CSV headers in Verified Package Contract. Match XML names/types by name because XML attribute order differs; every populated row must have 33 cells | Preparation | resolve_iccs_package |
| System fields | Do not collect a new map ID, manufacture audit/version values or reset concurrency fields. Preserve supported template handling | Every definition | |
| DFF | Preserve supported omitted values. Supplied changes require deployed context, segment, value-set and physical-field evidence; no inferred enabled segments or truncation. Record applicability for unchanged retained blank values rather than treating header presence as a change | DFF supplied or changed | resolve_iccs_native_readiness |
| Flags | There is no verified task CSV flag contract. Do not copy EnabledFlag, Y/N, standard-credit-memo or import-control defaults from a sibling | Every definition | resolve_iccs_package |

## Assignment Validation Boundary

Identity/existence/cardinality, scope, exact package and complete baseline,
native compatibility, DFF, known native failures and Core authorization/approval
checks remain mandatory where applicable. Evaluate all six ordered task
resources; a partial identity result cannot make an entire resource not
applicable or authorize import.

Export metadata MigrateFlag and IncludeExternalDataFlag are both Y in the
reviewed package. They are native process metadata, not association CSV fields
or business defaults. Preserve supported Core metadata handling; do not add
these flags as columns or use them to infer blank/null behavior.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| ICCS_INPUT | step | 10 | validate_input | success->ICCS_REFERENCES;failure->ICCS_ISSUES | none | stop | Normalize requested operation and explicit scope; validate applicable business input without fabricating physical fields |
