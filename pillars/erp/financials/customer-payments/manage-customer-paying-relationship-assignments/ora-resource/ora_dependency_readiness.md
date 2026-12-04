# Paying Relationship Assignment Dependency Readiness

Rules below derive from the recorded Oracle implementation and exact-task package evidence. They do not establish developer-supplied task context as an authoritative lookup source. Source identities are listed below; exact research URLs and private exports remain outside customer files. The compiler's deterministic processing route does not change the authority of these rules.

## Required Dependency Order

| Sequence | Dependency | What Must Happen |
|---|---|---|
| 1 | Exact task/release and baseline | Retain exact-task template/current provenance and current target identity; matching source catalog does not establish release compatibility |
| 2 | Selected paying function, hierarchy type and status | Use the owning named resolvers before treating a business choice as environment-qualified |
| 3 | Requested extension fields | Resolve specific CreatedByModule or DFF semantics only when requested; do not manufacture prerequisites or extension contexts |

## Dependency Rules

| Dependency ID | Dependency | Mandatory | Applies When | Status | Value Source | Resolver | Why | User Guidance | Values to Fill |
|---|---|---|---|---|---|---|---|---|---|
| paying_function | Paying relationship function | Yes | Create or changed function intent | Verify | Oracle source-backed lookup/seed mechanism; current target eligibility TBD | resolve_paying_relationship_function | Business label and package code differ | Provide Pay Any or Pay Below intent and verify exact target choice | Qualified AssignmentType |
| hierarchy_type | Existing active customer hierarchy type | Yes | Every selected assignment | Verify | Oracle active structure/lookup join; exact target configured value TBD | resolve_customer_hierarchy_type | A tree structure code is not a tree instance or arbitrary display name | Select the exact existing eligible hierarchy type; missing hierarchy creation is a different task | Qualified TreeStructureCode |
| assignment_status | Assignment status | Yes | Create or requested status change | Verify | Oracle task StatusVO subset; current Meaning/target verification TBD | resolve_paying_assignment_status | Status/date behavior differs between UI and import path | Confirm requested status and date design rather than assuming UI recalculation | Qualified Status |
| extension_semantics | Specific extension/provenance field contract | Conditional | CreatedByModule or AttributeCategory/Attribute1–15 requested | Blocked | TBD — exact requested field ownership/context/import semantics |  | Scalar exposure alone does not establish business meaning | Provide exact field/context evidence or use the active governed uncertainty decision where allowed | TBD — requested field-qualified mapping |
| release_compatibility | 26.10 release qualification | Yes | Live26.10 execution | Blocked | TBD — observed template/data and current implementation are 27A-development evidence |  | Catalog agreement is not schema/behavior/runtime equivalence | Obtain release-matched evidence or an approved proven compatibility disposition before live readiness | TBD — release-qualified contract |

## Dependency Classification

| Result Category | When Used | Can Run Lookup/Create? |
|---|---|---|
| Satisfied | Source and current selected environment evidence establish the required fact | Only through the active workflow's declared route |
| Verify | Named source mechanism exists; current target verification is outstanding | Read-only declared UI-assisted step only; no automatic prerequisite creation |
| Blocked | Authority, callable resolver, extension contract or release qualification is unresolved | No substitute call or invented value; disclose the exact gap |

## Task Nodes

| Rule ID | Node Type | Sequence | Action Type | Transitions | Prerequisites | On Failure | Applies When |
|---|---|---|---|---|---|---|---|
| PAYREL.DEPENDENCIES | step | 30 | resolve_dependency | pass->PAYREL.DEFAULTS;fail->PAYREL.ERROR | PAYREL.LOOKUPS | stop | Every selected request |

## Source References

| Source ID | Source identity and reviewed scope |
|---|---|
| SRC-CS-UIVO | PayingRelationshipAssignmentUIVO.xml; same recorded revision; actual choice bindings46–99, shared EO100–103 |
| SRC-CS-EO | PayingRelationshipAssignmentEO.xml; FUSIONAPPS_PT.V2MIBFPHDEV_LINUX.X64_261115.2309; attributes53–446, AltKey447–460, date validator581–599 |
| SRC-FSM-PACKAGE | Exact-task template/current export evidence in authoring register; release 11.13.27.01.0; one CSV entity, 27 columns and one node. Source rows are not redistributed. |
| DOC-FUNCTIONAL-26D | Oracle26D Customer Hierarchies and Paying Relationships: https://docs.oracle.com/en/cloud/saas/financials/26d/fairp/customer-hierarchies-and-paying-relationships.html |
