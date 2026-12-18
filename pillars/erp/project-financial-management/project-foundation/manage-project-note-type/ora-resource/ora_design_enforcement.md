# Project Note Type design rules

## Design Rules

| Applies When | Severity | Required Lookup | Blocking Condition | Recommendation | Fix Allowed? |
|---|---|---|---|---|---|
| New customer code | Mandatory | resolve_projects_note_lookup | Reserved ORA_ prefix, repeated code, or duplicate Meaning in the complete scoped lookup and batch | Use distinct exact customer codes and unique Meanings. Preserve the existing parent. | No automatic correction |
| Existing exact code on create | Mandatory | resolve_projects_note_lookup | One or more required or explicitly supplied values differ | On a match, identify the existing code and show its verified saved business values with no load for that row. On a conflict, show the saved values and each supplied difference, then ask whether to request an explicit update only for an eligible customer code. Stop the create batch. | No automatic update |
| Update | Mandatory | resolve_projects_note_lookup | Unknown or protected ownership, no exact saved row, changed baseline assertions or an unsupported operation | Allow changes to Meaning, child Description, Enabled, Start Date, End Date, Display Sequence and Tag. Preserve code identity, omitted cells and audit cells in the candidate. | No |
| Meaning update | Mandatory | resolve_projects_note_lookup | The changed Meaning would be shared with another code in the resulting scoped lookup | Use unique Meanings across the lookup and proposed changes. | No |
| Effective dates | Mandatory | resolve_projects_note_lookup | An invalid calendar date, an unverified saved endpoint or a reversed resulting interval | Allow date entry on create and guarded update. Preserve an omitted endpoint on update and serialize an explicitly cleared endpoint as blank. When both resulting endpoints exist, End Date must be on or after Start Date. | No |
| Candidate archive | Mandatory | resolve_projects_note_lookup | Member names, headers, scope, parent, metadata, selected child cells, or expected current state differ from the reviewed operation | Apply the native package contract. For a header-only create compare the parent and codes using the refreshed resolve_projects_note_lookup_snapshot evidence and the original schema. Confirm the exact approved project, environment and Run Book context. | No |

## Design Lookup Requirements

| Resolver | When Required | Values Needed | Source File |
|---|---|---|---|
| resolve_projects_note_lookup | Scope, ownership for updates, repeat requests and candidate preservation | Complete scoped lookup, saved values and verified parent. Confirm ownership of existing codes when evaluating an update. | ora_reference_lookups.md |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PJF.PNT.DESIGN | decision | 40 | design_enforcement | eligible->PJF.PNT.READY;reviewed->PJF.PNT.REVIEWED;already_matches->PJF.PNT.MATCHED;blocked->PJF.PNT.RETURN_ISSUES | PJF.PNT.DEFAULTS | stop | Apply the design rules and native package contract to all requested rows. For a loader request, run the Task Hook handoff check in SKILL.md to validate the exact final ZIP against independently acquired same-target saved state. Recheck ownership for updates. HANDOFF_READY selects eligible and supplies the verified archive digest. Any other result selects blocked before preview |
