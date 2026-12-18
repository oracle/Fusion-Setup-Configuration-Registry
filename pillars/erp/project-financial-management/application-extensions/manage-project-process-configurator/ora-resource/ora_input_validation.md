# Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Request | Operation, target, process; Create Name, or Update ExistingConfiguratorId or OriginalName; separate RequestedName for rename | PPC_INPUT_MISSING | Collect intent per parent. Name-only Update means OriginalName; RequestedName never replaces the existing locator. Validate/export require only their selected scope inputs | Every record, including bulk |  |
| Formula definition | UserConfiguration, Sources with source reference and Alias; optional Active | PPC_INPUT_MISSING | Require a source-bearing numeric formula. Resolve omitted Active to Yes in PPC.DEFAULTS | Invoice or Revenue create |  |
| Grouping definition | Nonempty distinct selected sources; Active is optional at business intake | PPC_INPUT_MISSING | Default omitted Create Active to Yes in PPC.DEFAULTS; respect explicit Yes/No. Grouping aliases and representation are generated artifact fields, not required customer inputs | Burden or Asset grouping create |  |
| Update baseline | ExistingConfiguratorId or OriginalName, requested delta | PPC_REFERENCE_UNAVAILABLE | Resolve the existing parent/children before native preparation; absent update target does not become create | Update | find_process_configurator |
| Execution route | FSM native package, requested fields and per-record create/update intent | PPC_ROUTE_UNSUPPORTED | Use the SKILL.md FSM contract and current task-bound template; no REST mutation fallback | Create/update |  |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Lengths | Name required, maximum 240; optional Description maximum 240; BusinessProcessCode maximum 30; UserConfiguration and UserFilter maximum 2000 each | Supplied fields |  |
| Active input | Honor explicit Yes or No. Reject supplied blank or invalid values. Apply the default only on omission at Create; preserve on omission at Update | All four business processes |  |
| Formula aliases | Maximum 80 ASCII letters/digits, nonblank, unique within parent; reserve Add, Subtract, Multiply, Divide, Least and Greatest case-insensitively | Invoice and Revenue |  |
| Assignment limit | Accept at most ten assignments in every process | Sources supplied |  |
| Grouping aliases | Validate system-generated artifact mappings as unique single digits 0 through 9; reject malformed prepared values such as -1, 10 and fractions. Do not request customer aliases or apply formula-alias rules. Keep the native contradictory boundary message separate | Grouping artifact preparation |  |
| Main expression | Resolve every double-quoted alias to its assignment before syntax validation; arithmetic +, -, *, / and parentheses; functions LEAST/GREATEST. Syntax acceptance does not prove numeric runtime safety | Invoice and Revenue |  |
| Filter expression | Validate separately per source: double-quoted eligible field names, = or !=, single-quoted STRING values and single-quoted 'AND'/'OR' connectors, balanced parentheses. Reject bare numeric values, unquoted connectors, relational comparisons and IS NULL | Invoice/Revenue UserFilter only | resolve_process_filter_catalogue |
| Update intent | Preserve unrequested existing values and siblings using established native matching and blank/clear semantics; do not interpret an absent update target as create | FSM update |  |
| Native field mapping | Map Active using qualified task-native evidence and map the process code to canonical BusinessProcess meaning. Treat the template as schema. Report unresolved encodings or unsupported changes | FSM create/update | resolve_process_business_code |
| Create language mapping | Check the established `EnteredLanguage` mapping separately from the translation member. Retain header-only translations where qualified. If a source row is required, supply exactly one linked row per parent with the resolved source code in both `Language` and `SourceLang`. No populated create baseline | FSM create, all four processes | resolve_create_languages |
| Grouping expression | No customer arithmetic formula, formula alias or source filter. Explain inapplicable supplied fields, never silently drop them. Logical omission uses the qualified blank-cell FSM preparation; explicit null/markers and omitted native columns are distinct unqualified mappings, not automatic clears | FSM grouping create/update |  |
| Batch records | Resolve operation, process, parent and children independently per record; reject duplicate/conflicting requested global names. Report row results without assuming batch atomicity | Bulk request |  |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PPC.INPUT | step | 10 | validate_input | valid->PPC.REFERENCES;invalid->PPC.ISSUES | none | stop | Validate inputs and consolidate independent missing/invalid fields |
