# Journal Line Rule Input Validation

## Required Groups

| Requirement Group | Accepted Fields | If Missing | How to Resolve | Applies When | Resolver |
|---|---|---|---|---|---|
| Intent | Browse, exact GET, sample, create, parent PATCH, child-source PATCH, parent DELETE, later status/verification | Clarify operation only when materially ambiguous | Distinguish JLR from Account Rules, event-class mappings and journal transactions | All requests | |
| Owning application | ApplicationId, exact name or short name | Ask for application; do not infer across applications | Exact current application catalog | Mutations and context-scoped reads | resolve_jlr_application |
| Event class | EventClassCode/name or complete sole-class evidence | Resolve sole class; ask only for ambiguity | Never overwrite an invalid explicit class | Mutation | resolve_jlr_event_class |
| Parent identity | AccountingLineCode and application/class, or scoped unique Name, or exact returned item | Resolve exact existing row; create needs new code and Name | Require agreement among all supplied fields; retrieve ownership, entity and complete navigation | Exact GET/PATCH/DELETE, duplicates and verification | find_journal_line_rules |
| Create naming | Name, AccountingLineCode, either or neither | Derive omitted naming fields before final required-field validation; do not ask merely because one or both are omitted | Use event class + accounting class + side + JLR without application text; reserve suffix space within effective limits, prove uniqueness and retain explicit/generated provenance; no separate naming confirmation | Parent POST only | resolve_jlr_create_naming |
| Create header | AccountingClassCode or its resolvable label; BalanceType is optional and the documented server defaulting contract may supply it | Ask only for a missing business choice or unresolved class label; Name and AccountingLineCode use the create naming resolver | Resolve class meanings through the live/packaged resolver or retain an explicit technical code under approved backend-validation policy. Current REST describe marks BalanceType and RoundingClassCode inputRequired; that does not prove omission fails or succeeds. Core must preserve intended omission and map derived rounding class correctly | POST | resolve_jlr_lookup_code |
| Child source update | Exact parent and AccountingAttributeCode plus proposed source meaning/tuple | Retrieve generated row first | No child POST/DELETE and no new attribute row creation | Child PATCH | find_jlr_children |
| Conditions intent | Preserve, explicit clear, or exact proposed expression/business condition | Omission means preserve on PATCH | Resolve new nonblank expression separately; clear or unchanged expressions need no operand lookup; blank spreadsheet cell is not proof of clear intent | Conditions change | |

## Field Validation

| Check | What Happens | Applies When | Resolver |
|---|---|---|---|
| Parent insert-only | Reject changes to ApplicationId, EventClassCode, AccountingLineCode, BalanceType and MultiperiodOptionFlag, all confirmed insert-only by current live metadata. A rename of Name is not a code change | PATCH | find_journal_line_rules |
| Parent read-only and hidden | EntityCode and AccountingLineTypeCode are not body inputs. Reject ordinary writes of TransactionCOAId, GlTransferModeCode, CrossLedgerBalancingFlag, ObjectVersionNumber and AmbContextCode. Registered loader-only key handling is separate | POST/PATCH | inspect_jlr_contract |
| Child writable surface | Only SourceApplicationId, SourceTypeCode, SourceCode and SourceOriginCode are supported source changes. Identity and EventClassDefaultFlag cannot change. DefaultFlag belongs to event-class assignments, not JLR | Child PATCH | find_jlr_children |
| Types and sizes | Validate current target types/lengths; the reviewed contract maxima include code/class 30, Name 80 and Description 240. Keep numeric IDs as exact digit strings in artifacts. No coercion or truncation of explicit values | Supplied fields | inspect_jlr_contract |
| Boolean meaning | Accept explicit true/false or Y/N as semantic inputs; serialize using current loader type. Never compare REST true with string Y or coerce null to false. Preserve nullable GET state and distinguish false from omission/null | Flag input | |
| Source tuple | Resolve all components coherently; never combine new SourceCode with retained unrelated application/type/origin. Explicit clearing needs eligibility proof and registered null encoding; required assignments cannot be blanked | Child source change | resolve_jlr_attribute |
| Named source identity | Resolve exact names and any supplied source identifiers through the JLR-scoped source resolver before preview. Preserve returned type/origin and existing datatype/protection checks; do not request a technical code for a unique resolved name or treat a structurally valid capture as identity proof | New/changed named child source; unchanged tuples do not need new resolution | resolve_jlr_assignment_source |
| Lookup identity | Accept an exact code or resolvable label, including MultiperiodClassCode. Retain live_lookup, seed_mapped or caller_supplied_code provenance from the resolver; translation is distinct from target eligibility. Unknown/custom labels still need resolution; never guess a code or ignore known disagreement | New/changed lookup-coded field; not unchanged PATCH or DELETE | resolve_jlr_lookup_code |
| Conditions presence | Omitted preserves; explicit null/blank clears; new nonblank requires operand/grammar resolution. Use double-quoted source display names and quoted logical connectors, but ordinary values such as Fee and Charge are unquoted. Shared parser supports at most 200 predicates; no invented 4,000-character limit. A failed expression must not be retried as empty or unconditional | POST/PATCH | |
| Batch conflict | Group by full parent or parent/attribute key. Reject duplicate/conflicting operations, parent DELETE with child PATCH, and key reuse. Preserve input order but do not assume order makes server side effects atomic | Multiple rows | |
| No-op | Exact current semantic match on requested PATCH is a no-op. A caller-supplied create code/name collision is a conflict, not implicit update. An occupied generated candidate advances through resolve_jlr_create_naming even if existing details are identical | POST/PATCH | find_journal_line_rules |

## Dependency-Aware Validation

| Applies When | Result | Next Action | Resolver |
|---|---|---|---|
| Proposed child is absent | Unsupported operation | Do not manufacture it or route to event-class POST | find_jlr_children |
| Multiple parent/class candidates | Ambiguous identity | Ask for distinguishing context without selecting the first | resolve_jlr_event_class |
| Existing S-owned parent | Unsupported customer mutation | Read-only explanation; a separately requested copy needs a new customer definition, not ownership PATCH | find_journal_line_rules |
| Unknown required runtime identity or operation contract | Technical lookup gap | Stop before preview; do not accept a design-time row as current identity proof. Explicit backend-validation policies waive only named unavailable eligibility checks, never missing required inputs, ambiguity, unsupported operations or failed supported reads | inspect_jlr_contract |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JLR.VALIDATE_INPUT | step | 10 | validate_input | valid->JLR.RESOLVE_REFERENCES;invalid->JLR.HANDLE_ERROR;unsupported->JLR.HANDLE_ERROR | none | stop | Classify scope and preserve explicit versus omitted values before resolving operation-applicable requirements |
