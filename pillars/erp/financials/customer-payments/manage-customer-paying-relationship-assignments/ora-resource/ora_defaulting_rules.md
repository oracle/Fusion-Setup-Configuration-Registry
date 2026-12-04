# Paying Relationship Assignment Defaulting Rules

Rules below derive from the recorded Oracle implementation and exact-task package evidence. They do not establish developer-supplied task context as an authoritative lookup source. Source identities are listed below; exact research URLs and private exports remain outside customer files. The compiler's deterministic processing route does not change the authority of these rules.

## Standard Defaults

| Field | Default Value | Applies When | Override User Value? | Resolver |
|---|---|---|---|---|
| StartDateActive | Database currentDate during EO STATUS_NEW initialization; not workstation date | Source entity initialization only; portable create candidate requires explicit complete input | No; preserve explicit input and existing update value |  |
| Status | A during EO STATUS_NEW initialization | Source entity initialization only; portable create candidate requires explicit requested status | No; never reset existing status during update |  |
| Omitted or explicitly blank imported values | TBD — source helper omission/blank behavior is unqualified; do not use this as a default or clearing mechanism | Request relies on omission/blank preservation or resetting a field | No |  |
| AssignmentType; TreeStructureCode | No default; require explicit business selection resolved by owning lookup | Every request | No |  |
| CreatedByModule; AttributeCategory; Attribute1–15 | No invented module constant, context, segment meaning or nonblank default | Extension/provenance values are requested | No |  |

The actual UI row's date setters can change Status, while the FSM service uses a different row class and ordinary EO date setters. Such UI behavior is not a default for the importer; date-only update preservation is owned by design enforcement.

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PAYREL.DEFAULTS | step | 40 | apply_default | pass->PAYREL.DESIGN;fail->PAYREL.ERROR | PAYREL.DEPENDENCIES | stop | Every selected request |

## Source References

| Source ID | Source identity and reviewed scope |
|---|---|
| SRC-CS-EO-IMPL | PayingRelationshipAssignmentEOImpl.java; same recorded revision; scalar setters and initDefaults771–782 |
| SRC-CS-SERVICE-VO | Service PayingRelationshipAssignmentVO.xml; same recorded revision; EntityUsage50–52, exported attributes53–244, AltKey245–250 |
| SRC-CS-UIVO-ROW | PayingRelationshipAssignmentUIVORowImpl.java; same recorded revision; date/status setters176–233 |
| SRC-CS-AM-IMPL | PayingRelationshipServiceAMImpl.java; same recorded revision; exclusions185–189, importData228–287 |
