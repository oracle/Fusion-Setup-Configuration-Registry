# Keyword Input Contract

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Workflow binding | Authoritative FSCR-bound task and inspection/configuration context; desired values and optional explicit restrictions | KWD.MISSING_CONTEXT for missing/conflicting framework binding, never a missing user selector | Implementation owner resolves context; do not ask for Read/Create/Update or per-row intent | Every request | |
| Project binding | FSCR-bound project_id, initialized selected project root and matching environment/task; intended workflow-owned destinations | KWD.MISSING_CONTEXT for missing, conflicting or uninitialized selected project | Return to the invoking workflow; reuse already-bound context without asking again, guessing/creating a project or choosing a fallback folder | Acquisition, preparation and evidence handoff | |
| Name | Non-null nonempty Name, logical KeywordName | KWD.MISSING_INPUT identifying Name | Request the missing Name | Every row | |
| New record From Date | Explicit valid From Date | KWD.MISSING_INPUT naming From Date | Ask for a business start date only after confirmed absence; preserve an omitted existing date | Confirmed absent Name | |
| Desired configuration | Natural language, document/table or spreadsheet Name and desired fields, with presence retained | Ask only for genuinely missing or materially ambiguous business information | No operation selector is required; matching records inherit native update/no-change | Configuration request | |
| Intentional spacing confirmation | Explicit user confirmation tied to the exact Name and affected request rows; retain it as workflow context | Apply Native Preparation Scope at KWD.NATIVE | Reuse confirmation from the original request or subsequent explicit reply | Configuration involving leading or trailing ASCII spaces | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Name type/size | Require a string of 1 to 80 characters counting all supplied spaces; preserve exact case and leading/trailing spaces; no truncation; target multibyte boundary needs qualification | Supplied Name | |
| Description type/size | Optional string up to 240 characters; no truncation; absent/empty/null is optional business input on Create only | Create or explicitly supplied update Description | |
| Dates | Parse an unambiguous calendar date; invalid/empty/null From Date is not omission; native date serialization belongs to the qualified package contract | Supplied dates | |
| Optional update values | An omitted field is not a clear; explicit empty/null Description or To Date requests an unqualified clear and is not silently applied | Update | |
| Allowed business fields | Name, Description, From Date and To Date; operation/target/presence are workflow context, not native columns | Every row | |
| Unexpected controls | Reject an unknown business field, Enabled flag, generated-ID override or invented native operation column with KWD.INVALID_INPUT | Every row | |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| KWD.INPUT | decision | 10 | validate_input | valid->KWD.CATALOG;issues->KWD.RETURN_ISSUES | none | stop | Validate supplied shape and values using authoritative FSCR binding; never ask for a user operation selector. Missing/conflicting binding is implementation-owned KWD.MISSING_CONTEXT. Require the bound project_id and initialized selected project root; evaluate the lookup-owned project destination contract before dependent acquisition/preparation. Missing/conflicting/uninitialized project context or failed destination checks returns issues before KWD.CATALOG; no guessed project or fallback folder. Defer missing From Date until confirmed absence; existing dates may be preserved |
