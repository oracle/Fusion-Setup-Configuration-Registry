# Paying Relationship Assignment Reference Lookups

Rules below derive from the recorded Oracle implementation and exact-task package evidence. They do not establish developer-supplied task context as an authoritative lookup source. Source identities are listed below; exact research URLs and private exports remain outside customer files. The compiler's deterministic processing route does not change the authority of these rules.

No task-bound public REST resolver or source-proven FSM imported-membership validator was established. The following are source-confirmed choice mechanisms with UI-assisted-only target verification; they are not callable API contracts. Unknown call paths remain TBD, so these lookup nodes cannot be executed as Fusion REST requests.

## Lookup Operations

| Resolver | Runs When | Source Values | Request Path or URL | Requested Fields | Match Rule | Values to Fill | If No Match or Many Matches |
|---|---|---|---|---|---|---|---|
| resolve_paying_relationship_function | AssignmentType must be selected or verified | Explicit paying-function business choice; AR_RELATIONSHIP_TYPE_GROUP seeded choice source | TBD — no declared callable read-only API; actual UI LOV_AssignmentType only | LookupCode; Meaning; EnabledFlag; StartDateActive; EndDateActive | UI LOV maps LookupCode to AssignmentType and displays Meaning; generic ArLookupVO selects enabled current-day rows of AR_RELATIONSHIP_TYPE_GROUP; exact mappings in Choice Values | Qualified LookupCode to AssignmentType; display Meaning | Stop and clarify absent/ambiguous eligible choice; access unavailable is an evidence gap, not invalid data |
| resolve_customer_hierarchy_type | TreeStructureCode must be selected or verified | Explicit hierarchy-type choice; existing configured active structure joined to PARTY_HIERARCHY_TYPE | TBD — no declared callable read-only API; actual UI LOV_TreeStructureCode only | TreeStructureCode; Meaning; TreeStructureName; Status | Exactly one existing ACTIVE FND_TREE_STRUCTURE_VL row joined to FND_LOOKUPS PARTY_HIERARCHY_TYPE by lookup code=structure code; optional exact TreeStructureCode criterion | TreeStructureCode to TreeStructureCode; Meaning is display only | Stop and request exact eligible code for zero/multiple matches; never create a hierarchy or choose the first result |
| resolve_paying_assignment_status | Status is selected or changed | Explicit status intent; task CODE_STATUS subset | TBD — no declared callable read-only API; actual UI LOV_Status only | LookupCode; Meaning; Description | Task StatusVO restricts CODE_STATUS to A and I; actual UI maps LookupCode and displays Meaning; do not copy generic enabled/date filters into this distinct VO | Qualified LookupCode to Status; display Meaning | Stop and clarify unresolved code/meaning; do not infer localized labels or import rejection from the UI choice |

## Choice Values

| Attribute | Source-backed package code | Business label or selection boundary | Source |
|---|---|---|---|
| AssignmentType | PARTY_REL_GRP_AR_PAY_ANY | Pay Any | SRC-CS-ASSIGNMENT-LOOKUP-SEED581–607; SRC-CS-UIVO64–81 |
| AssignmentType | PARTY_REL_GRP_AR_PAY_TOP_DOWN | Pay Below | SRC-CS-ASSIGNMENT-LOOKUP-SEED608–623; SRC-CS-UIVO64–81 |
| TreeStructureCode | Configured eligible code; no fixed enum | ACTIVE structure joined to PARTY_HIERARCHY_TYPE; use exact returned code, not tree/version/display name | SRC-CS-TREE-VO5–29 and 91–125 |
| Status | A; I | Meaning comes from task StatusVO CODE_STATUS rows; no guessed synonym normalization | SRC-CS-STATUS-VO15–16; SRC-CS-UIVO46–63 |

## Lookup Execution Rules

| Situation | What Happens |
|---|---|
| A source query/seed is known | Retain exact code/label and source kind; it does not prove a current configured value or a supported external execution route |
| UI-only value verification is available | Use only the active workflow's declared read-only UI step; unresolved callable path remains TBD; do not invoke a direct database query or invent a REST endpoint |
| Importer membership behavior is unknown | Disclose the named evidence gap; never claim a source-proven FSM validation fallback |
| A user explicitly considers application validation for an eligible uncertain field | Follow the active task/core uncertainty and immutable-preview approval workflow; this cannot waive keys, audit fields, malformed packages, proven-invalid values, environment authorization or candidate approval |
| Code/name lookup has zero or many eligible results | Request a bounded exact-target clarification; no guessed mapping or unrelated master-data creation |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PAYREL.LOOKUPS | step | 20 | reference_lookup | pass->PAYREL.DEPENDENCIES;fail->PAYREL.ERROR | PAYREL.INPUT | stop | Every selected request |

## Source References

| Source ID | Source identity and reviewed scope |
|---|---|
| SRC-CS-UIVO | PayingRelationshipAssignmentUIVO.xml; same recorded revision; actual choice bindings46–99, shared EO100–103 |
| SRC-CS-EO | PayingRelationshipAssignmentEO.xml; FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261115.2309; attributes53–446, AltKey447–460, date validator581–599 |
| SRC-CS-AR-LOOKUP-VO | ArLookupVO.xml; recorded revision; AR_LOOKUPS query6–14, MatchLookupTypeVC72–85 |
| SRC-CS-ASSIGNMENT-LOOKUP-SEED | FinArCustomers/ArLookupTypeSD.xml; recorded revision; AR_RELATIONSHIP_TYPE_GROUP581–623; app 222,CustomizationLevelS,Set0,enabled/open-ended seed values |
| SRC-CS-STATUS-VO | StatusVO.xml; recorded revision; CODE_STATUS A/I query15–16 |
| SRC-CS-TREE-VO | TreeStructureVO.xml; recorded revision; composite sources5,active/query join29,exact-code criterion91–125 |
| SRC-CS-TREE-VO-IMPL | TreeStructureVOImpl.java; recorded revision; constructor and bind getter/setter only; no query rewrite |
