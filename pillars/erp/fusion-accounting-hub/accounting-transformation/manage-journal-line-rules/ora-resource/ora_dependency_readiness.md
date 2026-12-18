# Journal Line Rule Dependency Readiness

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Target and context | Establish supported REST contract and exact owning application/event class |
| 2 | Header or child identity | Read exact existing state; for POST resolve header context then derive omitted naming and prove final code/name absence before preview |
| 3 | Required business dependencies | Resolve coded values, event-class modes, source assignments and applicable condition operands |
| 4 | Protection and impact | Review known protection, source resets and downstream effects; JLR REST enforces JERS usage/locks without a prerequisite unavailable JERS lookup |
| 5 | Registered mutation route | Core Data Loader owns current metadata, prepared archive records, Task Hook, artifact-bound preview, approval and submission |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| jlr_application | Owning application | Conditional | Mutation or scoped read | Lookup | Current application catalog | resolve_jlr_application | Application separates namespaces | Supply exact business context, not a guessed ID | Application identity |
| jlr_event_class | Owning event class | Conditional | Mutation | Lookup | Current application-scoped class catalog | resolve_jlr_event_class | Entity and mode defaults depend on exact class | Accept sole-class selection only with complete evidence | Class and selection provenance |
| jlr_current | Parent identity/state | Conditional | Exact read, mutation or verification | Lookup | Current JLR response | find_journal_line_rules | Ownership, omission and duplicate checks need exact state | Resolve unique parent or final new identity; omitted POST naming stays pending until resolve_jlr_create_naming | Header/Conditions and navigation evidence |
| jlr_create_naming | Omitted parent Name or AccountingLineCode | Conditional | Parent POST omits either naming field | Lookup | Current JLR uniqueness evidence, resolved event class/accounting class/side and user-selected naming convention | resolve_jlr_create_naming | Generate reviewable new identities without redundant user input | Exclude application text; preserve side/JLR/suffix within effective limits, advance generated collisions and disclose normal preview values | Final Name/code, provenance, limits, complete absence evidence and batch reservations |
| jlr_children | Generated child rows | Conditional | Complete GET, child PATCH, mode effects or verification | Lookup | Exact parent's current child response | find_jlr_children | Children are not independently created | Stage a new parent first and retrieve generated rows on later successful verification | Existing full source tuples and inheritance flags |
| jlr_codes | Coded header values, including MPA class | Conditional | New/changed lookup field | Lookup | Supported live catalog, user-approved packaged label mapping, or explicit caller-supplied code under the declared unavailable-catalog policy | resolve_jlr_lookup_code | Labels and codes are not interchangeable; translation is not target enablement | Resolve supported labels without asking for known seeded codes. Unknown/custom labels need clarification; known invalid/conflicting evidence still blocks | Code and live_lookup, seed_mapped or caller_supplied_code provenance, with named deferred checks |
| jlr_modes | Explicit mode and specialized option capability | Conditional | Explicit capability-dependent option or specialized MPA/encumbrance selection; not ordinary server-default omission | Lookup | Exact event-class identity, exposed live capabilities and resolved/supplied selector; unavailable eligibility is backend-enforced by user policy | resolve_jlr_mode_capabilities | Identity or MPA class translation alone does not prove eligibility; deferral is not certification | Resolve requested options only. Missing selector or known incompatibility blocks. Do not require BalanceType merely to reproduce its backend default | Available capability evidence and separately backend-enforced checks |
| jlr_event_sources | Event-class attribute mappings | Conditional | EVT_CLASS_JLT source change, inherited/default review, encumbrance or BC prerequisite | Lookup | Current event-class assignments | find_jlr_event_assignments | An event source alone is not an attribute assignment | Create missing mappings only through a separately requested Accounting Attributes workflow | Allowed tuples/defaults and required-group coverage |
| jlr_named_source | Named child-source identity and JLR attribute eligibility | Conditional | New/changed named source or source-kind resolution after existing-child/protection checks | Lookup | Current dedicated JLR-scoped accountingSourcesLOV response | resolve_jlr_assignment_source | A technical tuple without display-name evidence cannot establish the supplied name | Resolve one exact eligible name and retain its full typed tuple; optional formula-definition metadata is not a second mandatory gate | Name/code/origin agreement, owning context, datatype, unique candidate and complete pagination |
| jlr_direct_source | JLT_ONLY/source-kind eligibility | Conditional | New/changed direct source assignment | Lookup | Exact live source/member evidence and returned or complete caller-declared tuple; advanced eligibility is backend-enforced by user policy | resolve_jlr_direct_source | Source identity, kind, origin and event membership are distinct | Do not guess missing tuple components or require upstream mappings for JLT_ONLY. Do not substitute the Accounting Attributes first-source default policy | Complete proposed tuple with verified and deferred checks distinguished |
| jlr_conditions | New expression operand eligibility | Conditional | New/changed nonblank Conditions | Lookup | Exact source/application evidence and complete classified operand tokens; unavailable advanced eligibility/parser acceptance is backend-enforced by user policy | resolve_jlr_condition_operands | Shared syntax does not remove JLR rule type L event-class scope | Preserve unchanged expressions; clear needs no operand lookup. Missing token meaning/qualifiers or failed supported reads still block; no test mutation | Exact expression, scoped evidence and backend-enforced checks |
| jlr_loader | Live registered BO/action/keys | Conditional | Sample or mutation | Verify | core.data-loader generated editable, attribute-details and key-fields workbooks | | User-supplied REST path is not registration evidence | Verify parent registration and child PATCH separately; no invented discriminator or surrogate | Current loader contract |
| jlr_artifact | Prepared archive records and semantic reconciliation | Conditional | Pre-preview validation | Verify | Core preflight's final archive records, current mappings and Task Hook | | Captured actions, keys, omissions and values must match semantic intent; generated DAT/ZIP does not exist until after approval | Correct source/mappings and start a fresh preflight and Task Hook validation; core later verifies and submits the same retained archive | Archive-record comparison and readiness for core preview; not execution approval |
| jlr_terminal_receipt | Matching successful load | Conditional | Later explicit verification request | Verify | Core accepted-artifact and Request ID/UCM Content ID receipt | | Accepted initiation or another successful request is not this load's completion | Return nonterminal/failure diagnostics without replay | Matching terminal-success evidence |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Applicable requirement has current exact evidence, or its specific unavailable check is explicitly backend-enforced under the approved policy with complete inputs and no contradictory evidence | Continue declared validation only; label deferred checks backend-enforced, never passed |
| Lookup | Documented resolver is needed | Read-only lookup; no creation of missing dependencies |
| Verify | Existing core metadata/receipt needs checking | Core read-only/preflight route |
| Blocked | Missing contract, unresolved identity, known lock/usage or required incomplete evidence outside the named approved deferrals | Stop; no preview or mutation |

JERS preflight usage/lock discovery is intentionally not a dependency while
accountingJournalEntryRuleSets is unavailable, per developer instruction.
This applies to header, Conditions-only and child PATCH, DELETE and deactivation.
Known restrictions and actual JLR REST rejections still apply; an unavailable
precheck is neither proof of safety nor a reason to block by itself.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| JLR.CHECK_DEPENDENCIES | decision | 30 | resolve_dependency | ready->JLR.APPLY_DEFAULTS;blocked->JLR.HANDLE_ERROR | JLR.RESOLVE_REFERENCES | stop | Require operation-specific dependency evidence; never force loader metadata on a simple browse or hide unresolved mutation dependencies |
