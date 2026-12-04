# Project Priority dependencies

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Execution context | Resolve configured authenticated target, active project/Run Book task and authorized business scope; apply the selected public workflow's actual prerequisites and execution-route qualification in ora_design_enforcement.md before dependent writes |
| 2 | Declared normalization | Apply task defaults and explicit clear normalization without changing omitted fields |
| 3 | Current authority | Resolve exact parent, complete codes and writable update metadata through named resolvers |
| 4 | DFF authority | Resolve deployed metadata and complete applicable child state before base work when DFF requested |
| 5 | Native acquisition | For FSM phases consume the selected schema-source and acquisition contracts in ora_reference_lookups.md; the successful reconciled baseline is required in both modes, a template only in explicit template mode; artifact completion alone is insufficient |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| priority_parent | Existing extensible parent | Yes | Every request | Lookup | Configured Fusion Apps Common workflow | resolve_project_priority_parent | Preserve fixed identity and unrequested state | Never create or replace the parent; its text/security effects require the separate explicit parent operation | Exact parent and current controls |
| priority_update_schema | Writable standard fields | Conditional | Standard update | Lookup | Configured Fusion describe | resolve_project_priority_update_schema | Validate requested changes | Stop if requested field is not writable | Supported requested attributes |
| priority_parent_schema | Writable fixed-parent fields | Conditional | Parent operations | Lookup | Configured Fusion parent describe | resolve_project_priority_parent_schema | Distinguish parent attributes from child attributes | Require target-bound parent evidence and requested writable attributes before a changed proposal | Parent schema and capture binding |
| priority_codes | Complete current identities | Yes | Every request | Lookup | Configured Fusion Apps Common workflow | find_project_priority_codes | Avoid collisions and protect existing state | Failed read is not absence | Current complete code state |
| priority_dff_metadata | Deployed segments and contexts | Conditional | DFF intent | Lookup | Configured Fusion deployed describes | resolve_project_priority_dff_metadata | Resolve real segment constraints | No guessed names/lengths or silent removal | Validated requested DFF fields |
| priority_dff_state | Current child values | Conditional | Existing DFF-bearing code | Lookup | Configured Fusion returned child collections | find_project_priority_dff_state | Preserve omitted child values | Require complete unique child state | Current DFF state and exact item |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Ready for references | Configured target, authorized scope and declared read owner selected | Named reads only; retain any write-contract gap for the write gates; complete matching state may establish no-op |
| Missing prerequisite | Target/binding/required acquisition or policy-required prior authorization evidence missing | Stop the dependent action |
| Unqualified write route | The selected REST/DFF workflow has not established ownership permitted by mutation-routing policy; native FSM uses the established Core Data Loader owner | Stop the dependent request before any base or child write; report the policy qualification, not a missing Fusion API or an unselected Task REST command |
| Unresolved export outcome | A source required by the selected mode fails the owning reference contract and no qualified bounded template-status exception applies | Stop native preparation/import readiness; retain binding and use only supported read-only reconciliation. An unused template remains recorded with its actual outcome and does not become a required baseline-mode input |
| Valid preparation, unavailable mutation | Field normalization succeeds but a changed native null lacks a verified clear contract or the selected REST/DFF route remains unqualified | Report preparation separately from blocked execution; preserve valid input/default rules and all pending intent |
| Valid rule graph | Registry and source anchors validate but a selected owner prerequisite remains unsatisfied | Structural readiness alone permits no write and never clears the affected dependency |
| Denied access | Known authorization denial or failed authentication | Stop; do not infer absence or replay writes |

The owning public workflow supplies configured authentication, not a separate
invented role-probe API. Read/describe success is not proof of write permission;
Fusion authorizes the actual approved business operation. Follow the exact
preflight/approval/denial contract in ora_design_enforcement.md (Project Priority channel contracts). This
does not override deployment policies requiring prior role evidence.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJFPR.CONTEXT | step | 20 | resolve_dependency | ready->PJFPR.DEFAULTS;issues->PJFPR.ISSUES | PJFPR.INPUT | stop | Every request; require configured context and declared read owner; retain write-route qualification for DESIGN/GATE without treating reads as write permission; declared reads may establish complete no-op |
