# Design Enforcement

## Enforcement Order

| Sequence | Step | What Must Happen |
|---|---|---|
| 1 | Exact identity decision | Consume the classified name/book or unassigned scope |
| 2 | Approved delta design | Apply Design Rules before the parent package workflow |

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| CGU artifact | Blocker |  | Proposal changes asset books, System Controls, KFFs, assets, impairment amounts or other prerequisite setup | Limit the artifact to the requested CGUs; route other work to its owner | No cross-task payload |
| Identity change | Blocker |  | Proposal renames a CGU or changes its book scope as an ordinary update | Stop and obtain a separately supported migration plan; a different alternate key can create a second record | No inferred rename or move |
| Conflicting Create | Blocker |  | Operation classification reports a conflicting existing CGU | Show differences and require explicit update intent | Corrected request only |
| Omitted update values or clear | Blocker |  | Defaulting cannot establish safe preservation or explicit clearing | Resolve the current contract before accepting the delta | Reviewed correction only |
| Status proposal | Blocker |  | Business Enabled state contradicts the resolved physical DisabledFlag representation | Consume Status Mapping; show business Enabled/Disabled wording in the design | Correct the serialization before package review |
| Unassigned scope | Blocker |  | A blank book is being used as a wildcard or an implicit default | Retain the explicit unassigned scope and its exact identity | Explicit scope clarification only |

Deletion is excluded from this workflow. CashGenUnitEOImpl.remove checks BookVA
and raises FA_SHARED_CANT_DEL_USED when persisted usage exists, with a special
new/initialized-row branch. That method is not a general license to delete
unused units through FSM or to invent a restriction on status updates.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| CGU.ENFORCE_DESIGN | decision | 60 | design_enforcement | passed->CGU.CHECK_ARTIFACT;blocked->CGU.HANDLE_ISSUES | CGU.APPLY_DEFAULTS | stop | Apply Design Rules and return the accepted design to the parent artifact workflow. |
