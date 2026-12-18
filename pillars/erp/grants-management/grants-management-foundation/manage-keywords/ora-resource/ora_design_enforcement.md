# Keyword Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Native reconciliation and optional restrictions | Use authoritative FSCR context and exact baseline; enforce create-only/update-only only when explicitly requested |
| 2 | Name policy and batch consistency | Apply the approved Name policy without normalization; identify repeated exact requested names and conflicting operations on the same exact Name before preparation; names differing in case or surrounding spaces are distinct |
| 3 | Resulting values | Check changed and preserved dates and supported fields; retain unrelated definitions and associations |
| 4 | Native and owner handoff | Require the verified native package contract, applicable key evidence and resolution of all blocking findings before Data Loader handoff |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| Normal configuration | Required | find_keyword_by_exact_name | Incomplete/ambiguous state, not an existing exact match or missing selector | Native FSM creates absent keys, updates changed matches and leaves identical matches unchanged. Ordinary create/configure wording is not create-only; no custom pre-submission no-op is required | No invented operation column or key normalization |
| Explicit create-only | Blocker for affected row | find_keyword_by_exact_name | Existing exact match would be updated | KWD.CONSTRAINT_CONFLICT; retain the affected row and resolve only the explicit restriction | No silent update or relaxed constraint |
| Explicit update-only | Blocker for affected row | find_keyword_by_exact_name | Complete baseline proves no exact target | KWD.REFERENCE_NOT_FOUND; keep the row and explicit constraint | No replacement Create or normalized sibling selection |
| Every Name | Blocker | | Whitespace-only Name | Require a Name containing a non-whitespace character; preserve exact case and all internal/leading/trailing spaces; case/space variants are distinct valid names and are not a Name-policy failure | No trim, case conversion, suffix or truncation |
| Batch | Blocker | | Repeated exact requested Names, conflicting operations on the same exact Name or any unresolved blocking row; case-distinct requested Names are not duplicates; surrounding-space variants are also distinct | Report all affected rows and the established cause before combined package handoff | No silent skip or partial package approval |
| Resulting effective period | Blocker | | From Date absent/invalid or supplied/saved To Date before resulting From Date | Validate the complete resulting pair; equality is permitted; changing To Date retains definition/associations | No invented date, Enabled flag or unrelated association change |
| Native source | Blocker | verify_keyword_fsm_contract | Native package mismatch, missing operation-specific proof where required by Native Preparation Scope, or source scope broader than authorized intent | Return KWD.FSM_UNQUALIFIED with the affected rows and unresolved native facts | No FBDI, arbitrary REST or UI fallback |
| Retirement intent is unclear | Clarification | | Business request does not identify the intended supported date change | Clarify the intended effective period; end-dating is advisory guidance when retaining history is desired | No silent operation choice |
| Native translation on Create | Blocking | resolve_create_languages | A verified new parent's native translation shape or required source selection is unqualified | Check the final archive against the qualified Create plan | No |
| Native translation on Update | Blocking | find_keyword_by_exact_name | A key, translated name, Language or SourceLang changes, a saved row or native mapping is invalid, the payload conflicts with a known operation effect, or the final archive differs from the requested plan | Apply the Native Translation Handling contract to the exact saved rows and the final archive before approval | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_create_languages | Create when qualifying generated translations or resolving a native source code | Retained target catalog and source selection when applicable | ora_reference_lookups.md |
| find_keyword_by_exact_name | Baseline and post-processing verification | Complete exact identity, values, separately reported case/space-related siblings, scope/language provenance | ora_reference_lookups.md |
| verify_keyword_fsm_contract | Automatic preparation | Verified native task/BO/member/header/date/key/presence contract and applicable operation-specific proof | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| KWD.NAMES | decision | 25 | design_enforcement | valid->KWD.INTENT;issues->KWD.RETURN_ISSUES | KWD.CATALOG | stop | Evaluate only the Every Name and Batch rules after the complete catalog read; whitespace-only and repeated exact-name/conflicting-operation findings cannot be bypassed by an explicit create-only conflict or inspection terminal; case variants pass this Name gate; nonblank leading/trailing-space Names also pass unchanged; do not assess later native/resulting-value rules yet |
| KWD.DESIGN | decision | 70 | design_enforcement | valid->KWD.HANDOFF;issues->KWD.RETURN_ISSUES | KWD.DEFAULTS | stop | Evaluate all design rules against the resulting row, FSCR-bound context, optional explicit constraints and complete snapshot and qualified native contract; native reconciliation cannot relax explicit exclusivity restrictions |
